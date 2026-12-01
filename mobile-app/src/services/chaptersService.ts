import { fetchWithCacheFallback } from "../utils/localCache";
import {
  getChaptersBySubject,
  getChaptersOrderedByCreatedAt,
  getActiveChapters,
} from "../repositories/chaptersRepository";
import { logDebug } from "../utils/logger";
import { isNonplayTestBuild } from "../config/paymentProvider";
import { isChapterUnlocked } from "./purchasesService";
import type { OwnedScope } from "../types/purchase";
import type { Chapter } from "../types/chapter";

export type { Chapter } from "../types/chapter";

export async function fetchChaptersBySubject(subjectId: string, onFallback?: () => void) {
  // Synthetic metadata must never enter the unscoped offline catalog cache.
  if (isNonplayTestBuild) return (await getChaptersBySubject(subjectId)).sort((a,b) => (a.order ?? 0)-(b.order ?? 0));
  return fetchWithCacheFallback(`chapters:${subjectId}`, async () => {
    const chapters = await getChaptersBySubject(subjectId);

    // Sorted client-side (instead of Firestore orderBy) so this query
    // never needs a manual composite index to be created in the console.
    return chapters.sort((a, b) => (a.order ?? 0) - (b.order ?? 0));
  }, onFallback);
}

// Cross-subject "Latest Updates" for the dashboard. Tries to order by a
// `createdAt` timestamp if the admin panel writes one; if that field or
// its required index isn't there yet, falls back to an unordered slice
// so the section still shows something instead of erroring out.
export async function fetchLatestChapters(max = 6, courseId?: string) {
  try {
    return await getChaptersOrderedByCreatedAt(max, courseId);
  } catch (error) {
    logDebug("fetchLatestChapters: falling back to unordered query", error);
    return getActiveChapters(max, courseId);
  }
}

// Public metadata only. Ownership refreshes can refilter this bounded sample
// locally without another catalog request. This never authorizes content access.
export async function fetchRecommendationCandidates(courseId: string) {
  return getActiveChapters(30, courseId);
}

export function selectRecommendedChapters(
  candidates: Chapter[],
  ownedScopes: OwnedScope[],
  preferredYearId?: string,
  max = 6,
  courseId?: string
) {
  if (!courseId || !Number.isSafeInteger(max) || max <= 0) return [];
  const scopes = ownedScopes.filter(scope => scope.courseId === courseId);
  const seen = new Set<string>();
  const notOwned = candidates.filter(c => {
    if (!c.id || !c.active || c.courseId !== courseId || seen.has(c.id)) return false;
    seen.add(c.id);
    return !isChapterUnlocked(scopes, c);
  });

  const sorted = preferredYearId
    ? [
        ...notOwned.filter((c) => c.yearId === preferredYearId),
        ...notOwned.filter((c) => c.yearId !== preferredYearId),
      ]
    : notOwned;

  return sorted.slice(0, max);
}
