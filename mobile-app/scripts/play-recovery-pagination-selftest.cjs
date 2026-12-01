const {test}=require('node:test');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const {load,tick}=require('./ui-harness.cjs');
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
const row=(i,patch={})=>({id:`ord_${String(i).padStart(6,'0')}`,user_id:'owner',provider:'play',play_sku:'tier',product_id:'notes',status:['created','paid','cancelled','refunded','failed'][i%5],created_at:'2026-01-01',...patch});
function setup(count=1001,cap=1000){
 const s={rows:Array.from({length:count},(_,i)=>row(i)),cap,user:'owner',epoch:1,queries:[],proofs:[],posts:[],stored:new Map(),purchases:[],events:[],timers:new Map(),fulfillment:{success:true},available:0};
 const timers={setTimeout:(fn,ms)=>{const id=Symbol();s.timers.set(id,{fn,ms});return id},clearTimeout:id=>s.timers.delete(id)};
 const supabase={from(table){assert.equal(table,'orders');const q={filters:[],limit:Infinity,ascending:true,signal:null};return {
 select(fields){q.fields=fields;assert(!fields.includes('token')&&!fields.includes('*'));return this},
 eq(k,v){q.filters.push(['eq',k,v]);return this},gt(k,v){q.filters.push(['gt',k,v]);return this},lte(k,v){q.filters.push(['lte',k,v]);return this},
 order(k,{ascending}){assert.equal(k,'id');q.ascending=ascending;return this},limit(n){q.limit=n;return this},abortSignal(v){q.signal=v;return this},maybeSingle(){q.single=true;return this},
 then(resolve,reject){return (async()=>{
  s.queries.push(q);assert(q.signal instanceof AbortSignal);
  const override=await s.onQuery?.(q,s.queries.length);if(override)return override;
  if(q.signal.aborted)return {error:Error('aborted'),data:null};
  let data=s.rows.filter(r=>q.filters.every(([op,k,v])=>op==='eq'?r[k]===v:op==='gt'?r[k]>v:r[k]<=v));
  data.sort((a,b)=>(a.id<b.id?-1:a.id>b.id?1:0)*(q.ascending?1:-1));data=data.slice(0,Math.min(q.limit,s.cap));
  return {data:q.single?(data[0]??null):data,error:null};
 })().then(resolve,reject)}
 }}};
 const repo=load('mobile-app/src/repositories/ordersRepository.ts',{'../config/supabase':{supabase},'../utils/caseConvert':load('mobile-app/src/utils/caseConvert.ts',{})},timers);
 const factory=load('mobile-app/src/services/playBillingCore.ts',{'./playOfferSelection':load('mobile-app/src/services/playOfferSelection.ts',{})},{URL,...timers});
 s.context=()=>({signal:new AbortController().signal,isCurrent:()=>s.user==='owner'&&s.epoch===1});s.repo=repo;
 s.receipt=(i,state='purchased',patch={})=>({platform:'android',productId:'tier',purchaseToken:'synthetic-receipt-'+i,purchaseState:state,obfuscatedAccountIdAndroid:hash('owner'),obfuscatedProfileIdAndroid:hash(row(i).id),...patch});
 const api={auth:{getSession:async()=>({data:{session:s.user?{user:{id:s.user},access_token:'synthetic'}:null}})},rpc:async(name,args)=>{s.proofs.push({name,args});await s.onProof?.();return {data:s.fulfillment,error:null}}};
 s.api=factory.createStandalonePlayBilling({projectUrl:'https://billing.invalid',AsyncStorage:{getItem:async k=>s.stored.get(k)??null,setItem:async(k,v)=>s.stored.set(k,v),removeItem:async k=>s.stored.delete(k)},Platform:{OS:'android'},Application:{applicationId:'in.medveda.app',nativeApplicationVersion:'test'},sha256:hash,purchasesEnabled:false,getAuthEpoch:()=>s.epoch,
 getPlayOrderById:repo.getPlayOrderById,findPlayOrderForReceipt:repo.findPlayOrderForReceipt,supabase:api,
 getNativeBilling:async()=>({initConnection:async()=>true,purchaseUpdatedListener:fn=>(s.updated=fn,{remove(){}}),purchaseErrorListener:fn=>(s.errored=fn,{remove(){}}),getAvailablePurchases:async()=>{s.available++;return s.purchases},requestPurchase:()=>{throw Error('New charge forbidden')},finishTransaction:()=>{throw Error('Client consume forbidden')}}),
 fetch:async(url,init)=>{assert(url.endsWith('/verify-standalone-play-purchase'));const body=JSON.parse(init.body);s.posts.push(body);return Response.json(s.verdict??{success:true,internalOrderId:body.internalOrderId})},...timers});
 s.api.subscribePlayBilling(e=>s.events.push(e));s.hint=i=>s.stored.set('medveda:play-attempt:owner',JSON.stringify({userId:'owner',internalOrderId:row(i).id,productId:'notes',productTitle:'Notes',playSku:'tier'}));
 return s;
}
for(const [n,cap] of [[1001,1000],[2301,1000],[1001,17],[1001,1],[1203,73]])test(`exact paid recovery ignores ${cap}-row cap over ${n} mixed-status orders`,async()=>{
 const s=setup(n,cap),target=n-1;s.rows[target].status='paid';const result=await s.api.recheckPlayOrder(row(target).id);
 assert.equal(result.success,true);assert.equal(s.proofs.length,1);assert.equal(s.queries.length,1);assert(s.queries[0].single);assert.equal(s.available,0);assert.equal(s.posts.length,0);
});
for(const cap of [1000,137,7,1])test(`receipt without hint finds later page under cap ${cap}, identical timestamps`,async()=>{
 const s=setup(1001,cap);s.purchases=[s.receipt(1000)];const result=await s.api.restorePlayPurchases();assert.equal(result.confirmed,1);assert.equal(s.posts.length,1);assert(s.queries.length>2);assert.equal(s.posts[0].internalOrderId,row(1000).id);assert.equal(s.timers.size,0);
});
test('empty terminal page is required even after server-capped short pages; unmatched stays retryable',async()=>{
 const s=setup(1001,17);s.purchases=[s.receipt(9000)];const result=await s.api.restorePlayPurchases();assert.equal(result.pending,1);assert.equal(result.recoverableErrors,1);assert.equal(result.failed,0);assert(s.queries.length>60);assert.equal(s.posts.length,0);
});
for(const fault of ['duplicate','repeated','transport','malformed','wrong-owner','wrong-provider','wrong-sku'])test(`unsafe page ${fault} is explicit incomplete/pending, retains hint`,async()=>{
 const s=setup(1001,23);s.hint(9000);s.purchases=[s.receipt(1000)];let pages=0;
 s.onQuery=q=>{if(q.single||!q.ascending)return;pages++;if(pages!==2)return;
 if(fault==='transport')return {data:null,error:Error('offline')};if(fault==='malformed')return {data:null,error:null};
 if(fault==='duplicate')return {data:[row(23),row(23)],error:null};if(fault==='repeated')return {data:[row(0)],error:null};
 return {data:[row(23,{[fault==='wrong-owner'?'user_id':fault==='wrong-provider'?'provider':'play_sku']:'wrong'})],error:null};};
 const r=await s.api.restorePlayPurchases();assert.equal(r.pending,1);assert.equal(r.recoverableErrors,1);assert.equal(r.failed,0);assert.equal(s.stored.size,1);assert.equal(s.posts.length,0);assert(s.queries.length<8);
});
test('concurrent inserts behind cursor retry next scan; tail inserts excluded; status updates do not skip',async()=>{
 const s=setup(501,50);let changed=false;
 s.onQuery=q=>{if(q.ascending&&!q.single&&q.filters.some(f=>f[0]==='gt')&&!changed){changed=true;s.rows.push(row(9000),row(1,{id:'ord_000001a'}));s.rows[200].status='paid';}};
 const found=await s.repo.findPlayOrderForReceipt('owner','tier',o=>o.id===row(500).id,s.context());assert.equal(found.id,row(500).id);
 assert.equal(await s.repo.findPlayOrderForReceipt('owner','tier',o=>o.id==='ord_000001a',s.context()).then(o=>o.id),'ord_000001a');
});
for(const change of ['switch','ABA'])test(`account ${change} during page rejects all stale effects`,async()=>{
 const s=setup(1001,31);s.purchases=[s.receipt(1000)];s.onQuery=q=>{if(q.ascending&&!q.single){s.user=change==='switch'?'other':'owner';s.epoch+=change==='switch'?1:2;}};
 const r=await s.api.restorePlayPurchases();assert.equal(r.confirmed,0);assert.equal(s.posts.length,0);assert.equal(s.events.length,0);
});
for(const fault of ['timeout','page-budget','row-budget'])test(`${fault} terminates and preserves ambiguous attempt`,async()=>{
 const s=setup(fault==='row-budget'?22000:3000,fault==='page-budget'?1:200);s.hint(90001);s.purchases=[s.receipt(90000)];
 if(fault==='timeout')s.onQuery=q=>q.ascending&&!q.single?new Promise(()=>{}):undefined;
 const work=s.api.restorePlayPurchases();if(fault==='timeout'){await tick();const active=[...s.timers.values()];assert(active.length);active.forEach(t=>t.fn());}
 const r=await work;assert.equal(r.pending,1);assert.equal(r.recoverableErrors,1);assert.equal(s.posts.length,0);assert.equal(s.stored.size,1);assert(s.queries.length<=2051);assert.equal(s.timers.size,0);if(fault==='timeout')assert(s.queries.at(-1).signal.aborted);
});
for(const status of ['paid','pending','cancelled','refunded','failed'])test(`known ${status} order never trusts client status as entitlement`,async()=>{
 const s=setup(1);s.rows[0].status=status;s.fulfillment={success:false,pending:true};const r=await s.api.recheckPlayOrder(row(0).id);assert.equal(r.success,false);assert.equal(s.posts.length,0);assert.equal(s.proofs.length,status==='paid'?1:0);
});
for(const fault of ['missing','foreign','provider'])test(`known ${fault} order returns pending without proof`,async()=>{
 const s=setup(1);if(fault==='missing')s.rows=[];else s.rows[0][fault==='foreign'?'user_id':'provider']='wrong';const r=await s.api.recheckPlayOrder(row(0).id);assert.equal(r.pending,true);assert.equal(s.proofs.length,0);
});
test('consumed/lost native receipt restores exact paid proof and clears only resolved owner hint',async()=>{
 const s=setup(1501,1000);s.rows[1500].status='paid';s.hint(1500);const r=await s.api.restorePlayPurchases();assert.equal(r.confirmed,1);assert.equal(s.stored.size,0);assert.equal(s.posts.length,0);assert(s.queries.every(q=>q.single));
});
test('revoked paid fulfillment preserves hint and grants nothing; retry never creates charge',async()=>{
 const s=setup(1001);s.rows[1000].status='paid';s.hint(1000);s.fulfillment={success:false,pending:true};assert.equal((await s.api.restorePlayPurchases()).confirmed,0);assert.equal(s.stored.size,1);s.fulfillment={success:true};assert.equal((await s.api.restorePlayPurchases()).confirmed,1);assert.equal(s.posts.length,0);
});
test('late cancelled-order receipt and pending-to-purchased callback recover once without client consume',async()=>{
 const s=setup(1001,37);s.rows[1000].status='cancelled';s.purchases=[s.receipt(1000,'pending')];assert.equal((await s.api.restorePlayPurchases()).pending,1);assert.equal(s.posts.length,0);
 s.updated(s.receipt(1000));await tick();await tick();await tick();assert.equal(s.posts.length,1);assert.equal(s.events.at(-1).type,'success');s.updated(s.receipt(1000));await tick();assert.equal(s.posts.length,1);
});
test('wrong native account/SKU/order binding never verifies',async()=>{
 for(const patch of [{obfuscatedAccountIdAndroid:hash('foreign')},{productId:'wrong'},{obfuscatedProfileIdAndroid:hash('missing')}]){const s=setup(1);s.purchases=[s.receipt(0,'purchased',patch)];assert.equal((await s.api.restorePlayPurchases()).confirmed,0);assert.equal(s.posts.length,0);}
});
test('standalone hold verdict and unknown-lane backend refusal retain attempt without success',async()=>{
 for(const code of ['standalone_test_isolation_hold','play_order_lane_unknown','play_order_lane_mismatch']){const s=setup(1001,29);s.hint(1000);s.purchases=[s.receipt(1000)];s.verdict={success:false,pending:true,code};const r=await s.api.restorePlayPurchases();assert.equal(r.confirmed,0);assert.equal(r.pending,1);assert.equal(s.stored.size,1);}
});
module.exports={setup,row};
for(const point of ['exact-read','paid-proof'])for(const change of ['other','ABA'])test(`${change} at ${point} cannot return stale paid success`,async()=>{
 const s=setup(1001);s.rows[1000].status='paid';const switchAccount=()=>{s.user=change==='other'?'other':'owner';s.epoch+=change==='other'?1:2;};
 if(point==='exact-read')s.onQuery=q=>{if(q.single)switchAccount()};else s.onProof=switchAccount;
 assert.equal((await s.api.recheckPlayOrder(row(1000).id)).success,false);assert.equal(s.posts.length,0);assert.equal(s.events.length,0);
});
test('page transport failure retries same receipt without replacement charge or duplicated verify',async()=>{
 const s=setup(1001,19);s.purchases=[s.receipt(1000)];s.onQuery=q=>q.ascending&&!q.single?{data:null,error:Error('offline')}:undefined;
 assert.equal((await s.api.restorePlayPurchases()).recoverableErrors,1);s.onQuery=undefined;
 assert.equal((await s.api.restorePlayPurchases()).confirmed,1);assert.equal(s.posts.length,1);assert.equal((await s.api.restorePlayPurchases()).confirmed,0);assert.equal(s.posts.length,1);
});
test('external abort stops scan before another request even if transport ignores cancellation',async()=>{
 const s=setup(1001,23),controller=new AbortController();let release;
 s.onQuery=q=>q.ascending&&!q.single?new Promise(resolve=>{release=resolve}):undefined;
 const work=s.repo.findPlayOrderForReceipt('owner','tier',()=>false,{signal:controller.signal,isCurrent:()=>true});await tick();controller.abort();await assert.rejects(work,/cancelled/);const count=s.queries.length;release({data:[row(0)],error:null});await tick();assert.equal(s.queries.length,count);assert(s.queries.at(-1).signal.aborted);assert.equal(s.timers.size,0);
});
