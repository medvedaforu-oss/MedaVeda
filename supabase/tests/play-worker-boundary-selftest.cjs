const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { createRequire } = require('node:module');
// Reuse the existing worker fixture without executing or changing its assertions.
const fixtureFile = require.resolve('./play-payment-worker-selftest.cjs');
const fixture = fs.readFileSync(fixtureFile, 'utf8').split('\n(async()=>{')[0];
assert.ok(fixture.length > 1000 && !fixture.includes('(async()=>{'));
const moduleFixture = { exports: {} };
vm.runInNewContext(`${fixture}\nmodule.exports = { setup };`, {
  module: moduleFixture, require: createRequire(fixtureFile), console,
  Request, Response, crypto, setTimeout,
});
const { setup } = moduleFixture.exports;

(async () => {
  let count = 0;
  for (const phase of ['consume', 'reconcile']) {
    for (const state of [0, 1]) {
      for (const identity of [
        { obfuscatedExternalAccountId: 'foreign-buyer' },
        { obfuscatedExternalProfileId: 'foreign-order' },
        { obfuscatedExternalAccountId: undefined },
        { obfuscatedExternalProfileId: undefined },
      ]) {
        const f = setup({ google: { purchaseState: state, consumptionState: 0,
          refundableQuantity: state ? 0 : 1, ...identity } });
        assert.equal((await f.invoke(phase)).status, 503);
        assert.equal(f.state.consumed, 0);
        assert.equal(f.state.reversed, 0, 'foreign receipt revoked an entitlement');
        assert.equal(f.state.order.status, 'paid');
        assert.equal(f.state.jobs[phase].status, 'pending');
        count++;
      }
    }
  }
  for (const body of [null, [], true, 1, 'consume', {}, { phase: 'unknown' }]) {
    const f = setup();
    const response = await f.handler(new Request('https://fixture.invalid', { method: 'POST',
      headers: { 'x-play-payment-cron-secret': 's'.repeat(40) }, body: JSON.stringify(body) }));
    assert.equal(response.status, 400);
    assert.equal(f.state.calls.length, 0);
    count++;
  }
  for (const voidedPurchases of [null, {}, [null], [{ purchaseToken: 1 }], [{ purchaseToken: '' }],
    [{ purchaseToken: 'short' }], [{ purchaseToken: 'x'.repeat(4097) }]]) {
    const f = setup({ voidPage: { voidedPurchases } });
    assert.equal((await f.invoke('voids')).status, 503);
    assert.equal(f.state.reversed, 0);
    assert.equal(f.state.voidTokens.size, 0);
    assert.equal(f.state.cursor.next_page_token, null);
    assert.equal(f.state.cursor.lease, null, 'failed page must release its lease');
    count++;
  }
  for (const nextPageToken of [0, true, {}, [], '', 'x'.repeat(4097)]) {
    const f = setup({ voidPage: { voidedPurchases: [], tokenPagination: { nextPageToken } } });
    assert.equal((await f.invoke('voids')).status, 503);
    assert.equal(f.state.cursor.next_page_token, null);
    assert.equal(f.state.cursor.lease, null);
    count++;
  }
  for (const tokenPagination of [null, [], true, 1, 'next']) {
    const f=setup({voidPage:{voidedPurchases:[],tokenPagination}});
    assert.equal((await f.invoke('voids')).status,503,'malformed pagination must not finish a window');
    assert.equal(f.state.cursor.next_page_token,null);assert.equal(f.state.cursor.lease,null);count++;
  }
  for (const voidPage of [[],true,1,'invalid']) {
    const f=setup({voidPage});assert.equal((await f.invoke('voids')).status,503);
    assert.equal(f.state.cursor.next_page_token,null);assert.equal(f.state.cursor.lease,null);count++;
  }
  {
    const f=setup({voidPage:{voidedPurchases:[],tokenPagination:{nextPageToken:'same-page'}}});
    f.state.cursor.next_page_token='same-page';
    assert.equal((await f.invoke('voids')).status,503);assert.equal(f.state.cursor.next_page_token,'same-page');
    assert.equal(f.state.cursor.lease,null);count++;
  }
  for (const patch of [{start_time_ms:[Date.now()-86400000]},
    {end_time_ms:[Date.now()-1000]}, {end_time_ms:Date.now()+86400000}]) {
    const f=setup({cursorReply:{ok:true,lease_id:'cursor-1',start_time_ms:Date.now()-86400000,
      end_time_ms:Date.now()-1000,next_page_token:null,...patch}});
    assert.equal((await f.invoke('voids')).status,503);assert.equal(f.state.voidTokens.size,0);count++;
  }
  for (const next_page_token of [[],{},true,0,'','x'.repeat(4097)]) {
    const f=setup({cursorReply:{ok:true,lease_id:'cursor-1',start_time_ms:Date.now()-86400000,
      end_time_ms:Date.now()-1000,next_page_token}});
    assert.equal((await f.invoke('voids')).status,503,'invalid persisted cursor must be retried');
    assert.equal(f.state.voidTokens.size,0);assert.equal(f.state.cursor.next_page_token,null);count++;
  }
  for (const order of [{},[],{id:'different',provider:'play',status:'paid'},
    {id:'00000000-0000-0000-0000-000000000001',provider:'play'}]) {
    const f=setup({order});assert.equal((await f.invoke('consume')).status,503);
    assert.equal(f.state.consumed,0);assert.equal(f.state.jobs.consume.status,'pending');count++;
  }
  // A genuine empty queue is []; missing or malformed RPC data is an outage.
  for (const claimReply of [null, {}, false, '', [{}], [{order_id:'x'}],
    [{order_id:'x',lease_id:''}], [{order_id:'x',lease_id:'a'},{order_id:'x',lease_id:'b'}],
    Array.from({length:5},(_,i)=>({order_id:'x'+i,lease_id:'lease'+i}))]) {
    const f=setup({claimReply});assert.equal((await f.invoke('consume')).status,503);
    assert.equal(f.state.consumed,0);assert.ok(!f.state.calls.includes('finish_play_payment_job'));count++;
  }
  { const f=setup({claimReply:[]});assert.equal((await f.invoke('consume')).status,200);assert.equal(f.state.consumed,0);count++; }
  {
    const f=setup({claimReply:Array.from({length:5},(_,i)=>({order_id:'x'+i,lease_id:'lease'+i}))});
    assert.equal((await f.invoke('reconcile')).status,503);assert.equal(f.state.reversed,0);count++;
  }
  for (const voidOrdersReply of [null,{},[null],[{}],[{id:'order',purchase_token:'foreign-token'}]]) {
    const f=setup({voidOrdersReply,voidPage:{voidedPurchases:[{purchaseToken:'token-1234567890'}],tokenPagination:{nextPageToken:'next'}}});
    assert.equal((await f.invoke('voids')).status,503);assert.equal(f.state.reversed,0);
    assert.equal(f.state.cursor.next_page_token,null);assert.equal(f.state.voidTokens.size,1);
    delete f.state.voidOrdersReply;assert.equal((await f.invoke('voids')).status,200);assert.equal(f.state.reversed,1);count++;
  }
  for (const cursorReply of [null, [], {}, {ok:'false'}, {ok:0}, {ok:true}, {ok:true,lease_id:2}]) {
    const f=setup({cursorReply});assert.equal((await f.invoke('voids')).status,503);
    assert.equal(f.state.voidTokens.size,0);assert.ok(!f.state.calls.includes('finish_play_recovery_cursor'));count++;
  }
  {const f=setup({cursorReply:{ok:false,code:'busy'}});assert.equal((await f.invoke('voids')).body.state,'busy');count++;}
  const metrics={backlog_count:0,parked_count:0,oldest_job_at:null,cursor_lag_seconds:0,cursor_failures:0};
  for (const metricsReply of [null,{},[],{...metrics,backlog_count:null},{...metrics,parked_count:true},
    {...metrics,cursor_lag_seconds:[]},{...metrics,cursor_failures:'unknown'},{...metrics,oldest_job_at:'invalid'},
    {...metrics,oldest_job_at:0},{...metrics,backlog_count:0.5},{...metrics,cursor_failures:'0.5'}]) {
    const f=setup({claimReply:[],metricsReply});assert.equal((await f.invoke('consume')).status,503);count++;
  }
  for (const reverseReply of [null,{},'ok',{status:'unknown_payment'},{status:'no_referral_credit'},
    {status:'no_referral_credit',purchases_revoked:'1'},{status:'future_status',purchases_revoked:1}]) {
    const f=setup({reverseReply,voidPage:{voidedPurchases:[{purchaseToken:'token-1234567890'}],tokenPagination:{nextPageToken:'next'}}});
    assert.equal((await f.invoke('voids')).status,503);assert.equal(f.state.cursor.next_page_token,null);
    assert.equal(f.state.order.status,'paid');assert.equal(f.state.voidTokens.size,1);
    delete f.state.reverseReply;assert.equal((await f.invoke('voids')).status,200);assert.equal(f.state.reversed,1);count++;
  }
  console.log('PASS malformed queue/cursor/metrics and unconfirmed reversals fail closed; empty queues and replay recovery remain valid');
  // Local scheduler/handler contract only; no cron SQL is executed.
  const payment = fs.readFileSync('supabase/play_payment_cron_setup.sql', 'utf8');
  const catalog = fs.readFileSync('supabase/play_catalog_cron_setup.sql', 'utf8');
  for (const phase of ['consume', 'reconcile', 'voids']) {
    assert.ok(payment.includes(`cron.schedule('play-${phase}','* * * * *'`));
    assert.ok(payment.includes(`jsonb_build_object('phase','${phase}')`));
  }
  for (const [source, endpoint, secret, header] of [
    [payment, 'play-payment-worker', 'PLAY_PAYMENT_CRON_SECRET', 'x-play-payment-cron-secret'],
    [catalog, 'sync-play-catalog', 'PLAY_CATALOG_CRON_SECRET', 'x-play-catalog-cron-secret'],
  ]) {
    assert.ok(source.includes(`/functions/v1/${endpoint}`));
    assert.ok(source.includes(`where name='${secret}'`));
    assert.ok(source.includes(`'${header}'`));
    assert.ok(source.includes('timeout_milliseconds:=90000'));
  }
  console.log('PASS static four-job endpoint/phase/Vault/header contracts; hosted scheduler NOT VERIFIED');
  console.log(`PASS ${count} worker ownership, request validation and recoverable void-page cases`);
})().catch(error => { console.error(error); process.exitCode = 1; });
