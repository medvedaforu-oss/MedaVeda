import { supabase } from '../config/supabase';
import { getAuthEpoch, getCurrentUser } from './authState';
import { withDeadline } from '../utils/deadline';
export type PurchaseDestination = { label: string; route: 'ChapterDetails' | 'Chapters' | 'Subjects'; params: Record<string, string> };
/** Re-read the server's owner-bound success entitlement for every Open action.
 * These destinations contain catalog metadata, never a content URL or grant. */
export async function fetchPurchaseDestinations(id: string): Promise<PurchaseDestination[]> {
  const owner = getCurrentUser()?.id, epoch = getAuthEpoch();
  if (!owner || !id || id.length > 256) throw new Error('Sign in with the account that purchased this content.');
  const { data, error } = await withDeadline(signal => supabase.rpc('get_my_purchase_destinations', { p_history_id: id }).abortSignal(signal),
    15000, 'Content access check timed out. Retry; do not pay again.');
  if (owner !== getCurrentUser()?.id || epoch !== getAuthEpoch()) throw new Error('Account changed. Reopen My Purchases.');
  if (error) throw new Error('Could not confirm access. Check your selected course in Profile, restore purchases, or contact support with your order ID. Do not pay again.');
  if (!Array.isArray(data) || !data.length || data.some(row => {
    const keys = row?.route === 'ChapterDetails' ? ['chapterId','chapterTitle','subjectId','subjectTitle','yearId','yearTitle']
      : row?.route === 'Chapters' ? ['subjectId','subjectTitle','yearId','yearTitle'] : row?.route === 'Subjects' ? ['yearId','yearTitle'] : null;
    return !keys || typeof row.label !== 'string' || !row.label || !row.params || keys.some(key => typeof row.params[key] !== 'string' || !row.params[key]);
  })) throw new Error('Purchased content is unavailable. Retry or contact support.');
  return data as PurchaseDestination[];
}
