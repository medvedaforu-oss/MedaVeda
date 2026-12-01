// Preserve the committed-identity regression matrix against production handlers.
// Standalone now hard-holds before shared settlement; its actual handler suite
// is run as well below. Database/Google ports remain synthetic.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'../../..'),mobile=path.join(root,'mobile-app');
let source=fs.readFileSync(path.join(root,'supabase/tests/play-verification-selftest.cjs'),'utf8');
source=source.replaceAll('buyer','11111111-1111-4111-8111-111111111111');
source=source.replace('Deno: { serve: fn => { handler=fn; } }',`Deno: { env: { get: key => key === 'PLAY_STANDALONE_TEST_ENABLED' ? (state.testEnabled === false ? 'false' : 'true') : state.testAllowed === false ? '' : '11111111-1111-4111-8111-111111111111' }, serve: fn => { handler=fn; } }`);
// Re-read committed identity, preserving the earlier 26-case mismatch matrix.
source=source.replace('  for (const [label, change, status]', `  for (const duplicate of [false, true]) {
    for (const effects of [
      { omitSettlementEffects: true },
      ...Object.entries({ status: 'created', purchase_token: null }).map(([key, value]) =>
        ({ settlementOverride: { [key]: value } })),
      ...Object.entries({ id: 'foreign-order', user_id: 'foreign-owner', product_id: 'foreign-product',
        provider: 'razorpay', purchase_token: 'foreign-token', play_sku: 'foreign-sku',
        play_purchase_option_id: 'foreign-option', amount: 99,
        external_transaction_token: 'foreign-external-token', external_choice_bound_order_id: 'foreign-external-order' })
        .map(([key, value]) => ({ settlementOverride: { [key]: value } })),
    ]) {
      t=setup(); Object.assign(t.state, { duplicate, ...effects }); result=await t.invoke();
      const label=JSON.stringify({ duplicate, ...effects });
      assert.equal(result.status,503,label); assert.equal(result.body.pending,true,label);
      assert.equal(t.state.settled,1,label); assert.equal(t.state.consumed,0,label);
      assert.equal(t.state.updates.length,0,label + ': must not mark consumption');
    }
    t=setup();Object.assign(t.state,{duplicate,committed:false});result=await t.invoke();
    assert.equal(result.status,503);assert.equal(t.state.consumed,0);assert.equal(t.state.updates.length,0);
  }
  console.log('PASS 26 missing/mismatched settlement effects and both uncommitted proof paths remain pending without consumption');
  for (const [label, change, status]`);
const proxyFs={readFileSync(file,...args){
 if(file==='supabase/functions/verify-play-purchase/index.ts')return fs.readFileSync(path.join(root,'supabase/functions/verify-play-purchase/index.ts'),...args);
 return fs.readFileSync(path.resolve(root,file),...args);
}};
vm.runInNewContext(source,{require:id=>id==='node:fs'?proxyFs:id==='../../mobile-app/node_modules/typescript'?require('typescript'):require(id),process,console,Request,Response,Date},{filename:'standalone-verification-fixtures.cjs'});

require('../../../supabase/tests/standalone-play-entitlement-selftest.cjs');
