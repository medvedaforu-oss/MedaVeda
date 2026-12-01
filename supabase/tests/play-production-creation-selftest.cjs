// Real creator and unchanged UCB gate; Auth, SQL and settings use synthetic ports.
const assert = require('node:assert/strict');
const { load } = require('../../mobile-app/scripts/ui-harness.cjs');
const uid = '11111111-1111-4111-8111-111111111111';
async function run(options = {}) {
  const env = { APP_ENV: 'production', ...options.env };
  const events = [];
  const gate = load('supabase/functions/_shared/notesChoiceGate.ts', {}, {
    Deno: { env: { get: key => env[key] } },
  });
  let handler;
  const order = { amount: 49, play_sku: 'existing_sku', play_purchase_option_id: 'buy',
    play_order_lane: 'production', ...options.order };
  load('supabase/functions/create-play-order/index.ts', {
    '../_shared/notesChoiceGate.ts': gate,
    '../_shared/newOrderGate.ts': { newOrdersEnabled: async () => options.sales !== false },
    '../_shared/cors.ts': { handleOptions: () => null, jsonResponse: (b, status = 200) => Response.json(b, { status }) },
    '../_shared/rateLimit.ts': { withinLimit: async (...args) => {
      assert.equal(args[3], true); return options.limited !== true;
    } },
    '../_shared/supabaseAdmin.ts': {
      getUserFromAuthHeader: async () => {
        if (options.authThrows) throw Error('synthetic outage');
        return options.anonymous ? null : { id: uid };
      },
      supabaseAdmin: {
        from(table) { return {
          select() { return this; }, eq() { return this; },
          maybeSingle: async () => ({ data: table === 'products'
            ? options.product ?? { active: true, scope: 'chapter', product_type: 'notes' } : null, error: null }),
          single: async () => ({ data: order, error: null }),
        }; },
        rpc: async (name, args) => {
          events.push(name);
          assert.equal(name, 'create_play_order');
          assert.deepEqual(JSON.parse(JSON.stringify(args)), { p_user_id: uid, p_product_id: 'notes', p_order_lane: 'production' });
          return { data: { ok: true, order_id: uid, play_sku: 'existing_sku', purchase_option_id: 'buy' }, error: null };
        },
      },
    },
  }, { Deno: { env: { get: key => env[key] }, serve: fn => { handler = fn; } } });
  const response = await handler(new Request('https://fixture.invalid', {
    method: 'POST', headers: { 'x-medveda-application-id': 'in.medveda.app',
      'x-medveda-app-version': 'synthetic', ...options.headers },
    body: JSON.stringify(options.body ?? { productId: 'notes', billingMode: 'standard-play' }),
  }));
  return { status: response.status, body: await response.json(), calls: events.length };
}
(async () => {
  const r = await run();
  assert.equal(r.status, 200); assert.equal(r.calls, 1);
  assert.deepEqual(r.body, { internalOrderId: uid, playSku: 'existing_sku', purchaseOptionId: 'buy', amountInr: 49 });
  const denied = [
    [{ anonymous: true }, 401], [{ authThrows: true }, 401], [{ sales: false }, 403],
    [{ env: { APP_ENV: 'staging' } }, 403], [{ env: { APP_ENV: undefined } }, 403],
    [{ headers: { 'x-medveda-application-id': 'foreign.app' } }, 403],
    [{ headers: { 'x-medveda-app-version': '' } }, 403], [{ limited: true }, 429],
    [{ body: [] }, 400], [{ body: { productId: 'notes', billingMode: 'standalone-testing' } }, 400],
    [{ body: { productId: 'notes', billingMode: null } }, 400],
    [{ product: { active: true, scope: 'chapter', product_type: 'video' } }, 400],
    [{ body: { productId: 'notes' } }, 403], // Existing UCB request still needs opt-ins.
  ];
  for (const [options, status] of denied) {
    const result = await run(options); assert.equal(result.status, status, JSON.stringify(options));
    assert.equal(result.calls, 0);
  }
  // Provenance or server product snapshot mismatch never authorizes checkout.
  for (const order of [{ play_order_lane: 'standalone_test' }, { play_order_lane: null },
    { play_sku: 'wrong' }, { play_purchase_option_id: 'wrong' }])
    assert.equal((await run({ order })).status, 503);
  const ucb = { PLAY_INDIA_UCB_ENROLLED: 'true', PLAY_CHOICE_TEST_ACCEPTED: 'true', ENABLE_PLAY_CHOICE_CHECKOUT: 'true' };
  assert.equal((await run({ body: { productId: 'notes' }, env: ucb })).status, 200);
  for (const key of Object.keys(ucb)) {
    const result = await run({ body: { productId: 'notes' }, env: { ...ucb, [key]: 'false' } });
    assert.equal(result.status, 403); assert.equal(result.calls, 0);
  }
  const staging = { APP_ENV: 'staging', PLAY_INDIA_UCB_ENROLLED: 'true', ENABLE_PLAY_CHOICE_TEST: 'true',
    SUPABASE_URL: 'https://nsmsqsogedzohwboripd.supabase.co', PLAY_CHOICE_TEST_USER_IDS: uid };
  assert.equal((await run({ body: { productId: 'notes' }, env: staging })).status, 200);
  assert.equal((await run({ env: staging })).status, 403, 'staging UCB approval cannot enable standard production Play');
  console.log('PASS 24 production creator/UCB/auth/lane/snapshot cases; no test endpoint or financial writes');
})().catch(error => { console.error(error); process.exitCode = 1; });
