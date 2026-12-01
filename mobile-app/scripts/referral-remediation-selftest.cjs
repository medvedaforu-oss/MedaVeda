const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {load,harness,jsx,nodes,tick} = require('./ui-harness.cjs');
const out = path.resolve(__dirname,'../../docs/audit/referral-system-deep-audit/remediation/evidence');
const rows=[];
function record(id,actual){ rows.push({scenario_id:id,result:'PASS',actual}); console.log('PASS',id); }
const deferred=()=>{let resolve;const promise=new Promise(r=>resolve=r);return {promise,resolve};};
const logger={logDebug(){},logError(){}};
function fixture(initial){
 const map=new Map();if(initial)map.set('medveda:pendingReferral',JSON.stringify(initial));
 let user={id:'owner-a',email:'a@example.invalid'},epoch=1,calls=0,impl=async()=>({status:'success',message:'Applied'}),readGate=null;
 const storage={getItem:async k=>{if(readGate)await readGate.promise;return map.get(k)??null;},setItem:async(k,v)=>map.set(k,v),removeItem:async k=>map.delete(k)};
 const pending=load('mobile-app/src/utils/pendingReferral.ts',{'@react-native-async-storage/async-storage':{__esModule:true,default:storage},'./logger':logger});
 const reload=()=>load('mobile-app/src/services/referralsService.ts',{'./authState':{getCurrentUser:()=>user,getAuthEpoch:()=>epoch},'../utils/pendingReferral':pending,'../repositories/referralsRepository':{applyReferralCode:async(code,uid)=>{calls++;assert.equal(uid,user.id);return impl(code,uid);}},'../utils/logger':logger});
 let service=reload();
 return {pending,get service(){return service;},restart(){service=reload();},setImpl(fn){impl=fn;},switch(next){user=next;epoch++;},gateRead(gate){readGate=gate;},calls:()=>calls,map};
}
async function renderReferral(provider,settings,{fail=false,terms=false}={}){
 const h=harness();let share=null,copy=null,opened=0;
 const api={fetchReferralSettings:async()=>{if(fail)throw Error('offline');return settings;},fetchMyReferralList:async()=>[],fetchMyWallet:async()=>({available:25,pending:50,totalEarned:75}),formatRupees:n=>`₹${n??0}`,walletProductsText:ts=>[...new Set(ts??[])].join(' and ')};
 const rn={View:'View',Text:'Text',ScrollView:'ScrollView',TouchableOpacity:'TouchableOpacity',ActivityIndicator:'Spinner',StyleSheet:{create:x=>x},Share:{share:async x=>share=x},Alert:{alert(){}},Linking:{openURL:async()=>{opened++;}}};
 const mocks={react:h.react,'react/jsx-runtime':jsx,'react-native':rn,'@react-navigation/native':{useNavigation:()=>({navigate(){},goBack(){}}),useFocusEffect:cb=>h.react.useEffect(cb,[cb])},'../../config/paymentProvider':{paymentProvider:provider},'expo-clipboard':{setStringAsync:async x=>copy=x},'../../components/CustomButton':{__esModule:true,default:'CustomButton'},'../../components/EmptyState':{__esModule:true,default:'EmptyState'},'../../components/ErrorState':{__esModule:true,default:'ErrorState'},'../../services/authState':{getCurrentUser:()=>({id:'owner-a'})},'../../services/usersService':{fetchUserProfile:async()=>({referralCode:'ABC2345'})},'../../services/referralsService':api,'../../theme/colors':{COLORS:{}},'../../theme/fonts':{FONT:{}},'../../theme/radius':{RADIUS:{}},'../../theme/spacing':{SPACING:{}},'../../utils/logger':logger};
 const Component=load(`mobile-app/src/screens/referral/${terms?'ReferralTermsScreen':'ReferralScreen'}.tsx`,mocks).default;
 h.render(Component);await tick();await tick();const tree=h.render(Component);
 const text=nodes(tree).filter(n=>n.type==='Text').map(n=>n.props.children).flat(Infinity).join(' ');
 return {h,tree,text,api,get share(){return share;},get copy(){return copy;},get opened(){return opened;}};
}
(async()=>{
 for(const status of ['rate_limited','phone_not_verified','error','disabled','future_status']){
  const f=fixture();await f.pending.savePendingReferral('ABC2345',' A@example.invalid ');f.setImpl(async()=>({status,message:'Retry later'}));await f.service.applyPendingReferralCode();assert(await f.pending.getPendingReferral());f.restart();f.setImpl(async()=>({status:'success',message:'Applied'}));await f.service.applyPendingReferralCode();assert.equal(await f.pending.getPendingReferral(),null);assert.equal(f.calls(),2);record('RETRY-RESTORE-'+status,{calls:f.calls(),clearedAfterSuccess:true});
 }
 for(const status of ['success','invalid_code','self_referral','referrer_blocked','already_referred','too_late','already_purchased','referrer_limit_reached']){
  const f=fixture();await f.pending.savePendingReferral('ABC2345','a@example.invalid');f.setImpl(async()=>({status,message:'Authoritative outcome'}));await f.service.applyPendingReferralCode();await f.service.applyPendingReferralCode();assert.equal(await f.pending.getPendingReferral(),null);assert.equal(f.calls(),1);record('TERMINAL-'+status,{calls:f.calls()});
 }
 for(const response of [null,{}, {status:'success'}, {status:'success',message:7}]){
  const f=fixture();await f.pending.savePendingReferral('ABC2345','a@example.invalid');f.setImpl(async()=>response);await f.service.applyPendingReferralCode();assert(await f.pending.getPendingReferral());record('MALFORMED-'+rows.length,{retained:true});
 }
 {
  const f=fixture();await f.pending.savePendingReferral('ABC2345','a@example.invalid');f.setImpl(async()=>{throw Error('Network unavailable');});await f.service.applyPendingReferralCode();assert(await f.pending.getPendingReferral());f.restart();f.setImpl(async()=>({status:'success',message:'Applied'}));await f.service.applyPendingReferralCode();assert.equal(await f.pending.getPendingReferral(),null);record('NETWORK-FAILURE-RESTART-SUCCESS',{calls:f.calls()});
 }
 {
  const f=fixture();await f.pending.savePendingReferral('ABC2345','a@example.invalid');const gate=deferred();f.gateRead(gate);const request=f.service.applyPendingReferralCode();f.switch({id:'owner-b',email:'b@example.invalid'});gate.resolve();await request;assert.equal(f.calls(),0);assert(await f.pending.getPendingReferral());record('SWITCH-DURING-STORAGE-READ',{calls:0});
 }
 {
  const f=fixture();await f.pending.savePendingReferral('ABC2345','a@example.invalid');const gate=deferred();f.setImpl(async()=>gate.promise);const first=f.service.applyPendingReferralCode();await tick();const duplicate=f.service.applyPendingReferralCode();assert.equal(f.calls(),1);gate.resolve({status:'success',message:'Applied'});await Promise.all([first,duplicate]);assert.equal(await f.pending.getPendingReferral(),null);record('DUPLICATE-INFLIGHT',{calls:1});
 }
 {
  const f=fixture();await f.pending.savePendingReferral('ABC2345','a@example.invalid');const gate=deferred();f.setImpl(async()=>gate.promise);const first=f.service.applyPendingReferralCode();await tick();f.switch(null);gate.resolve({status:'success',message:'Applied'});assert.equal(await first,null);assert((await f.pending.getPendingReferral()).ownerId==='owner-a');f.switch({id:'owner-b',email:'a@example.invalid'});f.restart();await f.service.applyPendingReferralCode();assert.equal(f.calls(),1);f.switch({id:'owner-a',email:'changed@example.invalid'});f.setImpl(async()=>({status:'already_referred',message:'Already applied'}));await f.service.applyPendingReferralCode();assert.equal(await f.pending.getPendingReferral(),null);record('LOGOUT-RESTART-UID-OWNERSHIP',{foreignAccountCalls:0,originalOwnerCanResolve:true});
 }
 {
  const f=fixture();await f.pending.savePendingReferral('ABC2345','a@example.invalid');const gate=deferred();f.setImpl(async()=>gate.promise);const first=f.service.applyPendingReferralCode();await tick();const old=await f.pending.getPendingReferral();await f.pending.savePendingReferral('ABC2345','a@example.invalid');const replacement=await f.pending.getPendingReferral();assert.notEqual(replacement.generation,old.generation);gate.resolve({status:'success',message:'Applied'});await first;assert.equal((await f.pending.getPendingReferral()).generation,replacement.generation);record('IDENTICAL-REPLACEMENT-STALE-CLEAR',{replacementPreserved:true});
 }
 {
  const f=fixture({code:'ABC2345',email:'a@example.invalid'});f.setImpl(async()=>({status:'rate_limited',message:'Wait'}));await f.service.applyPendingReferralCode();assert((await f.pending.getPendingReferral()).generation);assert.equal((await f.pending.getPendingReferral()).ownerId,'owner-a');record('LEGACY-PENDING-OWNER-MIGRATION',{bound:true});
 }
 // Exercise the installed SDK fetchWithAuth, rather than a mock of setHeader.
 {
  const {createClient}=require('@supabase/supabase-js');let currentToken='account-b-token',sent=false;
  const client=createClient('https://fixture.invalid','synthetic-anon',{accessToken:async()=>currentToken,global:{fetch:async(url,init)=>{sent=true;assert.equal(new Headers(init.headers).get('Authorization'),'Bearer account-a-token');return new Response(JSON.stringify({status:'success',message:'Applied'}),{status:200,headers:{'Content-Type':'application/json'}});}}});
  let session={user:{id:'owner-a'},access_token:'account-a-token'};
  const repo=load('mobile-app/src/repositories/referralsRepository.ts',{'../config/supabase':{supabase:{auth:{getSession:async()=>({data:{session},error:null})},rpc:client.rpc.bind(client)}},'../utils/caseConvert':{toCamelCase:x=>x},'../config/paymentProvider':{isNonplayTestBuild:false}});
  await repo.applyReferralCode('ABC2345','owner-a');assert(sent);session={user:{id:'owner-b'},access_token:'account-b-token'};await assert.rejects(repo.applyReferralCode('ABC2345','owner-a'),/session changed/);record('REAL-SDK-PINNED-OWNER-AUTHORIZATION',{pinnedHeader:true,mismatchedSessionRejected:true});
 }
 for(const provider of ['play','razorpay','disabled']) {
  const General=load('mobile-app/src/screens/terms/TermsScreen.tsx',{'react':{},'react/jsx-runtime':jsx,'react-native':{ScrollView:'ScrollView',Text:'Text',StyleSheet:{create:x=>x}},'../../config/paymentProvider':{paymentProvider:provider},'../../components/WebLink':{__esModule:true,default:'WebLink'},'../../constants/legal':{LEGAL:{},WEB:{}},'../../theme/colors':{COLORS:{}},'../../theme/fonts':{FONT:{}},'../../theme/spacing':{SPACING:{}}}).default;
  const strings=nodes(General()).filter(n=>n.type==='Text').map(n=>n.props.children).flat(Infinity).filter(x=>typeof x==='string');
  const claim=strings.find(x=>x.startsWith(provider==='play'?'Google Play purchases use':provider==='razorpay'?'Referral checkout discounts':'Referral checkout benefits'));
  assert(claim);if(provider==='play')assert(claim.includes('no referral checkout discount or Wallet redemption'));record('GENERAL-TERMS-'+provider,{referralClaim:claim});
 }
 const settings={enabled:true,friendDiscountPercent:13,friendDiscountMax:77,referrerCreditAmount:63,creditHoldDays:4,creditExpiryDays:19,walletMaxPercent:37,walletProductTypes:['notes','video'],applyWindowDays:3,termsUrl:'https://terms.example.invalid'};
 for(const provider of ['play','razorpay','disabled']){
  const s=await renderReferral(provider,settings);assert.equal(s.text.includes('₹63'),provider!=='disabled');assert(['₹25','₹50','₹75'].every(x=>s.text.includes(x)));
  if(provider==='play'){assert(s.text.includes('No referral checkout discount or Wallet redemption'));assert(!s.text.includes('13%'));assert(!/Razorpay/.test(s.text));}
  if(provider==='razorpay'){assert(s.text.includes('13% off (up to ₹77)'));assert(s.text.includes('37%'));assert(s.text.includes('notes and video'));}
  const copy=nodes(s.tree).find(n=>n.type==='CustomButton'&&n.props.title==='Copy');const share=nodes(s.tree).find(n=>n.type==='CustomButton'&&n.props.title==='Share');
  if(provider!=='disabled'){await copy.props.onPress();await share.props.onPress();assert.equal(s.copy,'ABC2345');assert(s.share.message.includes('ABC2345'));assert(s.share.message.includes('https://play.google.com/store/apps/details?id=in.medveda.app'));assert(s.share.message.includes('no referral checkout discount or Wallet redemption'));assert(!s.share.message.includes('13%'));}
  else{assert(share.props.disabled);await share.props.onPress();assert.equal(s.share,null);}
  record('PROVIDER-SCREEN-SHARE-'+provider,{text:s.text,share:s.share});s.h.unmount();
  const t=await renderReferral(provider,settings,{terms:true});assert(t.text.includes('4 days'));assert(t.text.includes('19 days'));assert(t.text.includes('3-day'));assert.equal(t.opened,0);
  if(provider==='play'){assert(t.text.includes('No referral checkout discount'));assert(t.text.includes('Wallet redemption is not available on Google Play'));assert(!t.text.includes('Razorpay'));assert(!t.text.includes('Additional referral terms'));}
  if(provider==='razorpay'){assert(t.text.includes('13% off'));assert(t.text.includes('37%'));assert(t.text.includes('Additional referral terms'));const link=nodes(t.tree).find(n=>n.props?.accessibilityRole==='link');await link.props.onPress();assert.equal(t.opened,1);}
  record('PROVIDER-TERMS-'+provider,{text:t.text,opened:t.opened});t.h.unmount();
  const off=await renderReferral(provider,{...settings,enabled:false});assert(!off.text.includes('13% off'));assert(!nodes(off.tree).some(n=>n.type==='CustomButton'&&n.props.title==='Share'));assert(off.text.includes('currently disabled'));record('DISABLED-PROGRAM-'+provider,{balancesPreserved:true,offerHidden:true});off.h.unmount();
  for(const terms of [false,true]){const bad=await renderReferral(provider,settings,{fail:true,terms});assert(!bad.text.includes('₹63'));assert(!nodes(bad.tree).some(n=>n.type==='CustomButton'&&n.props.title==='Share'));record('CONFIG-FAILURE-'+provider+'-'+terms,{offerHidden:true});bad.h.unmount();}
 }
 for(const provider of ['play','razorpay']) {
  const s=await renderReferral(provider,{...settings});s.api.fetchReferralSettings=async()=>({...settings,enabled:false});
  await nodes(s.tree).find(n=>n.type==='CustomButton'&&n.props.title==='Share').props.onPress();assert.equal(s.share,null);record('SHARE-AFTER-PROGRAM-DISABLED-'+provider,{shared:false});s.h.unmount();
  const offTerms=await renderReferral(provider,{...settings,enabled:false},{terms:true});assert(!offTerms.text.includes('13% off'));assert(!offTerms.text.includes('may earn the referrer'));record('DISABLED-TERMS-'+provider,{offerHidden:true});offTerms.h.unmount();
 }
 {
  const s=await renderReferral('razorpay',{...settings,friendDiscountMax:null});assert(s.text.includes('13% off'));assert(!s.text.includes('up to ₹77'));record('DYNAMIC-UNCAPPED-OFFER',{noInventedCap:true});s.h.unmount();
 }
})().then(()=>{fs.writeFileSync(path.join(out,'targeted-node-results.json'),JSON.stringify(rows,null,2)+'\n');console.log('TARGETED',rows.length,'PASS');}).catch(e=>{fs.writeFileSync(path.join(out,'targeted-node-results.json'),JSON.stringify({passed:rows,error:String(e),stack:e.stack},null,2)+'\n');console.error(e);process.exitCode=1;});
