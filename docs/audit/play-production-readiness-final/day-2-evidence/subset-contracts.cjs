// Parse local declarations only. No SQL execution or migration application.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {buildManifest}=require('/home/ganeshp8545/AyurPulse/scripts/check-play-release-contracts.cjs');
const out='/home/ganeshp8545/AyurPulse/docs/audit/play-production-readiness-final/day-2-evidence';
const excluded=['20261126190100_private_payment_tokens.sql','20261127120000_worker_crash_retry_fences.sql','20261127121000_explicit_test_analytics_isolation.sql','20261127131000_financial_retention_review_only.sql','20261127132000_admin_policy_fail_closed.sql'];
const minimum=buildManifest(undefined,Object.fromEntries(excluded.map(n=>['supabase/migrations/'+n,''])));
const names=['create-play-order','verify-play-purchase','play-payment-worker','sync-play-catalog'];
const functions=Object.fromEntries(names.map(n=>[n,minimum.functions[n]]));
for(const f of Object.values(functions))for(const call of f.rpc_calls)assert(!excluded.some(n=>call.definition.migration.endsWith(n)));
assert.equal(minimum.clients.reduce((n,c)=>n+c.rpc_calls.length,0),3);
fs.writeFileSync(out+'/play-only-deployment-review.json',JSON.stringify({status:'REVIEW_ONLY_BLOCKED_ON_LEGACY_TRANSITION_APPROVAL',deployed:false,sql_subset_execution_verified:false,required_migrations:['20261126190000_private_purchase_history.sql','20261127130000_purchase_content_destinations.sql','20261126190200_play_token_digest_indexes.sql','20261127090000_play_order_lane_isolation.sql'],excluded_migrations:excluded,edge_functions:functions,clients:minimum.clients},null,2)+'\n');
console.log('PASS minimum-subset source contracts: '+Object.values(functions).reduce((n,f)=>n+f.rpc_calls.length,0)+' Play-only named RPC calls + three client calls resolve without privacy or four optional migrations. SQL subset NOT EXECUTED.');
