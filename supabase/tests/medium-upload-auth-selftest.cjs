const assert = require('node:assert/strict');
const { load } = require('../../mobile-app/scripts/ui-harness.cjs');
async function run(options = {}, json = true) {
  let handler, effects = 0;
  const { user = true, admin = true, adminError = null, settings = { require_mfa: true }, settingsError = null, aal = 'aal1' } = options;
  const db = { storage: {from:()=>({getPublicUrl:()=>({data:{publicUrl:'https://synthetic.invalid/note.pdf'}}),upload:async()=>{effects++;return {error:null}}})}, from(table) { return { insert:async()=>{effects++;return {error:null}},update(){effects++;return this},select() { return this; }, eq() { return this; },
    async maybeSingle() { if(table==='note_upload_requests')return {data:{request_id:'synthetic'},error:null};return table === 'admins'
      ? { data: admin ? { id: 'admin' } : null, error: adminError }
      : { data: settings, error: settingsError }; } }; } };
  load('supabase/functions/upload-note-pdf/index.ts', {
    '../_shared/supabaseAdmin.ts': { supabaseAdmin: db, getUserFromAuthHeader: async () => user ? { id: 'admin' } : null, aalFromAuthHeader: () => aal },
    '../_shared/cors.ts': { handleOptions: () => null, jsonResponse: (b, status = 200) => Response.json(b, { status }) },
    '../_shared/noteQuarantine.ts': { handleQuarantine: async () => { effects++; return Response.json({ ok: true }); } },
    '../_shared/boundedFormData.ts': { boundedFormData: async () => { effects++; return new FormData(); }, UploadBodyError: class extends Error {} },
    '../_shared/rateLimit.ts': { withinLimit: async () => { effects++; return true; } },
    '../_shared/notePdfHash.ts': {sha256Hex:async()=> 'synthetic-hash'}, '../_shared/notePdfUpload.ts': {parseNotePdfUpload:async()=>({bytes:new Uint8Array([1,2,3]),requestId:'synthetic'})},
  }, { Deno: { serve: fn => { handler = fn; } }, console: { error() {} } });
  const response = await handler(new Request('https://synthetic.invalid', { method: 'POST', headers: { 'content-type': json ? 'application/json' : 'multipart/form-data' }, body: '{}' }));
  const body = await response.json();
  assert.ok(!JSON.stringify(body).includes('sensitive-policy'), 'no configuration details in responses');
  return { status: response.status, effects };
}
(async () => {
  let cases = 0;
  const denials = [
    [{ user: false }, 401], [{ admin: false }, 403], [{ adminError: { message: 'sensitive-policy' } }, 503],
    [{ settings: null }, 503], [{ settings: {} }, 503], [{ settingsError: { message: 'sensitive-policy' } }, 503],
    ...[null, 'true', 'false', 0, 1, [], {}].map(require_mfa => [{ settings: { require_mfa } }, 503]),
    [{ aal: 'aal1' }, 403], [{ aal: null }, 403], [{ aal: 'aal3' }, 403],
    [{ settings: { require_mfa: false }, aal: null }, 403],
  ];
  for (const json of [true, false]) for (const [options, status] of denials) {
    const actual = await run(options, json); assert.equal(actual.status, status); assert.equal(actual.effects, 0); cases++;
  }
  for (const options of [{ aal: 'aal2' }, { settings: { require_mfa: false }, aal: 'aal1' }, { settings: { require_mfa: false }, aal: 'aal2' }]) {
    const actual = await run(options); assert.equal(actual.status, 200); assert.equal(actual.effects, 1); cases++;
  }
  for (const options of [{aal:'aal2'},{settings:{require_mfa:false},aal:'aal1'}]) {
    const actual=await run(options,false);assert.equal(actual.status,200);assert.equal(actual.effects,5);cases++;
  }
  console.log(`PASS ${cases} upload authorization cases: both upload paths fail closed before side effects; valid admins reach quarantine`);
})().catch(e => { console.error(e); process.exitCode = 1; });
