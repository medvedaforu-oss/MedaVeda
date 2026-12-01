const assert=require('node:assert/strict');
const {load}=require('./load.cjs');
const app=require('../../app.json').expo, config=require('../../app.config'), eas=require('../../eas.json');
const {assertPlayBuild}=require('../play-build-config.cjs');
const before={...process.env};
try {
 for(const name of ['play-billing-testing','play-billing-production']) {
  const production=name==='play-billing-production',profile=eas.build[name];
  // Public, synthetic configuration only; no inherited builder credentials.
  process.env={...profile.env,EAS_BUILD_PROFILE:name,EAS_BUILD_PLATFORM:'android'};
  const c=config({config:app});
  assert.equal(c.android.package,'in.medveda.app');assert.equal(c.extra.medvedaPaymentProvider,'play');
  assert.equal(c.updates.enabled,false);assert.equal(profile.autoIncrement,false);
  assert.equal(profile.android.buildType,'app-bundle');assert.equal(profile.environment,production?'production':'preview');
  assert.equal(profile.android.credentialsSource,'remote');assert.equal(eas.submit[name],undefined);
  assert.equal(c.android.runtimeVersion,production?'1.3.0-standard-play-production-v1':'1.3.0-standalone-play-testing-v1');
  assert.equal(c.plugins.filter(p=>(Array.isArray(p)?p[0]:p)==='expo-iap').length,1);
  const provider=(patch={},os='android',id='in.medveda.app')=>load('src/config/paymentProvider.ts',{
   'expo-constants':{expoConfig:{extra:{...c.extra,...patch}}},'react-native':{Platform:{OS:os}},'expo-application':{applicationId:id}});
  assert.equal(provider().paymentProvider,'play');assert.equal(provider().playRestorationEnabled,true);
  assert.equal(provider().isPlayProductionBuild,production);assert.equal(provider().userChoiceBillingEnabled,false);
  for(const patch of [{medvedaDistribution:'standard'},{medvedaDistribution:production?'google-play-testing':'google-play-production'},
   {medvedaBuildProfile:production?'play-billing-testing':'play-billing-production'},
   {medvedaBuildTarget:production?'play-testing':'production'},{medvedaPaymentProvider:'razorpay'},{medvedaPaymentProvider:'disabled'}]) {
   const p=provider(patch);assert.equal(p.paymentProvider,'disabled',JSON.stringify(patch));assert.equal(p.playRestorationEnabled,false);
  }
  assert.equal(provider({},'web').paymentProvider,'disabled');assert.equal(provider({},'ios').paymentProvider,'disabled');
  assert.equal(provider({},'android','foreign.app').paymentProvider,'disabled');
  const publicUrl=process.env.EXPO_PUBLIC_SUPABASE_URL;process.env.EXPO_PUBLIC_SUPABASE_URL='https://foreign.invalid';
  assert.equal(provider().paymentProvider,'disabled');process.env.EXPO_PUBLIC_SUPABASE_URL=publicUrl;
  // Execute adapter wiring without importing or initializing any native module.
  let selected;
  load('src/services/playBillingService.ts',{
   '@react-native-async-storage/async-storage':{},'react-native':{},'expo-application':{},'js-sha256':{},'../config/supabase':{},
   '../config/paymentProvider':provider(),'./authState':{},'../repositories/ordersRepository':{},
   './playBillingCore':{createStandalonePlayBilling:(ports,route)=>{selected={ports,route};return {}}}});
  assert.equal(selected.route,production?'production':'standalone-testing');assert.equal(selected.ports.purchasesEnabled,true);
  const env={...process.env};
  for(const patch of [{MEDVEDA_PAYMENT_PROVIDER:'razorpay'},{MEDVEDA_BUILD_TARGET:'staging'},{EAS_BUILD_PLATFORM:'ios'},
   {EAS_BUILD_PROFILE:production?'play-billing-testing':'play-billing-production'},
   {MEDVEDA_DISTRIBUTION:'standard'},{EXPO_PUBLIC_SUPABASE_URL:'https://foreign.invalid'},
   {MEDVEDA_NONPLAY_TEST_ENVIRONMENT:'mixed'},{RAZORPAY_KEY_ID:'synthetic'},
   {SUPABASE_SERVICE_ROLE_KEY:'synthetic'},{GOOGLE_PLAY_SERVICE_ACCOUNT_JSON:'synthetic'}])
   assert.throws(()=>assertPlayBuild({...env,...patch}),/exact/);
  assert.equal(assertPlayBuild({...env,EAS_BUILD_PROFILE:undefined}),true,'public update config keeps exact distribution contract');
 }
 for(const name of ['production','internal-testing','razorpay-live-testing','razorpay-internal-test']) {
  process.env={...eas.build[name].env,EAS_BUILD_PROFILE:name};const c=config({config:app});
  assert.equal(c.extra.medvedaPaymentProvider,'razorpay');assert.equal(c.plugins.some(p=>(Array.isArray(p)?p[0]:p)==='expo-iap'),false);
  const provider=load('src/config/paymentProvider.ts',{'expo-constants':{expoConfig:{extra:c.extra}},'react-native':{Platform:{OS:'android'}},'expo-application':{applicationId:c.android.package}});
  assert.equal(provider.paymentProvider,'razorpay',name);assert.equal(provider.playRestorationEnabled,false);
 }
 process.env={MEDVEDA_PAYMENT_PROVIDER:'play',EAS_BUILD_PROFILE:'production'};assert.throws(()=>config({config:app}));
 console.log('PASS both Play profile/runtime/native/adapter routes, mixed configuration rejection, UCB off and four preserved Razorpay profiles');
} finally {process.env=before}
