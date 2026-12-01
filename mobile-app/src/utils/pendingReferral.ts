import AsyncStorage from "@react-native-async-storage/async-storage";
import { logDebug } from "./logger";

// A referral code typed on the Register screen can't be applied yet: with
// email confirmation there is no session until the student verifies and logs
// in. It's kept on the device until then, tagged with the sign-up email so a
// different account logging in on the same phone never claims it.
const STORAGE_KEY = "medveda:pendingReferral";

export interface PendingReferral {
  code: string;
  email: string; // lower-cased sign-up email
  generation?: string; // distinguishes a replacement, even with the same code/email
  ownerId?: string; // bound once a matching authenticated account claims the attempt
}

let storageOperations: Promise<unknown> = Promise.resolve();
function serialize<T>(action: () => Promise<T>): Promise<T> {
  const operation = storageOperations.catch(() => {}).then(action);
  storageOperations = operation;
  return operation;
}
function generation(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`;
}
function sameAttempt(a: PendingReferral, b: PendingReferral): boolean {
  return a.generation === b.generation && a.code === b.code && a.email === b.email && a.ownerId === b.ownerId;
}
async function readPending(): Promise<PendingReferral | null> {
  const raw = await AsyncStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  const parsed = JSON.parse(raw);
  return typeof parsed?.code === "string" && typeof parsed?.email === "string" && parsed.code && parsed.email
    ? parsed as PendingReferral : null;
}

export async function savePendingReferral(code: string, email: string): Promise<void> {
  try {
    const value: PendingReferral = { code, email: email.trim().toLowerCase(), generation: generation() };
    await serialize(() => AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(value)));
  } catch (error) {
    logDebug("savePendingReferral failed:", error);
    // RegisterScreen catches this optional failure and keeps registration successful.
    throw error;
  }
}

export async function getPendingReferral(): Promise<PendingReferral | null> {
  try {
    return await serialize(readPending);
  } catch (error) {
    logDebug("getPendingReferral failed:", error);
    return null;
  }
}

// The comparison and write share the save/clear queue. A late response must
// never bind or erase a new registration's pending code.
export async function bindPendingReferral(expected: PendingReferral, ownerId: string): Promise<PendingReferral | null> {
  return serialize(async () => {
    const current = await readPending();
    if (!current || !sameAttempt(current, expected) || (current.ownerId && current.ownerId !== ownerId)) return null;
    const bound = { ...current, ownerId, generation: current.generation || generation() };
    await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(bound));
    return bound;
  });
}

export async function clearPendingReferral(expected?: PendingReferral): Promise<void> {
  try {
    await serialize(async () => {
      const current = await readPending();
      if (expected && (!current || !sameAttempt(current, expected))) return;
      await AsyncStorage.removeItem(STORAGE_KEY);
    });
  } catch (error) {
    logDebug("clearPendingReferral failed:", error);
  }
}
