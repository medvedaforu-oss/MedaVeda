const assert=require('node:assert/strict');const {load,tick}=require('./ui-harness.cjs');
const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return {promise,resolve,reject}};
function fixture(mode='network') {
 const timers=new Map(),removed=[],network=deferred(),picker=deferred(),create=deferred(),write=deferred();let cancel=0,creates=0,current=true;
 const globals={setTimeout:(fn,ms)=>{const id={};timers.set(id,{fn,ms});return id},clearTimeout:id=>timers.delete(id)};
 const fs={cacheDirectory:'file:///medium/',EncodingType:{Base64:'base64'},createDownloadResumable:(_,uri)=>({downloadAsync:()=>mode==='network'?network.promise:Promise.resolve({status:200,headers:{'content-type':'application/pdf'}}),cancelAsync:async()=>{cancel++;}}),getInfoAsync:async()=>({exists:true,size:12}),readAsStringAsync:async()=> 'JVBERi0=',deleteAsync:async uri=>removed.push(uri),writeAsStringAsync:()=>mode==='write'?write.promise:Promise.resolve(),StorageAccessFramework:{requestDirectoryPermissionsAsync:()=>mode==='picker'?picker.promise:Promise.resolve({granted:true,directoryUri:'content://folder'}),createFileAsync:()=>{creates++;return mode==='create'?create.promise:Promise.resolve('content://medium.pdf')}}};
 const native=load('mobile-app/src/features/question-papers/download.native.ts',{'expo-file-system/legacy':fs,'react-native':{Platform:{OS:'android'}},'react-native-blob-util':{__esModule:true,default:{ios:{}}}},globals);
 return {native,network,picker,create,write,removed,timers,start:signal=>native.downloadPaper('https://synthetic.invalid/p.pdf','synthetic',()=>current,signal),timeout(ms){const timer=[...timers.values()].find(t=>t.ms===ms);assert(timer,`Missing ${ms} deadline`);timer.fn();},cancelled:()=>cancel,creates:()=>creates,change(){current=false}};
}
(async()=>{
 let cases=0,f=fixture();let p=f.start();const rejected=assert.rejects(p,/timed out/);f.timeout(45000);await rejected;await tick();assert.equal(f.cancelled(),1);assert(f.removed.some(uri=>uri.startsWith('file:')));f.network.resolve({status:200,headers:{}});await tick();assert.equal(f.creates(),0);cases++;
 f=fixture();const c=new AbortController();p=f.start(c.signal);const cancelled=assert.rejects(p,/cancelled/);c.abort();await cancelled;await tick();assert.equal(f.cancelled(),1);assert.equal(f.timers.size,0);cases++;
 for(const [mode,ms]of [['picker',120000],['create',15000],['write',30000]]) {
  f=fixture(mode);p=f.start();const denied=assert.rejects(p,/timed out|in time/);await tick();f.timeout(ms);await denied;await tick();
  if(mode==='picker'){await assert.rejects(f.start(),/dismiss.*picker/);f.picker.resolve({granted:true,directoryUri:'content://late'});await tick();assert.equal(f.creates(),0)}
  if(mode==='create'){f.create.resolve('content://late-created.pdf');await tick();assert(f.removed.includes('content://late-created.pdf'))}
  if(mode==='write'){f.write.resolve();await tick();assert(f.removed.includes('content://medium.pdf'))}
  cases++;
 }
 f=fixture('ok');assert.match(await f.start(),/saved/);assert.equal(f.creates(),1);assert.equal(f.timers.size,0);cases++;
 f=fixture('ok');f.change();await assert.rejects(f.start(),/Account/);assert.equal(f.creates(),0);cases++;
 // A signing call that ignores AbortSignal still releases the waiting UI.
 const timers=new Map();const service=load('mobile-app/src/features/question-papers/service.ts',{'../../config/supabase':{supabase:{functions:{invoke:()=>new Promise(()=>{})}}},'../../services/authState':{getCurrentUser:()=>({id:'A'})}},{setTimeout:(fn,ms)=>{timers.set(ms,fn);return ms},clearTimeout:id=>timers.delete(id)});
 const signed=assert.rejects(service.getPaperUrl('11111111-1111-4111-8111-111111111111'),/timed out/);timers.get(15000)();await signed;cases++;
 console.log(`PASS ${cases} actual signing/download deadlines, native cancellation, late cleanup, stuck-picker serialization, export and authorization cases`);
})().catch(e=>{console.error(e);process.exitCode=1});

// Native preview deadline and its success cancellation, using the actual hook.
(async()=>{
 const {harness}=require('./ui-harness.cjs'),h=harness(),timers=new Map();let retries=0;
 const resource={value:'https://synthetic.invalid/p.pdf',loading:false,isCurrent:()=>true,retry(){retries++}};
 const hook=load('mobile-app/src/features/question-papers/usePaperPdf.ts',{react:h.react,'@react-navigation/native':{useFocusEffect:fn=>h.react.useEffect(fn,[fn])},'../../hooks/useCourseYear':{__esModule:true,default:()=>({courseId:'c'})},'../../services/courseState':{getCourseYear:()=>({courseId:'c'}),subscribeCourseYear:()=>()=>{}},'../../services/authState':{getCurrentUser:()=>({id:'A'}),getAuthEpoch:()=>1,subscribeAuthUser:()=>()=>{}},'./service':{},'./download':{},'./usePaperResource':{__esModule:true,default:()=>resource}},{setTimeout:(fn,ms)=>{timers.set(ms,fn);return ms},clearTimeout:ms=>timers.delete(ms)}).default;
 const render=()=>h.render(()=>hook('paper','c'));render();assert(timers.has(30000));timers.get(30000)();assert.match(render().error,/preview timed out/);render().retry();assert.equal(retries,1);assert.equal(render().error,'');
 resource.value='https://synthetic.invalid/retry.pdf';render();render().onViewerLoaded();assert.equal(timers.size,0);h.unmount();
 console.log('PASS 3 native preview timeout/retry/success deadline cases');
})().catch(e=>{console.error(e);process.exitCode=1});

(async()=>{
 const {withDeadline}=load('mobile-app/src/utils/deadline.ts',{});
 await assert.rejects(withDeadline(()=>Promise.reject(undefined),100,'late'),error=>error===undefined);
 await assert.rejects(withDeadline(()=>{throw undefined},100,'late'),error=>error===undefined);
 assert.equal(await withDeadline(()=>Promise.resolve(undefined),100,'late'),undefined);
 const controller=new AbortController();controller.abort();let called=false;
 await assert.rejects(withDeadline(()=>{called=true;return Promise.resolve()},100,'late',controller.signal),/cancelled/);assert.equal(called,false);
 console.log('PASS 4 shared deadline undefined success/rejection, synchronous rejection and pre-cancelled operation cases');
})().catch(e=>{console.error(e);process.exitCode=1});
