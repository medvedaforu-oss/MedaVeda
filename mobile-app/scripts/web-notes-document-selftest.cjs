const {test}=require('node:test');
const assert=require('node:assert/strict');
const {load,harness,nodes,tick}=require('./ui-harness.cjs');
// Generic keyed component boundary; production component/hooks are executed.
// This exercises React's key contract with the existing hook harness, not a browser.
function setup(){
 const s={params:{noteId:'A',pdfUrl:'https://files.invalid/A',title:'Title A'},user:'owner',epoch:1,requests:[],listeners:new Set(),unsubscribed:0};let h,key,component;
 const react=Object.fromEntries(['useEffect','useRef','useState'].map(name=>[name,(...args)=>h.react[name](...args)]));react.createElement=(type,props)=>({type,props});
 const jsx={jsx:(type,props,key)=>({type,props,key}),jsxs:(type,props,key)=>({type,props,key})};
 const Screen=load('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx',{
 react,'react/jsx-runtime':jsx,'react-native':{View:'View',Text:'Text',TouchableOpacity:'Button',StyleSheet:{create:x=>x}},
 '@react-navigation/native':{useRoute:()=>({params:s.params}),useNavigation:()=>({goBack(){s.backs=(s.backs??0)+1}})},
 '../../components/ErrorState':{__esModule:true,default:'Error'},'../../features/sharing/ContentShareButton':{__esModule:true,default:'Share'},
 '../../config/supabase':{supabase:{auth:{onAuthStateChange:fn=>{s.listeners.add(fn);return {data:{subscription:{unsubscribe(){s.listeners.delete(fn);s.unsubscribed++}}}}}}}},
 '../../services/authState':{getCurrentUser:()=>s.user?{id:s.user}:null,getAuthEpoch:()=>s.epoch},
 '../../services/secureNotesService':{getSecureNoteUrl:id=>new Promise((resolve,reject)=>s.requests.push({id,resolve,reject}))}
 }).default;
 s.render=()=>{const root=Screen();assert.equal(typeof root.type,'function');if(key!==root.key||component!==root.type){h?.unmount();h=harness();key=root.key;component=root.type;}s.tree=nodes(h.render(()=>root.type(root.props)));return s.tree};
 s.pdf=()=>s.render().find(n=>n.type==='iframe');s.error=()=>s.render().find(n=>n.type==='Error');
 s.reload=()=>{const tree=s.render();return (tree.find(n=>n.type==='Button')??tree.find(n=>n.type==='Error')).props[tree.some(n=>n.type==='Button')?'onPress':'onRetry']()};
 s.route=(id,url='https://files.invalid/'+id)=>{s.params={noteId:id,pdfUrl:url,title:'Title '+id};return s.render()};
 s.auth=(user,epoch=s.epoch+1)=>{s.user=user;s.epoch=epoch;s.listeners.forEach(fn=>fn('SIGNED_IN',user?{user:{id:user}}:null))};
 s.unmount=()=>h?.unmount();s.render();return s;
}
test('initial A and same-instance A to B have consistent source/title/share; old subscription cleaned',()=>{
 const s=setup();assert.equal(s.pdf().props.src,'https://files.invalid/A');s.route('B');assert.equal(s.pdf().props.src,'https://files.invalid/B');assert.equal(s.pdf().props.title,'Title B');assert.equal(s.render().find(n=>n.type==='Share').props.id,'B');assert.equal(s.listeners.size,1);assert.equal(s.unsubscribed,1);s.unmount();assert.equal(s.listeners.size,0);
});
test('A B A and same-ID changed URL reset document state',()=>{
 const s=setup();s.pdf().props.onError();assert(s.error());s.route('B');assert(s.pdf());s.route('A');assert(s.pdf());s.route('A','https://files.invalid/A-new');assert.equal(s.pdf().props.src,'https://files.invalid/A-new');s.unmount();
});
for(const kind of ['success','error'])test(`route change during authorization suppresses late A ${kind}`,async()=>{
 const s=setup();const work=s.reload();assert.equal(s.pdf(),undefined);s.route('B');kind==='success'?s.requests[0].resolve('https://files.invalid/A-late'):s.requests[0].reject(Error('denied'));await work;await tick();await tick();assert.equal(s.pdf().props.src,'https://files.invalid/B');assert.equal(s.error(),undefined);s.unmount();
});
for(const url of [undefined,'','http://insecure.invalid/B','file:///paid.pdf'])test(`invalid B URL ${url} cannot reuse A`,()=>{
 const s=setup();s.params={noteId:'B',pdfUrl:url,title:'Title B'};s.render();assert.equal(s.pdf(),undefined);assert(s.error());s.unmount();
});
test('missing B parameters do not retain A or its share control',()=>{const s=setup();s.params={};assert(!s.render().some(n=>n.type==='iframe'||n.type==='Share'));assert(s.error());s.unmount()});
test('late iframe error from A does not modify B, including B A cycle',()=>{
 const s=setup(),old=s.pdf();s.route('B');old.props.onError();assert(s.pdf());s.route('A');old.props.onError();assert(s.pdf());s.unmount();
});
test('manual reload/expired-link error authorizes current note only and discards old iframe callbacks',async()=>{
 const s=setup();s.route('B');const old=s.pdf();old.props.onError();assert(s.error());const work=s.reload();assert.equal(s.requests[0].id,'B');s.requests[0].resolve('https://files.invalid/B-fresh');await work;await tick();assert.equal(s.pdf().props.src,'https://files.invalid/B-fresh');old.props.onError();assert(s.pdf());s.unmount();
});
test('entitlement denial shows error, no public or expired URL fallback',async()=>{
 const s=setup();const work=s.reload();s.requests[0].reject(Error('403'));await work;await tick();assert(s.error());assert.equal(s.pdf(),undefined);s.unmount();
});
for(const change of ['other','ABA'])test(`account ${change} during load suppresses late success and further reload`,async()=>{
 const s=setup();const work=s.reload();s.auth('other');if(change==='ABA')s.auth('owner');s.requests[0].resolve('https://files.invalid/stale');await work;await tick();assert.equal(s.pdf(),undefined);assert(s.error());const before=s.requests.length;await s.reload();assert.equal(s.requests.length,before);s.unmount();
});
test('unmount during authorization cleans subscription and suppresses response/error effects',async()=>{
 for(const rejected of [false,true]){const s=setup();const work=s.reload();s.unmount();assert.equal(s.listeners.size,0);rejected?s.requests[0].reject(Error('late')):s.requests[0].resolve('https://files.invalid/late');await work;await tick();assert.equal(s.unsubscribed,1);}
});
