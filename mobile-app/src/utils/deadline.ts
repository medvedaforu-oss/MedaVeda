/** Bounds waiting even when a native/network port ignores cancellation. The
 * caller must still guard late side effects and clean up native resources. */
export function withDeadline<T>(operation: (signal: AbortSignal) => PromiseLike<T>, ms: number,
  message: string, signal?: AbortSignal): Promise<T> {
  const controller = new AbortController();
  return new Promise<T>((resolve, reject) => {
    let settled = false;
    const finish = (ok: boolean, value: unknown) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      signal?.removeEventListener('abort', cancel);
      if (ok) resolve(value as T); else reject(value);
    };
    const cancel = () => { finish(false, new Error('Operation cancelled.')); controller.abort(); };
    const timer = setTimeout(() => { finish(false, new Error(message)); controller.abort(); }, ms);
    signal?.addEventListener('abort', cancel, { once: true });
    if (signal?.aborted) { cancel(); return; }
    try { Promise.resolve(operation(controller.signal)).then(value => finish(true, value), error => finish(false, error)); }
    catch (error) { finish(false, error); }
  });
}
