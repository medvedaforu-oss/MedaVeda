// Independent component-state probe, not browser acceptance or a React renderer.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const {load,nodes,tick}=require(path.resolve(__dirname,'../../../../mobile-app/scripts/ui-harness.cjs'));
function view(){
 const s={params:{noteId:'a',pdfUrl:'https://p7.invalid/a',title:'Document A'},owner:'alice',epoch:1,listeners:new Set(),requests:[],retired:[],backs:0};let live;
 function runtime(){
   const r={slots:[],i:0,effects:[],writes:0,dead:false};
   r.hooks={useState(initial){const i=r.i++;if(!(i in r.slots))r.slots[i]={value:initial};return [r.slots[i].value,v=>{assert.equal(r.dead,false,'state write after retired session');r.writes++;r.slots[i].value=v}]},useRef(initial){return r.hooks.useState({current:initial})[0]},useEffect(fn,deps){const i=r.i++;if(!(i in r.slots)){r.slots[i]={};r.effects.push(()=>r.slots[i].cleanup=fn())}}};
   r.dispose=()=>{for(const slot of r.slots)slot.cleanup?.();r.dead=true;s.retired.push(r)};return r;
 }
 const hooks=Object.fromEntries(['useState','useRef','useEffect'].map(k=>[k,(...args)=>live.hooks[k](...args)]));hooks.createElement=(type,props)=>({type,props});
 const jsx={jsx:(type,props,key)=>({type,props,key}),jsxs:(type,props,key)=>({type,props,key})};
 const Screen=load('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx',{
 react:hooks,'react/jsx-runtime':jsx,'react-native':{View:'View',Text:'Text',TouchableOpacity:'Reload',StyleSheet:{create:x=>x}},
 '@react-navigation/native':{useRoute:()=>({params:s.params}),useNavigation:()=>({goBack(){s.backs++}})},
 '../../features/sharing/ContentShareButton':{__esModule:true,default:'Share'},'../../components/ErrorState':{__esModule:true,default:'Error'},
 '../../services/authState':{getCurrentUser:()=>s.owner?{id:s.owner}:null,getAuthEpoch:()=>s.epoch},
 '../../services/secureNotesService':{getSecureNoteUrl:id=>new Promise((resolve,reject)=>s.requests.push({id,resolve,reject}))},
 '../../config/supabase':{supabase:{auth:{onAuthStateChange(fn){s.listeners.add(fn);return {data:{subscription:{unsubscribe(){s.listeners.delete(fn)}}}}}}}}
 }).default;
 s.render=()=>{const wrapper=Screen();assert.equal(wrapper.key,JSON.stringify([s.params?.noteId,s.params?.pdfUrl]));if(!live||live.key!==wrapper.key){live?.dispose();live=runtime();live.key=wrapper.key;}live.i=0;const t=nodes(wrapper.type(wrapper.props));live.effects.splice(0).forEach(fn=>fn());return t};
 s.find=t=>s.render().find(n=>n.type===t);s.move=(id,url='https://p7.invalid/'+id)=>{s.params={noteId:id,pdfUrl:url,title:'Document '+id.toUpperCase()};s.render()};
 s.reload=()=>{const n=s.find('Reload')??s.find('Error');n.props[n.type==='Reload'?'onPress':'onRetry']()};
 s.auth=owner=>{s.owner=owner;s.epoch++;for(const fn of s.listeners)fn(owner?'SIGNED_IN':'SIGNED_OUT',owner?{user:{id:owner}}:null)};
 s.dispose=()=>live.dispose();s.render();return s;
}
test('independent replacement/ABA/same ID new URL retain matching rendered/title/share identities',()=>{
 const s=view();for(const [id,url] of [['b','https://p7.invalid/b'],['a','https://p7.invalid/a'],['a','https://p7.invalid/a2']]){
   s.move(id,url);assert.equal(s.find('iframe').props.src,url);assert.equal(s.find('iframe').props.title,'Document '+id.toUpperCase());assert.equal(s.find('Share').props.id,id);assert.equal(s.listeners.size,1);
 }assert.equal(s.retired.length,3);s.dispose();assert.equal(s.listeners.size,0);
});
for(const disposition of ['success','failure'])test(`independent retired ${disposition} cannot alter replacement or A-B-A session`,async()=>{
 const s=view();s.reload();assert(!s.find('iframe'));const old=s.requests[0];s.move('b');s.move('a');const retiredWrites=s.retired.map(r=>r.writes);
 disposition==='success'?old.resolve('https://p7.invalid/retired'):old.reject(Error('retired denial'));await tick();await tick();
 assert.equal(s.find('iframe').props.src,'https://p7.invalid/a');assert.deepEqual(s.retired.map(r=>r.writes),retiredWrites);assert(!s.find('Error'));s.dispose();
});
for(const bad of ['',undefined,'http://p7.invalid/b','file:///b.pdf'])test(`independent invalid replacement ${String(bad)} never leaves old iframe/share`,()=>{
 const s=view();s.params={noteId:'b',pdfUrl:bad,title:'B'};assert(!s.find('iframe'));assert(!s.find('Share'));assert(s.find('Error'));s.dispose();
});
test('independent reload single flight, expiry retry and title/share continuity',async()=>{
 const s=view();const stale=s.find('iframe');s.reload();s.reload();assert.equal(s.requests.length,1);assert(!s.find('iframe'));assert.equal(s.requests[0].id,'a');s.requests[0].resolve('https://p7.invalid/fresh');await tick();
 assert.equal(s.find('iframe').props.src,'https://p7.invalid/fresh');stale.props.onError();assert(s.find('iframe'));assert.equal(s.find('Share').props.id,'a');assert.equal(s.find('iframe').props.title,'Document A');s.dispose();
});
test('independent entitlement denial discards expired source and retry can only request same note',async()=>{
 const s=view();s.find('iframe').props.onError();assert(s.find('Error'));s.reload();s.requests[0].reject(Error('403'));await tick();assert(!s.find('iframe'));assert(!s.find('Share'));s.reload();assert.equal(s.requests[1].id,'a');s.requests[1].resolve('https://p7.invalid/authorized');await tick();assert.equal(s.find('iframe').props.src,'https://p7.invalid/authorized');s.dispose();
});
for(const transition of ['bob','ABA','signout'])test(`independent ${transition} during authorization cannot publish late URL or reauthorize retired owner`,async()=>{
 const s=view();s.reload();s.auth(transition==='signout'?null:'bob');if(transition==='ABA')s.auth('alice');s.requests[0].resolve('https://p7.invalid/stale');await tick();assert(!s.find('iframe'));assert(s.find('Error'));s.reload();assert.equal(s.requests.length,1);s.dispose();
});
for(const disposition of ['resolve','reject'])test(`independent unmount during ${disposition} produces zero post-cleanup state writes`,async()=>{
 const s=view();s.reload();s.dispose();const before=s.retired[0].writes;s.requests[0][disposition](disposition==='resolve'?'https://p7.invalid/late':Error('late'));await tick();await tick();assert.equal(s.retired[0].writes,before);assert.equal(s.listeners.size,0);
});
test('independent paid Notes offline refusal and free-preview metadata authority preserved',async()=>{
 let invokes=0,metadata=false;
 const service=load('mobile-app/src/services/secureNotesService.ts',{'../config/paymentProvider':{isNonplayTestBuild:false},'../config/supabase':{supabase:{from(){return {select(){return this},eq(){return this},maybeSingle:async()=>({data:{is_free_preview:metadata},error:null})}},functions:{invoke:async()=>{invokes++;return {data:{url:'https://p7.invalid/preview'},error:null}}}}}});
 assert.equal(service.PAID_NOTES_OFFLINE_ALLOWED,false);await assert.rejects(service.getSecureNoteUrl('paid','offline',false),/online-only/);await assert.rejects(service.getSecureNoteUrl('paid','offline',true),/online-only/);assert.equal(invokes,0);
 metadata=true;assert.equal(await service.getSecureNoteUrl('free','offline',true),'https://p7.invalid/preview');assert.equal(invokes,1);
});
