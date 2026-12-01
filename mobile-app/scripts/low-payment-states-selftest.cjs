const assert=require('node:assert/strict');
const {load,harness,jsx,nodes}=require('./ui-harness.cjs');
const states=['cancelled','pending','verification_timeout','network_interruption','provider_failure','uncertain','completed','recoverable','support_required'];
let count=0;
for(const provider of ['play','razorpay'])for(const state of states)for(const requiresAuth of [false,true]){
 const h=harness();let routes=[],reads=0,timers=0;
 const pending=['pending','verification_timeout','network_interruption'].includes(state);
 const mocks={react:h.react,'react/jsx-runtime':jsx,'react-native':{View:'View',Text:'Text',ScrollView:'Scroll',TouchableOpacity:'Button',StyleSheet:{create:x=>x},AppState:{addEventListener:()=>({remove(){}})}},
 '@react-navigation/native':{useRoute:()=>({params:{provider,state,pending,authRequired:requiresAuth,internalOrderId:'existing-order',paymentId:'payment-reference',title:'Notes'}}),useNavigation:()=>({dispatch:x=>routes.push(x)}),useFocusEffect:fn=>h.react.useEffect(fn,[fn]),CommonActions:{reset:x=>x}},
 '../../services/authState':{getCurrentUser:()=>({id:'buyer'})},'../../services/paymentService':{recoverPayment:()=>{reads++;throw Error('No verification URL; must not dispatch')}}};
 for(const [file,key]of [['colors','COLORS'],['fonts','FONT'],['spacing','SPACING'],['radius','RADIUS'],['shadows','SHADOW']])mocks['../../theme/'+file]={[key]:{}};
 const module=load('mobile-app/src/screens/payment/PaymentFailedScreen.tsx',mocks,{setInterval:()=>{timers++;return 1},clearInterval(){}});
 const tree=h.render(module.default),text=JSON.stringify(tree),copy=module.describePaymentState({state,pending,authRequired:requiresAuth});
 assert(text.includes(copy.title));assert(text.includes('existing-order'));assert(text.includes('payment-reference'));
 assert.doesNotMatch(text,/retired|Try Again|could not be completed|Payment Failed/);
 assert.match(text,/No need to pay again/);if(provider==='play'){assert.match(text,/Restore Purchases/);assert.equal(timers,0)}
 const actions=nodes(tree).filter(n=>n.type==='Button');assert.equal(actions.length,2);
 actions[0].props.onPress();assert.equal(routes[0].routes[1].name,'MyPurchases');actions[1].props.onPress();assert.equal(routes[1].routes[1].name,'Contact');assert.equal(reads,0);
 assert.equal(module.describePaymentState({state:'malformed'}).title,'Payment status needs checking');
 assert.equal(module.describePaymentState({state:'completed',pending:true}).title,'Confirming Your Payment');
 assert.equal(module.describePaymentState({state,authRequired:true}).title,'Sign in to Check Payment');
 h.unmount();count++;
}
console.log(`PASS ${count} Play/Razorpay payment-state screens, safe navigation, restore/support copy, pending precedence and malformed-state fallback`);
