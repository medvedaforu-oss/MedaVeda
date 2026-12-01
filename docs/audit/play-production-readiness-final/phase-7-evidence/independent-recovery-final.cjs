// Phase 7 independent probes. Actual repository + billing factory, no network.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const crypto=require('node:crypto');
const root=path.resolve(__dirname,'../../../..');
const {load,tick}=require(path.join(root,'mobile-app/scripts/ui-harness.cjs'));
const digest=x=>crypto.createHash('sha256').update(x).digest('hex');
const id=i=>`p7-${String(i).padStart(6,'0')}`;
const fixture=i=>({id:id(i),user_id:'alice',provider:'play',play_sku:'sku',product_id:'notes',status:'created',created_at:'2026-11-27T00:00:00Z'});
function rig(n=1257,cap=41){
 const s={rows:Array.from({length:n},(_,i)=>fixture(i)),owner:'alice',epoch:4,reads:[],proofs:[],writes:[],events:[],receipts:[],storage:new Map(),timers:new Map()};
 const clock={setTimeout(fn,ms){const h=Symbol();s.timers.set(h,{fn,ms});return h},clearTimeout(h){s.timers.delete(h)}};
 const transport={from(table){assert.equal(table,'orders');const q={filters:[],ascending:true,limit:Infinity};return {
 select(fields){q.fields=fields;assert(!/token|\*/i.test(fields));return this},
 eq(k,v){q.filters.push(['eq',k,v]);return this},gt(k,v){q.filters.push(['gt',k,v]);return this},lte(k,v){q.filters.push(['lte',k,v]);return this},
 order(k,o){assert.equal(k,'id');q.ascending=o.ascending;return this},limit(n){q.limit=n;return this},abortSignal(signal){q.signal=signal;return this},maybeSingle(){q.single=true;return this},
 then(ok,bad){return Promise.resolve().then(async()=>{
   s.reads.push(q);const interception=await s.intercept?.(q,s.reads.length);if(interception!==undefined)return interception;
   const compare=s.compare??((a,b)=>a<b?-1:a>b?1:0);
   const hits=s.rows.filter(r=>q.filters.every(([op,k,v])=>op==='eq'?r[k]===v:op==='gt'?compare(r[k],v)>0:compare(r[k],v)<=0)).sort((a,b)=>compare(a.id,b.id)*(q.ascending?1:-1)).slice(0,Math.min(cap,q.limit));
   return {data:q.single?(hits[0]??null):hits,error:null};
 }).then(ok,bad)}
 }}};
 const repo=load('mobile-app/src/repositories/ordersRepository.ts',{'../config/supabase':{supabase:transport},'../utils/caseConvert':load('mobile-app/src/utils/caseConvert.ts',{})},clock);
 const factory=load('mobile-app/src/services/playBillingCore.ts',{'./playOfferSelection':load('mobile-app/src/services/playOfferSelection.ts',{})},{...clock,URL});
 const storage={getItem:async k=>s.storage.get(k)??null,setItem:async(k,v)=>s.storage.set(k,v),removeItem:async k=>s.storage.delete(k)};
 s.api=factory.createStandalonePlayBilling({projectUrl:'https://p7.invalid',Platform:{OS:'android'},Application:{applicationId:'in.medveda.app',nativeApplicationVersion:'synthetic'},AsyncStorage:storage,sha256:digest,purchasesEnabled:false,getAuthEpoch:()=>s.epoch,
 getPlayOrderById:repo.getPlayOrderById,findPlayOrderForReceipt:repo.findPlayOrderForReceipt,
 supabase:{auth:{getSession:async()=>({data:{session:s.owner?{user:{id:s.owner},access_token:'synthetic-session'}:null}})},rpc:async(name,args)=>{s.proofs.push({name,args});await s.onProof?.();return {data:s.fulfillment??{success:true,internalOrderId:args.p_order_id},error:null}}},
 getNativeBilling:async()=>({purchaseUpdatedListener(fn){s.updated=fn;return {remove(){}}},purchaseErrorListener(){return {remove(){}}},initConnection:async()=>true,getAvailablePurchases:async()=>s.receipts,requestPurchase(){assert.fail('Audit forbids another charge')},finishTransaction(){assert.fail('Audit forbids client consumption')}}),
 fetch:async(url,init)=>{assert.equal(url,'https://p7.invalid/functions/v1/verify-standalone-play-purchase');s.writes.push(JSON.parse(init.body));await s.onVerify?.();return Response.json(s.verdict??{success:false,pending:true,code:'standalone_test_isolation_hold'})},...clock});
 s.api.subscribePlayBilling(e=>s.events.push(e));
 s.hint=(i,patch={})=>s.storage.set('medveda:play-attempt:alice',JSON.stringify({userId:'alice',internalOrderId:id(i),productId:'notes',productTitle:'Notes',playSku:'sku',...patch}));
 s.receipt=(i,patch={})=>({platform:'android',purchaseState:'purchased',productId:'sku',purchaseToken:'audit-synthetic-'+i,obfuscatedAccountIdAndroid:digest('alice'),obfuscatedProfileIdAndroid:digest(id(i)),...patch});
 s.context=()=>({signal:new AbortController().signal,isCurrent:()=>s.owner==='alice'&&s.epoch===4});s.repo=repo;return s;
}
for(const cap of [1,3,127,1000])test(`independent omitted paid order: cap ${cap}, exact proof and zero unrelated scans`,async()=>{
 const s=rig(1257,cap);s.rows[1256].status='paid';assert.equal((await s.repo.getOrdersByUser('alice')).some(o=>o.id===id(1256)),false);s.reads=[];
 const r=await s.api.recheckPlayOrder(id(1256));assert.equal(r.success,true);assert.equal(s.proofs.length,1);assert.equal(s.reads.length,1);assert(s.reads[0].single);assert(s.reads[0].filters.some(f=>f[1]==='id'&&f[2]===id(1256)));assert.equal(s.writes.length,0);assert.equal(s.timers.size,0);
});
for(const cap of [3,97,1000])test(`independent late receipt under cap ${cap}: proof refusal retains ambiguous attempt`,async()=>{
 const s=rig(1257,cap);s.hint(9000);s.receipts=[s.receipt(1256)];const r=await s.api.restorePlayPurchases();assert.equal(r.pending,1);assert.equal(r.confirmed,0);assert.equal(s.writes.length,1);assert.equal(s.writes[0].internalOrderId,id(1256));assert.equal(s.storage.size,1);assert(s.reads.length>2);assert.equal(s.events.some(e=>e.type==='success'),false);
 assert(s.reads.every(q=>q.filters.some(f=>f[1]==='user_id'&&f[2]==='alice')&&q.filters.some(f=>f[1]==='provider'&&f[2]==='play')));assert(!JSON.stringify(s.events).includes('audit-synthetic-'));
});
test('server ordering governs keyset; timestamp ties and non-JavaScript ID order remain complete',async()=>{
 const s=rig(0,1),ids=['z','A','a','B','b'];s.rows=ids.map((id,i)=>({...fixture(i),id}));s.compare=(a,b)=>ids.indexOf(a)-ids.indexOf(b);
 assert.equal((await s.repo.findPlayOrderForReceipt('alice','sku',o=>o.id==='b',s.context())).id,'b');assert.equal(s.reads.length,6);
 assert.equal(await s.repo.findPlayOrderForReceipt('alice','sku',()=>false,s.context()),null);assert.equal(s.reads.at(-1).filters.find(f=>f[0]==='gt')[2],'b');
});
for(const failure of ['repeated','duplicate','foreign','provider','sku','malformed','error'])test(`independent unsafe page ${failure} stays pending with hint`,async()=>{
 const s=rig();s.hint(9000);s.receipts=[s.receipt(1256)];let pages=0;
 s.intercept=q=>{if(q.single||!q.ascending||++pages!==2)return;
 if(failure==='error')return {data:null,error:Error('local injected failure')};if(failure==='malformed')return {data:{},error:null};
 let r=fixture(failure==='repeated'?0:42);if(failure==='foreign')r.user_id='bob';if(failure==='provider')r.provider='razorpay';if(failure==='sku')r.play_sku='other';return {data:failure==='duplicate'?[r,r]:[r],error:null};};
 const r=await s.api.restorePlayPurchases();assert.equal(r.pending,1);assert.equal(r.recoverableErrors,1);assert.equal(r.failed,0);assert.equal(s.writes.length,0);assert.equal(s.storage.size,1);assert.equal(s.timers.size,0);
});
test('concurrent behind-cursor insert is found on retry; fixed upper bound excludes growing tail',async()=>{
 const s=rig(50,3);let inserted=false;
 s.intercept=q=>{if(q.filters.some(f=>f[0]==='gt')&&!inserted){inserted=true;s.rows.push({...fixture(1),id:'p7-000001x'},fixture(99999));s.rows[40].status='paid';}};
 assert.equal(await s.repo.findPlayOrderForReceipt('alice','sku',o=>o.id==='p7-000001x',s.context()),null);
 assert.equal((await s.repo.findPlayOrderForReceipt('alice','sku',o=>o.id==='p7-000001x',s.context())).id,'p7-000001x');
 assert(!s.reads.slice(0,19).some(q=>q.filters.some(f=>f[0]==='lte'&&f[2]===id(99999))));
});
for(const kind of ['page','row','timeout'])test(`independent ${kind} safety budget preserves paid uncertainty`,async()=>{
 const s=rig(kind==='row'?20201:2200,kind==='page'?1:200);s.hint(30001);s.receipts=[s.receipt(30000)];
 if(kind==='timeout')s.intercept=q=>q.ascending&&!q.single?new Promise(()=>{}):undefined;
 const work=s.api.restorePlayPurchases();if(kind==='timeout'){for(let i=0;i<5;i++)await tick();for(const t of [...s.timers.values()])t.fn();}
 const r=await work;assert.equal(r.pending,1);assert.equal(r.recoverableErrors,1);assert.equal(s.storage.size,1);assert.equal(s.writes.length,0);assert.equal(s.timers.size,0);
 if(kind==='timeout')assert(s.reads.at(-1).signal.aborted);
 if(kind==='page')assert(s.reads.length>=2050);if(kind==='row')assert(s.reads.length>=102);
});
for(const position of ['page','exact','proof','verify'])for(const transition of ['B','ABA'])test(`independent ${transition} transition at ${position} suppresses stale recovery`,async()=>{
 const s=rig();const change=()=>{s.owner=transition==='B'?'bob':'alice';s.epoch+=transition==='B'?1:2};
 if(position==='proof'||position==='exact'){s.rows[1256].status='paid';if(position==='proof')s.onProof=change;else s.intercept=q=>{if(q.single)change()};assert.equal((await s.api.recheckPlayOrder(id(1256))).success,false);}
 else {s.receipts=[s.receipt(1256)];if(position==='page')s.intercept=q=>{if(q.ascending&&!q.single)change()};else {s.onVerify=change;s.verdict={success:true}};assert.equal((await s.api.restorePlayPurchases()).confirmed,0);}
 assert.equal(s.events.some(e=>e.type==='success'),false);
});
for(const state of ['pending','cancelled','paid','refunded','failed'])test(`independent ${state} state with consumed native receipt never invents entitlement`,async()=>{
 const s=rig();s.rows[1256].status=state;s.hint(1256);s.fulfillment={success:false,pending:true};const r=await s.api.restorePlayPurchases();assert.equal(r.confirmed,0);assert.equal(s.writes.length,0);assert.equal(s.storage.size,state==='refunded'?0:1);assert.equal(s.proofs.length,state==='paid'?1:0);
});
for(const fault of ['missing','foreign','provider','wrong-account','wrong-sku'])test(`independent ${fault} binding cannot reach settlement`,async()=>{
 const s=rig(1);s.hint(0);
 if(fault==='missing')s.rows=[];if(fault==='foreign')s.rows[0].user_id='bob';if(fault==='provider')s.rows[0].provider='razorpay';
 if(fault==='wrong-account')s.receipts=[s.receipt(0,{obfuscatedAccountIdAndroid:digest('bob')})];if(fault==='wrong-sku')s.receipts=[s.receipt(0,{productId:'wrong'})];
 const r=await s.api.restorePlayPurchases();assert.equal(r.confirmed,0);assert.equal(s.proofs.length,0);assert.equal(s.writes.length,0);assert.equal(s.storage.size,1);
});
test('process death/no hint/late cancelled receipt and duplicate callback use one verifier; retry never charges',async()=>{
 const s=rig();s.rows[1256].status='cancelled';s.receipts=[s.receipt(1256)];s.verdict={success:true,internalOrderId:id(1256)};
 s.intercept=q=>q.ascending&&!q.single?{data:null,error:Error('injected offline')}:undefined;assert.equal((await s.api.restorePlayPurchases()).pending,1);s.intercept=undefined;
 assert.equal((await s.api.restorePlayPurchases()).confirmed,1);s.updated(s.receipts[0]);await tick();await tick();assert.equal(s.writes.length,1);assert.equal(s.events.filter(e=>e.type==='success').length,1);
});
test('authoritative proof restores consumed receipt; revoked proof retains hint; account-bound restore ignores foreign hints',async()=>{
 const s=rig();s.rows[1256].status='paid';s.hint(1256);s.fulfillment={success:false,pending:true};assert.equal((await s.api.restorePlayPurchases()).pending,1);assert.equal(s.storage.size,1);
 s.fulfillment={success:true,internalOrderId:id(1256)};assert.equal((await s.api.restorePlayPurchases()).confirmed,1);assert.equal(s.storage.size,0);assert.equal(s.writes.length,0);
 s.hint(1256);s.owner='bob';s.epoch++;assert.equal((await s.api.restorePlayPurchases()).confirmed,0);assert.equal(s.storage.size,1);
});
