// Real handlers, authentication helper, rate limiter and receipt validator.
// Provider/Auth/database ports are synthetic; no network or customer data.
const assert = require('node:assert/strict');
const { webcrypto } = require('node:crypto');
const { load } = require('../../mobile-app/scripts/ui-harness.cjs');
const userId = '11111111-1111-4111-8111-111111111111';
const otherId = '22222222-2222-4222-8222-222222222222';
const orderId = '33333333-3333-4333-8333-333333333333';
const validation = load('supabase/functions/_shared/playPurchaseValidation.ts', {});

function setup(endpoint, options = {}) {
  let handler;
  const events = [];
  const lane = endpoint.includes('standalone') ? 'standalone_test' : 'production';
  const order = { id: orderId, user_id: userId, product_id: 'notes', provider: 'play',
    play_order_lane: lane,
    play_sku: 'fixture_notes', play_purchase_option_id: 'buy', amount: 49,
    status: 'created', purchase_token: null, ...options.order };
  const purchase = { testPurchaseContext: {}, purchaseStateContext: { purchaseState: 'PURCHASED' },
    regionCode: 'IN', obfuscatedExternalAccountId: `hash:${userId}`,
    obfuscatedExternalProfileId: `hash:${orderId}`, purchaseCompletionTime: new Date().toISOString(),
    productLineItem: [{ productId: order.play_sku, productOfferDetails: { purchaseOptionId: 'buy',
      quantity: 1, refundableQuantity: 1 } }], ...options.purchase };
  const legacyPurchase = { purchaseState: 0, consumptionState: 0,
    productId: order.play_sku, purchaseToken: 'synthetic-play-token',
    purchaseTimeMillis: String(Date.now()), regionCode: 'IN', quantity: 1, refundableQuantity: 1,
    obfuscatedExternalAccountId: `hash:${userId}`, obfuscatedExternalProfileId: `hash:${orderId}`,
    ...options.legacyPurchase };
  const admin = {
    auth: { getUser: async token => {
      events.push('auth');
      if (options.authThrows) throw new Error('synthetic authentication outage');
      return token === 'synthetic-verified-session'
        ? { data: { user: { id: options.authUser ?? userId } }, error: null }
        : { data: { user: null }, error: { code: 'bad_jwt' } };
    } },
    from(table) {
      events.push(`read:${table}`);
      const result = () => ({ data: table === 'orders' ? { ...order } :
        { active: true, scope: 'chapter', product_type: 'notes', title: 'Fixture Notes' }, error: options.orderLookupError && table === 'orders' ? { code: '42703' } : null });
      return { select() { return this; }, eq() { return this; }, neq() { return this; },
        update() { events.push('update'); return this; },
        maybeSingle: async () => result(), single: async () => result(),
        then(resolve) { resolve({ error: null }); } };
    },
    async rpc(name, args) {
      events.push(name);
      if (name === 'rate_limit_hit') return { data: true, error: options.limiterDown ? { code: 'fixture' } : null };
      if (name === 'create_play_order') {
        assert.equal(args.p_order_lane, lane, 'creator must choose its own lane');
        if (options.isolationHold) return { data: { ok: false, code: 'standalone_test_isolation_hold' }, error: null };
        if (options.creationError) return { data: null, error: { code: 'fixture' } };
        return { data: { ok: true, order_id: orderId,
          play_sku: order.play_sku, purchase_option_id: 'buy' }, error: null };
      }
      if (name === 'settle_play_purchase') {
        assert.equal(args.p_user_id, userId);
        assert.equal(args.p_order_lane, lane, 'settlement must carry the endpoint lane');
        assert.equal(order.play_order_lane, lane, 'cross-lane order reached settlement');
        if (options.isolationHold) return { data: { ok: false, code: 'standalone_test_isolation_hold' }, error: null };
        order.status = 'paid'; order.purchase_token = args.p_purchase_token;
        if (options.committedLane !== undefined) order.play_order_lane = options.committedLane;
        return { data: { ok: true, amount: 49, duplicate: options.duplicate === true }, error: null };
      }
      if (name === 'play_duplicate_recorded') return { data: true, error: null };
      assert.equal(name, 'play_entitlement_committed');
      return { data: options.proof !== false, error: null };
    },
  };
  const auth = load('supabase/functions/_shared/supabaseAdmin.ts', {
    'npm:@supabase/supabase-js@2.118.0': { createClient: () => admin },
  }, { Deno: { env: { get: () => 'synthetic-server-config' } } });
  const limiter = load('supabase/functions/_shared/rateLimit.ts', { './supabaseAdmin.ts': auth },
    { crypto: webcrypto, console: { error() {} } });
  const env = { PLAY_STANDALONE_TEST_ENABLED: 'true', PLAY_STANDALONE_TEST_USER_IDS: userId, ...options.env };
  load(`supabase/functions/${endpoint}/index.ts`, {
    '../_shared/supabaseAdmin.ts': auth,
    '../_shared/rateLimit.ts': limiter,
    '../_shared/newOrderGate.ts': { newOrdersEnabled: async () => true },
    '../_shared/notesChoiceGate.ts': { notesChoiceAllowed: () => true },
    '../_shared/cors.ts': { handleOptions: () => null,
      jsonResponse: (body, status = 200) => Response.json(body, { status }) },
    '../_shared/playPurchaseValidation.ts': validation,
    '../_shared/googlePlay.ts': {
      GoogleApiError: class extends Error {}, sha256Hex: async id => `hash:${id}`,
      getProductPurchaseV2: async () => { events.push('google');
        if (options.googleDown) throw new Error('synthetic provider outage'); return purchase; },
      getProductPurchase: async () => { events.push('google-v1'); return legacyPurchase; },
      consumeProductPurchase: async () => { events.push('consume');
        if (options.consumeDown) throw new Error('synthetic consumption outage'); },
    },
  }, { Deno: { serve: fn => { handler = fn; }, env: { get: key => env[key] } },
    console: { error() {} } });
  return { events, invoke: async (body = {}) => {
    const response = await handler(new Request('https://fixture.invalid', { method: 'POST',
      headers: { Authorization: options.authorization ?? 'Bearer synthetic-verified-session',
        'x-medveda-payment-provider': 'play', 'x-medveda-distribution': 'google-play-testing' },
      body: JSON.stringify({ internalOrderId: orderId, productId: 'notes',
        purchaseToken: 'synthetic-play-token', userId, ...body }) }));
    return { status: response.status, body: await response.json() };
  } };
}

(async () => {
  let count = 0;
  for (const endpoint of ['create-standalone-play-order', 'verify-standalone-play-purchase']) {
    for (const options of [
      { env: { PLAY_STANDALONE_TEST_ENABLED: undefined } },
      { env: { PLAY_STANDALONE_TEST_ENABLED: 'false' } },
      { env: { PLAY_STANDALONE_TEST_ENABLED: 'TRUE' } },
      { env: { PLAY_STANDALONE_TEST_USER_IDS: undefined } },
      { env: { PLAY_STANDALONE_TEST_USER_IDS: '' } },
      { env: { PLAY_STANDALONE_TEST_USER_IDS: otherId } },
      { env: { PLAY_STANDALONE_TEST_USER_IDS: `${userId},invalid` } },
      { env: { PLAY_STANDALONE_TEST_USER_IDS: `${userId},` } },
      { authUser: 'malformed-uuid' },
      { authUser: otherId },
    ]) {
      const f = setup(endpoint, options);
      assert.equal((await f.invoke({ userId, testMode: true })).status, 403);
      assert.deepEqual(f.events, ['auth'], 'unauthorized request reached privileged data or Google');
      count++;
    }
    for (const options of [{ authorization: 'Bearer invalid' }, { authorization: '' }, { authThrows: true }]) {
      const f = setup(endpoint, options);
      assert.equal((await f.invoke()).status, 401);
      assert.ok(f.events.every(event => event === 'auth'));
      count++;
    }
    const f = setup(endpoint);
    assert.equal((await f.invoke({ userId: otherId })).status, 409);
    assert.ok(!f.events.includes('create_play_order') && !f.events.includes('settle_play_purchase'));
    if (endpoint.startsWith('verify')) {
      assert.ok(f.events.includes('google'));
      assert.ok(!f.events.includes('consume'));
    }
    count++;
  }
  for (const endpoint of ['create-standalone-play-order', 'verify-standalone-play-purchase',
    'create-play-order', 'verify-play-purchase']) {
    const f = setup(endpoint, { limiterDown: true });
    assert.equal((await f.invoke()).status, 429);
    assert.ok(f.events.includes('rate_limit_hit'));
    assert.ok(!f.events.some(event => event.startsWith('read:') ||
      ['google', 'settle_play_purchase', 'create_play_order', 'consume'].includes(event)));
    count++;
  }
  for (const [options, status] of [
    [{ googleDown: true }, 503],
    [{ purchase: { testPurchaseContext: undefined } }, 403],
    [{ purchase: { testPurchaseContext: [] } }, 403],
    [{ purchase: { obfuscatedExternalAccountId: `hash:${otherId}` } }, 403],
    [{ purchase: { obfuscatedExternalProfileId: 'foreign-order' } }, 403],
    [{ purchase: { purchaseStateContext: { purchaseState: 'PENDING' } } }, 200],
    [{ purchase: { purchaseStateContext: { purchaseState: 'CANCELLED' } } }, 403],
    [{ order: { user_id: otherId } }, 403],
    [{ order: { play_purchase_option_id: null } }, 403],
  ]) {
    const f = setup('verify-standalone-play-purchase', options);
    const response = await f.invoke({ userId: otherId, testMode: true, purchaseState: 'PURCHASED' });
    assert.equal(response.status, status);
    if (status === 200) assert.equal(response.body.pending, true);
    assert.ok(!f.events.includes('settle_play_purchase') && !f.events.includes('consume'));
    count++;
  }
  // The same valid test receipt must never reach settlement through the general
  // endpoint, regardless of tester authorization, receipt state or client claims.
  for (const legacy of [false, true]) {
    for (const env of [{}, { PLAY_STANDALONE_TEST_ENABLED: 'false' },
      { PLAY_STANDALONE_TEST_USER_IDS: '' }, { PLAY_STANDALONE_TEST_USER_IDS: otherId }]) {
      for (const state of ['purchased', 'pending', 'paid-replay']) {
        const f = setup('verify-play-purchase', {
          env,
          order: { play_purchase_option_id: legacy ? null : 'buy',
            ...(state === 'paid-replay' ? { status: 'paid', purchase_token: 'synthetic-play-token' } : {}) },
          purchase: { purchaseStateContext: { purchaseState: state === 'pending' ? 'PENDING' : 'PURCHASED' } },
          legacyPurchase: { purchaseType: 0, purchaseState: state === 'pending' ? 2 : 0 },
        });
        const response = await f.invoke({ testMode: false, standalone: false, provider: 'play' });
        assert.equal(response.status, 403, `general rejects v${legacy ? 1 : 2} test receipt (${state})`);
        assert.equal(response.body.success, undefined);
        assert.ok(f.events.includes(legacy ? 'google-v1' : 'google'));
        assert.ok(!f.events.some(event => ['settle_play_purchase', 'play_entitlement_committed',
          'play_duplicate_recorded', 'consume', 'update'].includes(event)));
        count++;
      }
    }
  }
  for (const marker of [null, [], false, '', 0]) {
    const f = setup('verify-play-purchase', { purchase: { testPurchaseContext: marker } });
    assert.equal((await f.invoke()).status, 403, 'malformed v2 test marker fails closed');
    assert.ok(!f.events.includes('settle_play_purchase') && !f.events.includes('consume'));
    count++;
  }
  // Production recovery must remain independent of the standalone gate. Legacy
  // promo/rewarded receipts are not license-test purchases (purchaseType === 0).
  for (const legacy of [false, true]) {
    for (const scenario of ['new', 'cancelled', 'pending', 'paid-replay', 'consume-outage', 'duplicate', 'missing-proof',
      ...(legacy ? ['promo', 'rewarded'] : [])]) {
      const f = setup('verify-play-purchase', {
        env: { PLAY_STANDALONE_TEST_ENABLED: 'false', PLAY_STANDALONE_TEST_USER_IDS: '' },
        order: { play_purchase_option_id: legacy ? null : 'buy',
          ...(scenario === 'cancelled' ? { status: 'cancelled' } : {}),
          ...(scenario === 'paid-replay' ? { status: 'paid', purchase_token: 'synthetic-play-token' } : {}) },
        purchase: { testPurchaseContext: undefined,
          purchaseStateContext: { purchaseState: scenario === 'pending' ? 'PENDING' : 'PURCHASED' },
          ...(scenario === 'paid-replay' ? { productLineItem: [{ productId: 'fixture_notes',
            productOfferDetails: { purchaseOptionId: 'buy', quantity: 1, refundableQuantity: 1,
              consumptionState: 'CONSUMPTION_STATE_CONSUMED' } }] } : {}) },
        legacyPurchase: { purchaseState: scenario === 'pending' ? 2 : 0,
          consumptionState: scenario === 'paid-replay' ? 1 : 0,
          ...(scenario === 'promo' ? { purchaseType: 1 } : scenario === 'rewarded' ? { purchaseType: 2 } : {}) },
        consumeDown: scenario === 'consume-outage', duplicate: scenario === 'duplicate',
        proof: scenario !== 'missing-proof',
      });
      const response = await f.invoke({ testMode: true });
      assert.equal(response.status, scenario === 'missing-proof' ? 503 : 200, `production v${legacy ? 1 : 2}: ${scenario}`);
      const shouldConsume = ['new', 'cancelled', 'consume-outage', 'promo', 'rewarded'].includes(scenario);
      assert.equal(f.events.includes('consume'), shouldConsume);
      if (scenario === 'pending') {
        assert.equal(response.body.pending, true);
        assert.ok(!f.events.includes('settle_play_purchase'));
      } else if (scenario === 'duplicate') {
        assert.equal(response.body.outcome, 'duplicate');
        assert.equal(response.body.terminal, true);
      } else if (scenario === 'missing-proof') {
        assert.equal(response.body.pending, true);
        assert.ok(!f.events.includes('update'));
      } else {
        assert.equal(response.body.success, true);
        assert.ok(f.events.includes('play_entitlement_committed'));
      }
      if (shouldConsume) assert.ok(f.events.indexOf('play_entitlement_committed') < f.events.indexOf('consume'));
      count++;
    }
  }
  for (const endpoint of ['create-play-order', 'create-standalone-play-order']) {
    const lane = endpoint.includes('standalone') ? 'standalone_test' : 'production';
    if (lane === 'standalone_test') {
      const f = setup(endpoint);
      assert.equal((await f.invoke({ play_order_lane: 'production' })).status, 409);
      assert.ok(!f.events.includes('create_play_order'));
      count++; continue;
    }
    let f = setup(endpoint);
    assert.equal((await f.invoke({ p_order_lane: 'client-forged-lane', play_order_lane: 'client-forged-lane' })).status, 200);
    assert.ok(f.events.includes('create_play_order'));
    count++;
    for (const storedLane of [null, undefined, 'invalid', lane === 'production' ? 'standalone_test' : 'production']) {
      f = setup(endpoint, { order: { play_order_lane: storedLane } });
      assert.equal((await f.invoke()).status, 503, 'creator must read back its durable lane before returning checkout');
      count++;
    }
    f = setup(endpoint, { creationError: true });
    assert.equal((await f.invoke()).status, 500, 'schema/RPC failure cannot fall back to lane-less creation');
    assert.ok(!f.events.includes('google') && !f.events.includes('consume'));
    count++;
  }
  for (const endpoint of ['verify-play-purchase', 'verify-standalone-play-purchase']) {
    const lane = endpoint.includes('standalone') ? 'standalone_test' : 'production';
    const otherLane = lane === 'production' ? 'standalone_test' : 'production';
    for (const storedLane of [null, undefined]) {
      const f = setup(endpoint, { order: { play_order_lane: storedLane, play_purchase_option_id: null } });
      const result = await f.invoke();
      assert.equal(result.status, 409, 'v1 snapshot cannot establish a missing order lane');
      assert.equal(result.body.code, 'play_order_lane_unknown');
      assert.ok(!f.events.includes('google-v1') && !f.events.includes('settle_play_purchase'));
      count++;
    }
    for (const storedLane of [otherLane, 'invalid', null, undefined]) {
      for (const status of ['created', 'cancelled', 'paid']) {
        for (const isTest of [false, true]) {
          const f = setup(endpoint, { order: { play_order_lane: storedLane, status,
            purchase_token: status === 'paid' ? 'synthetic-play-token' : null },
            purchase: { testPurchaseContext: isTest ? {} : undefined } });
          const result = await f.invoke({ play_order_lane: lane, lane, testMode: isTest });
          assert.equal(result.status, storedLane == null ? 409 : 403);
          if (storedLane == null) {
            assert.equal(result.body.code, 'play_order_lane_unknown');
            assert.equal(result.body.pending, true);
          }
          assert.ok(!f.events.some(event => ['google', 'google-v1', 'settle_play_purchase',
            'play_entitlement_committed', 'consume', 'update'].includes(event)),
          'cross-lane and unknown orders must stop before receipt verification and grants');
          count++;
        }
      }
    }
    const f = setup(endpoint, { committedLane: otherLane,
      purchase: { testPurchaseContext: lane === 'production' ? undefined : {} } });
    const result = await f.invoke();
    assert.equal(result.status, lane === 'production' ? 503 : 409, 'cannot release checkout on lane mismatch or held test');
    assert.equal(result.body.pending, true);
    assert.equal(f.events.includes('settle_play_purchase'), lane === 'production');
    assert.ok(!f.events.includes('play_entitlement_committed') && !f.events.includes('consume'));
    count++;
  }
  const delayedStandalone = setup('verify-standalone-play-purchase', { order: { status: 'cancelled' } });
  assert.equal((await delayedStandalone.invoke()).body.code, 'standalone_test_isolation_hold');
  assert.ok(!delayedStandalone.events.includes('consume'), 'delayed standalone purchase cannot enter shared fulfillment');
  count++;
  // Model the SQL isolation hold, including replays of previously paid tests.
  // These handler ports do not execute PostgreSQL; SQL assertions cover no DML.
  for (const endpoint of ['create-standalone-play-order', 'verify-standalone-play-purchase']) {
    for (const status of ['created', 'cancelled', 'paid']) {
      const f = setup(endpoint, { isolationHold: true, order: { status,
        purchase_token: status === 'paid' ? 'synthetic-play-token' : null } });
      for (let retry = 0; retry < 3; retry++) {
        const result = await f.invoke();
        assert.equal(result.status, 409);
        assert.equal(result.body.code, 'standalone_test_isolation_hold');
        assert.notEqual(result.body.success, true);
        assert.ok(!f.events.some(event => ['consume', 'update', 'play_entitlement_committed'].includes(event)));
        count++;
      }
    }
  }
  for (const endpoint of ['verify-play-purchase', 'verify-standalone-play-purchase']) {
    const f = setup(endpoint, { orderLookupError: true });
    const r = await f.invoke();
    assert.equal(r.status, 503); assert.equal(r.body.pending, true);
    assert.equal(r.body.code, 'play_order_unavailable');
    assert.ok(!f.events.includes('google') && !f.events.includes('settle_play_purchase'));
    count++;
  }
  // Missing BUY option has never been a supported standalone v1 route.
  // Even a paid snapshot must not bypass the lane/option guard.
  for (const status of ['created', 'cancelled', 'paid']) {
    const f = setup('verify-standalone-play-purchase', { order: { status, play_purchase_option_id: null } });
    assert.equal((await f.invoke()).status, 403);
    assert.ok(!f.events.some(event => ['google', 'google-v1', 'settle_play_purchase', 'consume'].includes(event)));
    count++;
  }
  // The separate explicit-production legacy verifier still verifies and settles
  // authoritative v1 receipts; null provenance continues to require review.
  for (const status of ['created', 'cancelled', 'paid']) {
    const f = setup('verify-play-purchase', { order: { status, play_purchase_option_id: null } });
    assert.equal((await f.invoke()).body.success, true);
    for (const event of ['google-v1', 'settle_play_purchase', 'play_entitlement_committed', 'consume']) assert(f.events.includes(event));
    count++;
  }
  console.log(`PASS ${count} Play authorization, real auth-helper, fail-closed limiter and verification boundary cases`);
})().catch(error => { console.error(error); process.exitCode = 1; });
