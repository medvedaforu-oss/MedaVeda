const assert = require('node:assert/strict');
const { load } = require('./ui-harness.cjs');
const camel = load('mobile-app/src/utils/caseConvert.ts', {});
function repository(rpc, user = 'authenticated-owner') {
  return load('mobile-app/src/repositories/purchasesRepository.ts', {
    '../config/supabase': { supabase: {
      auth: { getSession: async () => ({ data: { session: { user: { id: user }, access_token: 'fixture-session' } }, error: null }) },
      rpc(name, args) { return { setHeader(key, value) {
        assert.equal(key, 'Authorization'); assert.equal(value, 'Bearer fixture-session');
        return rpc(name, args);
      } }; },
    } }, '../utils/caseConvert': camel,
    '../config/paymentProvider': { isNonplayTestBuild: false },
  });
}
(async () => {
  const states = ['success', 'refunded', 'pending', 'failed', 'duplicate', 'cancelled'];
  const all = Array.from({ length: 603 }, (_, i) => ({ id: String(i).padStart(5, '0'),
    order_id: `order-${i}`, product_title: `Title ${i}`, status: states[i % states.length],
    scope: 'chapter', amount: 5, created_at: new Date(1000 + i).toISOString() }));
  const calls = [];
  const repo = repository(async (name, args) => {
    assert.equal(name, 'get_my_purchase_history'); assert.deepEqual(Object.keys(args), ['p_after_id']);
    calls.push(args.p_after_id);
    // Deliberately smaller than the RPC limit, to exercise transport row caps.
    return { data: all.filter(r => args.p_after_id === null || r.id > args.p_after_id).slice(0, 100), error: null };
  });
  const service = load('mobile-app/src/services/purchasesService.ts', {
    './authState': { getCurrentUser: () => ({ id: 'authenticated-owner' }) }, '../repositories/purchasesRepository': repo,
  });
  const history = await service.fetchMyPurchases();
  assert.equal(history.length, 603); assert.equal(new Set(history.map(r => r.id)).size, 603);
  assert.equal(history[0].title, 'Title 602'); assert.equal(history[0].purchasedAt, 1602);
  assert.deepEqual([...new Set(history.map(r => r.status))].sort(), [...states].sort());
  assert.equal(calls.length, 8); assert.equal(calls[0], null);
  assert.ok(!/token|userId/.test(JSON.stringify(history)));
  let count = 0;
  const broken = repository(async () => ++count === 1 ? { data: all.slice(0, 1), error: null } : { data: null, error: Error('page failed') });
  await assert.rejects(broken.getPurchasesByUser('authenticated-owner', true), /page failed/);
  for (const data of [null, [{ id: '' }], [{ id: 'b' }, { id: 'a' }]]) {
    await assert.rejects(repository(async () => ({ data, error: null })).getPurchasesByUser('authenticated-owner', true), /Invalid purchase history/);
  }
  const repeated = repository(async () => ({ data: all.slice(0, 1), error: null }));
  await assert.rejects(repeated.getPurchasesByUser('authenticated-owner', true), /cursor/);
  let queried = false;
  await assert.rejects(repository(async () => { queried = true; }).getPurchasesByUser('foreign-owner', true), /account changed/);
  assert.equal(queried, false, 'foreign account request must not query history');
  let sessionReads = 0, pageReads = 0;
  const pinned = load('mobile-app/src/repositories/purchasesRepository.ts', {
    '../utils/caseConvert': camel, '../config/paymentProvider': { isNonplayTestBuild: false },
    '../config/supabase': { supabase: {
      auth: { getSession: async () => ({ data: { session: { user: { id: ++sessionReads === 1 ? 'A' : 'B' }, access_token: 'fixture-A' } }, error: null }) },
      rpc() { return { setHeader(name, value) {
        assert.equal(name, 'Authorization'); assert.equal(value, 'Bearer fixture-A', 'every page retains the initiating bearer');
        return Promise.resolve({ data: ++pageReads === 1 ? [all[0]] : [], error: null });
      } }; },
    } },
  });
  assert.equal((await pinned.getPurchasesByUser('A', true)).length, 1);
  assert.equal(sessionReads, 1); assert.equal(pageReads, 2);
  console.log('PASS history includes every status over transport caps; no duplicates/tokens; dates/titles; errors and invalid cursors fail closed');
})().catch(error => { console.error(error); process.exitCode = 1; });
