const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const file=(process.env.AUDIT_BASELINE||'')+'website/assets/js/account-verified.js';
async function run(result,{client=true,reject=false,fragment={type:'signup',accessToken:'synthetic'}}={}){const states=[],text={};vm.runInNewContext(fs.readFileSync(file,'utf8'),{window:{MedVedaAuth:{readFragment:()=>fragment,friendlyError:()=> 'Invalid link',newClient:()=>client?{auth:{getUser:async()=>{if(reject)throw Error('offline');return result}}}:null,show:x=>states.push(x),setText:(k,v)=>text[k]=v}}});await new Promise(r=>setImmediate(r));return {states,text}}
(async()=>{
const base=(process.env.AUDIT_BASELINE||'')+'website/';
const window={};
vm.runInNewContext(fs.readFileSync(base+'assets/js/auth-common.js','utf8'),{window});
for(const errorCode of ['otp_expired','access_denied','unknown']){
 const helpers=window.MedVedaAuth;
 assert.doesNotMatch(helpers.friendlyError({errorCode},'verification'),/request a new|resend/i);
 assert.match(helpers.friendlyError({errorCode}),/request a new/i,'password reset instructions preserved');
}
for(const path of ['account-verified.html','_src/pages/account-verified.html','assets/js/account-verified.js']){
 const content=fs.readFileSync(base+path,'utf8');
 assert.doesNotMatch(content,/request a new|resend|very likely verified/i);
 if(path.endsWith('.html'))assert.match(content,/href="\/contact"/);
}
const faq=fs.readFileSync(base+'faq.html','utf8');
const answers=[...faq.matchAll(/<details><summary>[^<]*verification[^<]*<\/summary>(.*?)<\/details>/gi)];
assert.equal(answers.length,2);
for(const [,answer]of answers){assert.doesNotMatch(answer,/request a new|resend/i);assert.match(answer,/href="\/contact"/);}
console.log('PASS WEB-01 missing and expired links, confirmation and reset wording, support links');
for(const [value,opts]of [[{data:{user:null},error:{message:'bad token'}},{}],[{},{}],[null,{}],[{}, {reject:true}],[{}, {client:false}],[{data:{user:{email:'synthetic@invalid'}}},{}]]){const r=await run(value,opts);assert.ok(!r.states.includes('state-success'),'unverified result must not claim success');assert.equal(r.states.at(-1),'state-error')}
const r=await run({data:{user:{email:'synthetic@invalid',email_confirmed_at:'2026-11-12T00:00:00Z'}},error:null});assert.equal(r.states.at(-1),'state-success');assert.equal(r.text['verified-email'],'synthetic@invalid');
assert.equal((await run(null,{fragment:{}})).states.at(-1),'state-empty');console.log('PASS AUD-020 token rejection, outage, absent SDK/user/confirmation fail visibly; confirmed user succeeds');})().catch(e=>{console.error(e);process.exitCode=1});
