const assert=require('node:assert/strict');const {harness,load,tick}=require('./ui-harness.cjs');
(async()=>{
 const h=harness(),listeners=new Set(),requests=[];let owner='A',epoch=1;
 const hook=load('mobile-app/src/hooks/useAccountProfile.ts',{react:h.react,'@react-navigation/native':{useFocusEffect:fn=>h.react.useEffect(fn,[fn])},'../services/authState':{getAuthEpoch:()=>epoch,getCurrentUser:()=>({id:owner}),subscribeAuthUser:fn=>{listeners.add(fn);return()=>listeners.delete(fn)}},'../services/usersService':{fetchUserProfile:uid=>new Promise((resolve,reject)=>requests.push({uid,resolve,reject}))}}).default;
 const render=()=>h.render(hook);assert.equal(render().loading,true);requests[0].reject(Error('offline'));await tick();assert(render().error);assert.equal(render().value,null);
 render().retry();render();requests[1].resolve({uid:'A',name:'A name'});await tick();assert.equal(render().value.name,'A name');
 render().retry();render();assert.equal(render().value.name,'A name','Same-account refresh preserves confirmed data');
 owner='B';epoch++;listeners.forEach(fn=>fn());assert.equal(render().value,null);requests[2].resolve({uid:'A',name:'stale A'});await tick();assert.equal(render().value,null);requests[3].resolve({uid:'B',name:'B name'});await tick();assert.equal(render().value.name,'B name');
 owner='A';epoch++;listeners.forEach(fn=>fn());assert.equal(render().value,null);h.unmount();requests[4].resolve({uid:'A',name:'unmounted'});await tick();assert.equal(listeners.size,0);
 console.log('PASS 5 profile loading/error/retry, retained refresh, account switch, late response and unmount scenarios');
})().catch(e=>{console.error(e);process.exitCode=1});
