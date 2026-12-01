import assert from "node:assert/strict";
import { handleAccess } from "../functions/question-paper-access/handler.ts";
import { PDFDocument } from "npm:pdf-lib@1.17.1";
const document=await PDFDocument.create();document.addPage();const valid=await document.save();
let anonymous=false,authenticated=true;let admin=false,visible=true,bytes=valid,mime='application/pdf',signs: any[]=[],receipts: unknown[]=[];
const query={select(){return this;},eq(){return this;},single:async()=>({data:visible?{id:'p',object_path:'11111111-1111-4111-8111-111111111111.pdf'}:null,error:null}),insert:async (data: unknown)=>{receipts.push(data);return {error:null};}};
const user={auth:{getUser:async()=>({data:{user:authenticated?{id:'u',is_anonymous:anonymous}:null},error:null})},rpc:async()=>({data:admin,error:null}),from:()=>query};
const server={from:()=>query,storage:{from:()=>({download:async()=>({data:new Blob([bytes as BlobPart],{type:mime}),error:null}),createSignedUrl:async(...args: unknown[])=>{signs.push(args);return {data:{signedUrl:'signed'},error:null};}})}};
const call=(body: unknown)=>handleAccess(new Request('https://test',{method:'POST',headers:{Authorization:'Bearer user'},body:JSON.stringify(body)}),user,server);
Deno.test("Question Paper signing and private validation boundaries",async()=>{
 anonymous=true;assert.equal((await call({action:'sign',id:'p'})).status,401);anonymous=false;
 authenticated=false;assert.equal((await call({action:'sign',id:'p'})).status,401);authenticated=true;
 assert.equal((await call({action:'sign',id:'p',expiresIn:999999})).status,200);assert.equal(signs[0][1],120);
 visible=false;assert.equal((await call({action:'sign',id:'p'})).status,403);assert.equal(signs.length,1);visible=true;
 const object_path='11111111-1111-4111-8111-111111111111.pdf';
 assert.equal((await call({action:'validate',object_path})).status,403);admin=true;
 const validated=await call({action:'validate',object_path});assert.equal(validated.status,200);assert.equal(receipts.length,1);assert.equal((await validated.json()).validated,true);
 for(const bad of [new Uint8Array(),new TextEncoder().encode('<html'),new Uint8Array(52428801)]) {bytes=bad;assert.equal((await call({action:'validate',object_path})).status,422);}
 bytes=valid;mime='text/html';assert.equal((await call({action:'validate',object_path})).status,422);assert.equal(receipts.length,1);
 console.log('PASS isolated server signing cap, visibility authorization and PDF byte validation');
});

// Auth/Storage are injected ports; these test handler policy, not hosted JWT
// cryptography, Auth availability or the deployed gateway configuration.
for (const credential of ['valid', 'missing', 'malformed', 'empty', 'expired', 'anonymous', 'foreign', 'admin-denied']) {
  Deno.test(`Question Paper credentials: ${credential}`, async () => {
    let reads = 0, storage = 0, authCalls = 0;
    const denied = ['expired', 'anonymous'].includes(credential);
    const client = {
      auth: { getUser: async () => { authCalls++; return { data: { user: denied ? null : { id: 'student' } }, error: credential === 'expired' ? { code: 'bad_jwt' } : null }; } },
      rpc: async () => ({ data: false, error: null }),
      from: () => { reads++; return { select() { return this; }, eq() { return this; }, single: async () => ({ data: credential === 'foreign' ? null : { id: 'paper', object_path: 'server-selected.pdf' }, error: null }) }; },
    };
    const privileged = { storage: { from: () => { storage++; return { createSignedUrl: async (path: string, ttl: number, options: unknown) => {
      assert.equal(path, 'server-selected.pdf'); assert.equal(ttl, 120);
      assert.deepEqual(options, { download: 'question-paper-paper.pdf' });
      return { data: { signedUrl: 'https://signed.invalid' }, error: null };
    } }; } } };
    const authorization = credential === 'missing' ? undefined : credential === 'malformed' ? 'Basic xyz' : credential === 'empty' ? 'Bearer ' : 'Bearer opaque-session';
    const request = new Request('https://test.invalid', { method: 'POST', headers: authorization ? { Authorization: authorization } : {},
      body: JSON.stringify({ action: credential === 'admin-denied' ? 'validate' : 'sign', id: 'paper', download: true, object_path: 'attacker-path.pdf', expiresIn: 86400 }) });
    const response = await handleAccess(request, client, privileged);
    const success = credential === 'valid';
    assert.equal(response.status, success ? 200 : ['foreign', 'admin-denied'].includes(credential) ? 403 : 401);
    assert.equal(storage, success ? 1 : 0);
    if (['missing', 'malformed', 'empty'].includes(credential)) assert.equal(authCalls, 0);
    if (!success && credential !== 'foreign') assert.equal(reads, 0);
    assert.equal(response.headers.get('Cache-Control'), 'no-store');
  });
}

for (const action of ['sign', 'validate']) for (const credential of ['missing', 'malformed', 'expired']) {
  Deno.test(`Question Paper ${action} denies ${credential} before privileged effects`, async () => {
    const auth: Record<string, string> = credential === 'missing' ? {} : { Authorization: credential === 'malformed' ? 'Bearer one two' : 'Bearer expired-session' };
    const deniedClient = {
      auth: { getUser: async () => ({ data: { user: null }, error: { code: 'bad_jwt' } }) },
      rpc() { throw Error('Authorization bypass'); }, from() { throw Error('Authorization bypass'); },
    };
    const response = await handleAccess(new Request('https://test.invalid', { method: 'POST', headers: auth,
      body: JSON.stringify({ action, id: 'p', download: false }) }), deniedClient, new Proxy({}, { get() { throw Error('Privileged client accessed'); } }));
    assert.equal(response.status, 401);
  });
}
