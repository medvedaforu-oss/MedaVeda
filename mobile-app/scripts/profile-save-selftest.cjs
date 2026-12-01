const assert=require('node:assert/strict');
const {harness,load,jsx,nodes,tick}=require('./ui-harness.cjs');
function fixture() {
 const h=harness();let owner='buyer',epoch=1,updates=[],phones=[],pending,mode='ok',resource={key:'buyer:1',value:{uid:'buyer',name:'Database name',mobile:'+911234567890'},loading:false,error:null,retry(){}};
 const services={updateUserProfile:(uid,patch)=>{updates.push({uid,patch});return mode==='pending'?new Promise((resolve,reject)=>pending={resolve,reject}):mode==='fail'?Promise.reject(Error('unknown outcome')):Promise.resolve();},changeMyPhone:async phone=>{phones.push(phone);return mode==='phone-fail'?'rate_limited':'ok';},fetchUserProfile:async()=>resource.value};
 const mocks={react:h.react,'react/jsx-runtime':jsx,'react-native':Object.assign(Object.fromEntries(['View','Text','TextInput','ScrollView','KeyboardAvoidingView','ActivityIndicator'].map(x=>[x,x])),{StyleSheet:{create:x=>x}}),'@react-navigation/native':{useNavigation:()=>({goBack(){}})},'../../hooks/useAccountProfile':{__esModule:true,default:()=>resource},'../../components/CustomButton':{__esModule:true,default:'Button'},'../../components/ErrorState':{__esModule:true,default:'Error'},'../../services/authState':{getCurrentUser:()=>({id:owner}),getAuthEpoch:()=>epoch},'../../services/usersService':services,'../../utils/phone':{normalizePhoneNumber:x=>x}};
 for(const [p,key]of [['colors','COLORS'],['radius','RADIUS'],['spacing','SPACING']])mocks['../../theme/'+p]={[key]:{}};
 const Screen=load('mobile-app/src/screens/profile/EditProfileScreen.tsx',mocks).default;
 const render=()=>h.render(()=>{const tree=Screen();return typeof tree.type==='function'?tree.type(tree.props):tree;});
 const button=title=>nodes(render()).find(n=>n.type==='Button'&&n.props.title===title);
 return {render,button,updates,phones,setMode:v=>mode=v,pending:()=>pending,setResource:r=>resource={...resource,...r},changeOwner(){owner='other';epoch++;},close:()=>h.unmount()};
}
(async()=>{
 let cases=0;
 for(const initial of [{loading:true},{error:'offline',value:null}]){const f=fixture();f.setResource(initial);assert(!nodes(f.render()).some(n=>n.type==='TextInput'));f.close();cases++;}
 let f=fixture();assert.equal(nodes(f.render()).find(n=>n.type==='TextInput').props.value,'Database name');
 f.setMode('pending');const save=f.button('Save profile');save.props.onPress();save.props.onPress();assert.equal(f.updates.length,1);f.pending().resolve();await tick();assert.match(JSON.stringify(f.render()),/Profile saved successfully/);assert.equal(f.phones.length,0);f.close();cases++;
 f=fixture();f.setMode('fail');f.button('Save profile').props.onPress();await tick();assert.match(JSON.stringify(f.render()),/Save could not be confirmed/);assert(f.button('Save profile').props.disabled);assert.equal(f.phones.length,0);f.setMode('ok');f.button('Reload saved profile').props.onPress();await tick();assert(!f.button('Save profile').props.disabled);f.button('Save profile').props.onPress();await tick();assert.match(JSON.stringify(f.render()),/Profile saved successfully/);f.close();cases++;
 f=fixture();nodes(f.render()).filter(n=>n.type==='TextInput')[1].props.onChangeText('+919999999999');f.setMode('phone-fail');f.button('Save profile').props.onPress();await tick();assert.match(JSON.stringify(f.render()),/Name saved. Phone not changed/);assert.equal(f.updates.length,1);assert.equal(f.phones.length,1);f.close();cases++;
 f=fixture();nodes(f.render()).filter(n=>n.type==='TextInput')[1].props.onChangeText('+919999999999');f.setMode('pending');f.button('Save profile').props.onPress();f.changeOwner();f.pending().resolve();await tick();assert.equal(f.phones.length,0);assert.doesNotMatch(JSON.stringify(f.render()),/Profile saved successfully/);f.close();cases++;
 console.log(`PASS ${cases} profile initial loading/error, database-authoritative name, duplicate-save, uncertain write/reload/retry, partial phone failure and account-switch scenarios`);
})().catch(e=>{console.error(e);process.exitCode=1});
