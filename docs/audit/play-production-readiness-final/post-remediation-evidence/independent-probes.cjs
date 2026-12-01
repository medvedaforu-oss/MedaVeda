const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.resolve(__dirname,'../../../..');
const {load,harness,jsx,nodes,tick}=require(path.join(root,'mobile-app/scripts/ui-harness.cjs'));
(async()=>{
 // Execute the actual repository and billing factory, with a capped synthetic PostgREST transport.
 const rows=Array.from({length:1001},(_,i)=>({id:`order-${i}`,user_id:'owner',provider:'play',status:'paid',play_sku:'price_5',product_id:'notes'}));
 const queries=[];
 const supabase={from(table){const q={table,fields:null,filter:null};queries.push(q);return {select(fields){q.fields=fields;return this},eq(field,value){q.filter=[field,value];return Promise.resolve({data:rows.filter(r=>r[field]===value).slice(0,1000),error:null})}}}};
 const convert=load('mobile-app/src/utils/caseConvert.ts',{});
 const repo=load('mobile-app/src/repositories/ordersRepository.ts',{'../config/supabase':{supabase},'../utils/caseConvert':convert});
 let proofs=0;
 const factory=load('mobile-app/src/services/playBillingCore.ts',{'./playOfferSelection':load('mobile-app/src/services/playOfferSelection.ts',{})},{URL});
 const api=factory.createStandalonePlayBilling({projectUrl:'https://billing.invalid',AsyncStorage:{getItem:async()=>null},Platform:{OS:'android'},Application:{},sha256:x=>x,getOrdersByUser:repo.getOrdersByUser,purchasesEnabled:false,getAuthEpoch:()=>1,supabase:{auth:{getSession:async()=>({data:{session:{user:{id:'owner'},access_token:'synthetic'}}})},rpc:async()=>{proofs++;return {data:{success:true,internalOrderId:'order-0'},error:null}}},fetch:()=>{throw Error('No network allowed')},getNativeBilling:()=>{throw Error('No native calls expected')}});
 const visible=await api.recheckPlayOrder('order-0');assert.equal(visible.success,true);assert.equal(proofs,1);
 const omitted=await api.recheckPlayOrder('order-1000');assert.equal(omitted.success,false);assert.equal(omitted.pending,true);assert.equal(proofs,1,'omitted known-paid order never reaches authoritative fulfillment proof');
 console.log('REPRODUCED PA-01:',JSON.stringify({totalOwnerOrders:rows.length,transportCap:1000,visibleOrder:visible,omittedOrder:omitted,fulfillmentCalls:proofs,queryCount:queries.length,repositoryPagination:false}));
 // Actual web viewer instance receiving a second document via route-param update.
 const h=harness();let params={pdfUrl:'https://files.invalid/note-a',noteId:'note-a',title:'A'};let authorized=[];
 const Screen=load('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx',{
 react:{...h.react,createElement:(type,props)=>({type,props})},'react/jsx-runtime':jsx,'react-native':{View:'View',Text:'Text',TouchableOpacity:'Button',StyleSheet:{create:x=>x}},
 '@react-navigation/native':{useRoute:()=>({params}),useNavigation:()=>({goBack(){}})},
 '../../features/sharing/ContentShareButton':{__esModule:true,default:'Share'},'../../components/ErrorState':{__esModule:true,default:'Error'},
 '../../config/supabase':{supabase:{auth:{onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}})}}},
 '../../services/authState':{getCurrentUser:()=>({id:'owner'})},'../../services/secureNotesService':{getSecureNoteUrl:async id=>{authorized.push(id);return 'https://files.invalid/'+id}}
 }).default;
 const render=()=>nodes(h.render(Screen));assert.equal(render().find(x=>x.type==='iframe').props.src,params.pdfUrl);
 params={pdfUrl:'https://files.invalid/note-b',noteId:'note-b',title:'B'};
 const tree=render();assert.equal(tree.find(x=>x.type==='iframe').props.src,'https://files.invalid/note-a');assert.equal(tree.find(x=>x.type==='Share').props.id,'note-b');
 console.log('REPRODUCED PA-02: updated note-b route/share metadata retains note-a iframe until manual reload; same mounted component, synthetic JSX, no browser rendering');
 tree.find(x=>x.type==='Button').props.onPress();await tick();assert.equal(render().find(x=>x.type==='iframe').props.src,'https://files.invalid/note-b');h.unmount();
 console.log('CONTROL PA-02: manual refresh reauthorizes note-b and corrects iframe; no entitlement bypass demonstrated');
})().catch(error=>{console.error(error);process.exitCode=1});
