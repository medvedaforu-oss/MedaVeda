const assert = require('node:assert/strict');
const fs = require('node:fs');
const {buildManifest,checkManifest,destination} = require('../../scripts/check-play-release-contracts.cjs');
const manifest = buildManifest();
assert.equal(Object.keys(manifest.functions).length,8);
assert.equal(manifest.clients.reduce((n,c)=>n+c.rpc_calls.length,0),3);
assert.equal(manifest.database_contracts.length,6);
assert.deepEqual(manifest.clients.find(c=>c.source.endsWith('playBillingCore.ts')).edge_endpoints,
 ['create-play-order','create-standalone-play-order','verify-play-purchase','verify-standalone-play-purchase']);
let count=0;
function mutation(label, changes, pattern) {
  assert.throws(()=>checkManifest(manifest,undefined,changes),pattern,label);count++;
}
const read = p=>fs.readFileSync(p,'utf8');
const creator='supabase/functions/create-play-order/index.ts';
const verifier='supabase/functions/verify-play-purchase/index.ts';
const migration='supabase/migrations/20261127090000_play_order_lane_isolation.sql';
mutation('renamed creator argument',{[creator]:read(creator).replace('p_order_lane: "production"','p_lane: "production"')},/RPC contract mismatch/);
mutation('old settlement overload fallback',{[verifier]:read(verifier).replace('p_order_lane: "production",','')},/Lane-less RPC/);
mutation('missing schema overload',{[migration]:read(migration).replace('create function public.create_play_order(p_user_id uuid,p_product_id text,p_order_lane text)','create function public.removed_create_play_order(p_user_id uuid,p_product_id text,p_order_lane text)')},/RPC contract mismatch/);
mutation('transitive provider helper drift',{'supabase/functions/_shared/googlePlay.ts':read('supabase/functions/_shared/googlePlay.ts')+'\n// drift\n'},/stale/);
mutation('transitive auth helper drift',{'supabase/functions/_shared/supabaseAdmin.ts':read('supabase/functions/_shared/supabaseAdmin.ts')+'\n// drift\n'},/stale/);
mutation('JWT changed',{'supabase/config.toml':read('supabase/config.toml').replace('[functions.verify-play-purchase]\nverify_jwt = true','[functions.verify-play-purchase]\nverify_jwt = false')},/Unexpected JWT/);
mutation('hold accidentally removed',{'supabase/functions/verify-standalone-play-purchase/index.ts':read('supabase/functions/verify-standalone-play-purchase/index.ts').replace('STANDALONE_ISOLATION_HOLD = true','STANDALONE_ISOLATION_HOLD = false')},/hard hold/);
mutation('client history signature drift',{'mobile-app/src/repositories/purchasesRepository.ts':read('mobile-app/src/repositories/purchasesRepository.ts').replace('{ p_after_id: cursor }','{ after_id: cursor }')},/Client RPC contract mismatch/);
mutation('client paid proof signature drift',{'mobile-app/src/services/playBillingCore.ts':read('mobile-app/src/services/playBillingCore.ts').replace('p_order_id: internalOrderId','order_id: internalOrderId')},/Client RPC contract mismatch/);
mutation('purchased-content client signature drift',{'mobile-app/src/services/purchaseNavigation.ts':read('mobile-app/src/services/purchaseNavigation.ts').replace('p_history_id: id','history_id: id')},/Client RPC contract mismatch/);
mutation('purchased-content authorization SQL drift',{'supabase/migrations/20261127130000_purchase_content_destinations.sql':read('supabase/migrations/20261127130000_purchase_content_destinations.sql').replace("x.status='success'","true")},/stale/);
mutation('scheduler source drift',{'supabase/play_payment_cron_setup.sql':read('supabase/play_payment_cron_setup.sql')+'\n-- drift\n'},/stale/);
mutation('SQL financial predecessor drift',{'supabase/migrations/20261114090000_fix5_wallet_expiry_facts.sql':read('supabase/migrations/20261114090000_fix5_wallet_expiry_facts.sql')+'\n-- drift\n'},/stale/);
for (const filename of ['supabase/tests/play_test_financial_isolation_checks.sql',
  'supabase/tests/disposable-db-env.sh','supabase/tests/play-worker-concurrency-local.py',
  'supabase/migrations/20261127120000_worker_crash_retry_fences.sql','supabase/functions/_shared/razorpayCompensation.ts'])
  mutation('reviewed test/guard/compensation dependency drift: '+filename,{[filename]:read(filename)+'\n// drift\n'},/stale/);
for (const filename of ['mobile-app/src/repositories/ordersRepository.ts','mobile-app/src/services/ports.ts',
  'mobile-app/src/services/playBillingService.ts','mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx',
  'mobile-app/scripts/play-recovery-pagination-selftest.cjs','mobile-app/scripts/web-notes-document-selftest.cjs'])
  mutation('recovery/document reviewed input drift: '+filename,{[filename]:read(filename)+'\n// drift\n'},/stale/);
const compensation='supabase/functions/razorpay-compensation-worker/index.ts';
mutation('spread identity named argument drift',{[compensation]:read(compensation).replace('p_lease_id: job.worker_lease_id','p_lease_unknown: job.worker_lease_id')},/RPC contract mismatch/);
mutation('mutable RPC argument spread',{[compensation]:read(compensation).replace('const identity = {','let identity = {')},/Opaque RPC argument spread/);
mutation('Question Paper gateway off',{'supabase/config.toml':read('supabase/config.toml').replace('[functions.question-paper-access]\nverify_jwt = true','[functions.question-paper-access]\nverify_jwt = false')},/Unexpected JWT/);
mutation('Question Paper gateway omitted',{'supabase/config.toml':read('supabase/config.toml').replace('[functions.question-paper-access]','[functions.missing-paper-access]')},/Unpinned JWT/);
mutation('Question Paper auth dependency drift',{'supabase/functions/question-paper-access/handler.ts':read('supabase/functions/question-paper-access/handler.ts')+'\n// drift\n'},/stale/);
for (const endpoint of ['create-play-order','verify-play-purchase'])
  mutation('production endpoint typo: '+endpoint,{'mobile-app/src/services/playBillingCore.ts':read('mobile-app/src/services/playBillingCore.ts').replace('"'+endpoint+'"','"unknown-production-endpoint"')},/Unknown client Play endpoint/);
for (const filename of ['mobile-app/src/config/paymentProvider.ts','mobile-app/app.config.js','mobile-app/eas.json','mobile-app/scripts/play-build-config.cjs'])
  mutation('production build selector drift: '+filename,{[filename]:read(filename)+'\n '},/stale/);
assert.deepEqual(checkManifest(JSON.parse(read(destination))),manifest);
console.log(`PASS ${count} deliberate compatibility/manifest regressions rejected; eight Edge bundles + three client RPCs match local declarations (SQL NOT EXECUTED)`);
