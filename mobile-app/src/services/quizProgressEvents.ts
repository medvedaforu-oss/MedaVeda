// Notify mounted progress readers only after trusted server scoring completes.
const listeners = new Set<(owner: string) => void>();
export function subscribeQuizProgress(listener: (owner: string) => void): () => void {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}
export function notifyQuizProgress(owner: string): void {
  listeners.forEach(listener => { listener(owner); });
}
