// Audit-only reproduction: actual client modules; synthetic missing-RPC transport.
const assert = require('node:assert/strict');
const { load } = require('../../../../mobile-app/scripts/ui-harness.cjs');
const calls = [];
const missing = { code: 'PGRST202', message: 'Synthetic fixture: function absent from schema cache' };
const supabase = {
  auth: { getSession: async () => ({ data: { session: { user: { id: 'synthetic-owner' }, access_token: 'synthetic-bearer' } }, error: null }) },
  rpc(name, args) {
    calls.push({name, args});
    return {
      setHeader: async () => ({ data: null, error: missing }),
      abortSignal: async () => ({ data: null, error: missing }),
    };
  },
  from() { throw new Error('Unexpected fallback table access'); },
};
const auth = { getCurrentUser: () => ({ id: 'synthetic-owner' }), getAuthEpoch: () => 1 };
const repo = load('mobile-app/src/repositories/purchasesRepository.ts', {
  '../config/supabase': { supabase }, '../config/paymentProvider': { isNonplayTestBuild: false },
  '../utils/caseConvert': load('mobile-app/src/utils/caseConvert.ts', {}),
});
const service = load('mobile-app/src/services/purchasesService.ts', {
  './authState': auth, '../repositories/purchasesRepository': repo,
});
const destinations = load('mobile-app/src/services/purchaseNavigation.ts', {
  '../config/supabase': { supabase }, './authState': auth,
});
(async () => {
  await assert.rejects(service.fetchMyPurchases(), error => error.code === 'PGRST202');
  await assert.rejects(destinations.fetchPurchaseDestinations('synthetic-razorpay-history-id'), /Could not confirm access/);
  assert.deepEqual(calls.map(x => x.name), ['get_my_purchase_history', 'get_my_purchase_destinations']);
  console.log('PASS reproduction assertions: shared history and Open reject when retained-hosted RPCs are absent; no provider-specific fallback, network, records or writes.');
  console.log('CONFIRMED CONTRACT FAILURE: affects the current candidate for Razorpay and Play alike. This is not a live customer test.');
})().catch(error => { console.error(error); process.exitCode = 1; });
