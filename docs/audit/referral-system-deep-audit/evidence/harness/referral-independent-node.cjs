const assert=require('node:assert/strict');const fs=require('node:fs');const {load,harness,jsx,nodes,tick}=require('/home/ganeshp8545/AyurPulse/mobile-app/scripts/ui-harness.cjs');
const output='/home/ganeshp8545/AyurPulse/docs/audit/referral-system-deep-audit/evidence/independent-node.json';let rows=[];
function record(id,expected,actual,ok,issue){rows.push({scenario_id:id,expected,actual,result:ok?'PASS':'FAIL',issue:issue||null});}
(async()=>{
 for(const status of ['rate_limited','phone_not_verified','error'])for(let repetition=1;repetition<=2;repetition++){
  let pending={code:'ABC2345',email:'fixture@example.invalid'},calls=0;
  const api=load('mobile-app/src/services/referralsService.ts',{'./authState':{getCurrentUser:()=>({id:'synthetic',email:'fixture@example.invalid'})},'../utils/pendingReferral':{getPendingReferral:async()=>pending,clearPendingReferral:async()=>{pending=null}},'../repositories/referralsRepository':{applyReferralCode:async()=>{calls++;return {status:calls===1?status:'success',message:'Synthetic result'}}},'../utils/logger':{logDebug(){}}});
  await api.applyPendingReferralCode();const retained=pending!==null;await api.applyPendingReferralCode();
  record('PENDING-'+status+'-'+repetition,'Keep retryable response; next invocation applies successfully',{pending_retained:retained,rpc_calls:calls},retained&&calls===2,'REF-01');
 }
 const h=harness();let shared=null,copied=null;
 const settings={enabled:true,friendDiscountPercent:10,friendDiscountMax:100,referrerCreditAmount:50,creditHoldDays:7,creditExpiryDays:null,walletProductTypes:['notes','notes_bundle'],walletMaxPercent:50};
 const api={fetchMyReferralList:async()=>[],fetchMyWallet:async()=>({available:25,pending:50,totalEarned:75,nextAvailableAt:'2026-12-06T00:00:00Z'}),fetchReferralSettings:async()=>settings,formatRupees:n=>`₹${n??0}`,walletProductsText:()=> 'notes'};
 const rn={View:'View',Text:'Text',ScrollView:'ScrollView',TouchableOpacity:'TouchableOpacity',ActivityIndicator:'ActivityIndicator',StyleSheet:{create:s=>s},Share:{share:async x=>{shared=x}},Alert:{alert(){}}};
 const mocks={react:h.react,'react/jsx-runtime':jsx,'react-native':rn,'@react-navigation/native':{useNavigation:()=>({navigate(){}}),useFocusEffect:cb=>h.react.useEffect(cb,[cb])},'expo-clipboard':{setStringAsync:async c=>{copied=c}},'../../components/CustomButton':{__esModule:true,default:'CustomButton'},'../../components/EmptyState':{__esModule:true,default:'EmptyState'},'../../components/ErrorState':{__esModule:true,default:'ErrorState'},'../../services/authState':{getCurrentUser:()=>({id:'synthetic',email:'fixture@example.invalid'})},'../../services/usersService':{fetchUserProfile:async()=>({referralCode:'ABC2345'})},'../../services/referralsService':api,'../../theme/colors':{COLORS:{}},'../../theme/fonts':{FONT:{}},'../../theme/radius':{RADIUS:{}},'../../theme/spacing':{SPACING:{}},'../../utils/logger':{logError(){}}};
 const Screen=load('mobile-app/src/screens/referral/ReferralScreen.tsx',mocks).default;
 h.render(Screen);await tick();await tick();let tree=h.render(Screen);const text=nodes(tree).filter(n=>n.type==='Text').map(n=>n.props.children).flat(Infinity).join(' ');
 const copy=nodes(tree).find(n=>n.type==='CustomButton'&&n.props.title==='Copy');const share=nodes(tree).find(n=>n.type==='CustomButton'&&n.props.title==='Share');await copy.props.onPress();await share.props.onPress();
 record('UI-CODE-COPY','copy displayed own referral code',copied,copied==='ABC2345');
 record('UI-SHARE','shared message contains correct code and store URL',shared,shared.message.includes('ABC2345')&&shared.message.includes('https://play.google.com/store/apps/details?id=in.medveda.app'));
 record('UI-BALANCES','show fetched pending, available and earned',text,['₹25','₹50','₹75'].every(x=>text.includes(x)));
 record('UI-PLAY-OFFER','Play referral messaging discloses no checkout discount or Wallet redemption',{text,share:shared.message,provider_check_in_source:/paymentProvider|isPlayProductionBuild/.test(fs.readFileSync('/home/ganeshp8545/AyurPulse/mobile-app/src/screens/referral/ReferralScreen.tsx','utf8'))},false,'REF-02');
 // Independently rerender terms using a second harness, as actual app route uses it in Play builds too.
 const t=harness();const Terms=load('mobile-app/src/screens/referral/ReferralTermsScreen.tsx',{react:t.react,'react/jsx-runtime':jsx,'react-native':{...rn,Linking:{}},'@react-navigation/native':{useNavigation:()=>({goBack(){}})},'../../services/referralsService':api,'../../theme/colors':{COLORS:{}},'../../theme/fonts':{FONT:{}},'../../theme/spacing':{SPACING:{}}}).default;
 t.render(Terms);await tick();await tick();const terms=nodes(t.render(Terms)).filter(n=>n.type==='Text').map(n=>n.props.children).flat(Infinity).join(' ');
 record('UI-PLAY-TERMS','provider-specific checkout terms reflect Play zero discount and zero Wallet',{text:terms},!terms.includes('The friend gets 10% off')||/Razorpay|Google Play/.test(terms),'REF-02');
 fs.writeFileSync(output,JSON.stringify(rows,null,2)+'\n');for(const r of rows)console.log(r.result,r.scenario_id);console.log('SCENARIOS',rows.length,'PASS',rows.filter(x=>x.result==='PASS').length,'FAIL',rows.filter(x=>x.result==='FAIL').length);h.unmount();t.unmount();
})().catch(e=>{console.error(e);process.exitCode=1});
