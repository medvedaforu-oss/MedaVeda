"""Exact owner-approved single-endpoint metadata bracket; no invocations or retries."""
import datetime, hashlib, json, re, urllib.request, urllib.error
from pathlib import Path

OUT = Path(__file__).resolve().parent
if (OUT/'ref03-endpoint-evidence.json').exists():
    raise SystemExit('Approved metadata request budget already consumed; no repeat collection.')
ROOT = OUT.parents[3]
REF = 'xbvenkfmesugrbjuufyw'
SLUGS = ['razorpay-webhook','verify-payment','play-payment-worker',
         'razorpay-compensation-worker','verify-play-purchase','verify-standalone-play-purchase']
RETAINED = ROOT/'docs/audit/play-production-readiness-final/phase-9a-evidence'
state = {'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'metadata_requests':0,'source_bundle_requests':0,'source_bytes':0,
         'before':{},'after':{},'retained':{},'status':'IN_PROGRESS'}
def save():
    (OUT/'ref03-endpoint-evidence.json').write_text(json.dumps(state,indent=2)+'\n')
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise RuntimeError('Redirect refused; stop without follow-up')
opener=urllib.request.build_opener(NoRedirect())
def metadata(slug):
    assert slug in SLUGS and state['metadata_requests']<12
    state['metadata_requests']+=1
    save()
    token=(Path.home()/'.supabase/access-token').read_text().strip()
    assert token.startswith('sbp_') and not any(c.isspace() for c in token)
    req=urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/functions/{slug}',
                              headers={'Authorization':'Bearer '+token},method='GET')
    with opener.open(req,timeout=30) as res:
        raw=res.read(262145)
        if len(raw)>262144: raise RuntimeError('Metadata response cap exceeded')
        d=json.loads(raw)
    if d.get('slug',d.get('name'))!=slug: raise RuntimeError('Endpoint identity mismatch')
    return {'revision':d.get('version'),'deployed_at':d.get('updated_at'),
            'status':d.get('status'),'bundle_hash':d.get('ezbr_sha256'),
            'verify_jwt':d.get('verify_jwt')}
try:
    for slug in SLUGS:
        state['before'][slug]=metadata(slug); save()
    for slug in SLUGS:
        p=RETAINED/('connector-'+slug+'.json')
        d=json.loads(p.read_text()); d=json.loads(d['content'][0]['text'])
        m=state['before'][slug]
        if not m['bundle_hash'] or d.get('ezbr_sha256')!=m['bundle_hash']:
            raise RuntimeError('Retained source identity differs; source bundle inspection required: '+slug)
        files=d.get('files',[])
        names={f['name'] for f in files}
        if 'functions/'+slug+'/index.ts' not in names: raise RuntimeError('Incomplete retained entrypoint: '+slug)
        # Check relative first-party imports using both encoded and ordinary retained source forms.
        import posixpath
        for f in files:
            source=f['content'].replace('\\"','"')
            for rel in re.findall(r'(?:from\s+|import\s*)[\"\'](\.[^\"\']+)[\"\']',source):
                target=posixpath.normpath(posixpath.join(posixpath.dirname(f['name']),rel))
                if target not in names: raise RuntimeError('Incomplete retained local import closure: '+slug)
        state['retained'][slug]={'source':str(p.relative_to(ROOT)),
             'archive_file_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
             'bundle_identity_matches':True,'relative_import_closure_complete':True,
             'modules':[{'path':f['name'],'sha256':hashlib.sha256(f['content'].encode()).hexdigest(),
                         'bytes':len(f['content'].encode())} for f in files
                        if f['name'].startswith('functions/') or f['name']=='deno.json']}
        save()
    for slug in SLUGS:
        state['after'][slug]=metadata(slug); save()
        if state['after'][slug]!=state['before'][slug]: raise RuntimeError('Bracket drift: '+slug)
    state['status']='PASS_STABLE_BRACKET_RETAINED_SOURCES_REUSED'
except Exception as e:
    state['status']='STOPPED_NO_RETRY'
    state['error_class']=type(e).__name__
    if isinstance(e,urllib.error.HTTPError): state['http_status']=e.code
    elif isinstance(e,RuntimeError): state['reason']=str(e)
finally:
    state['finished_at']=datetime.datetime.now(datetime.timezone.utc).isoformat(); save()
print(json.dumps(state,indent=2))
