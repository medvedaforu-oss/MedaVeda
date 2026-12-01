const assert=require('node:assert/strict');const {load}=require('./ui-harness.cjs');
let owner='A',epoch=1,calls=0,data=[{label:'Year',route:'Subjects',params:{yearId:'y',yearTitle:'Year',mode:'notes'}}],error=null,switchOnResponse=false;
const service=load('mobile-app/src/services/purchaseNavigation.ts',{'../config/supabase':{supabase:{rpc:(name,args)=>{calls++;assert.equal(name,'get_my_purchase_destinations');assert.deepEqual(Object.keys(args),['p_history_id']);return {abortSignal:async signal=>{assert(signal);if(switchOnResponse){owner='B';epoch++}return {data,error}}}}}},'./authState':{getCurrentUser:()=>owner?{id:owner}:null,getAuthEpoch:()=>epoch}});
(async()=>{
 assert.equal((await service.fetchPurchaseDestinations('receipt'))[0].route,'Subjects');
 const before=calls;owner=null;await assert.rejects(service.fetchPurchaseDestinations('receipt'),/Sign in/);assert.equal(calls,before);owner='A';
 error=Error('sensitive-provider-message');await assert.rejects(service.fetchPurchaseDestinations('receipt'),/restore.*support.*Do not pay again/i);error=null;
 for(const bad of [null,[],[{route:'PdfViewer',label:'forged',params:{pdfUrl:'https://bad.invalid'}}],[{route:'Subjects',label:'Year',params:{}}]]){data=bad;await assert.rejects(service.fetchPurchaseDestinations('receipt'),/unavailable/)}
 data=[{label:'Year',route:'Subjects',params:{yearId:'y',yearTitle:'Year'}}];switchOnResponse=true;await assert.rejects(service.fetchPurchaseDestinations('receipt'),/Account changed/);
 console.log('PASS 8 purchase destination contract, missing session, denied entitlement, malformed/forged routes and account-switch cases');
})().catch(e=>{console.error(e);process.exitCode=1});
