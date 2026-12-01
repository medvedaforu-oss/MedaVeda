"""Only private disposable PostgreSQL experiments. No inherited targets/credentials."""
from pathlib import Path
import os,sys,json,subprocess,hashlib,re
ROOT=Path('/home/ganeshp8545/AyurPulse');OUT=Path(__file__).resolve().parent
META=json.loads((OUT/'instance.json').read_text());ENV=META['environment'];PG=Path('/usr/lib/postgresql/17/bin')
assert META['prepared'] and META['identity']['listen']=='' and META['identity']['addr'] is None
assert Path(ENV['PGHOST']).resolve()==Path(ENV['PGHOST']) and ENV['PGHOST'].startswith('/tmp/medveda-ref03-final-')
P=[str(PG/'psql'),'-XqAtw','-v','ON_ERROR_STOP=1'];STEPS=[]
def sql(q,db=None,error=False):
 r=subprocess.run(P+['-d',db or ENV['PGDATABASE']],input=q,env=ENV,cwd=ROOT,text=True,capture_output=True,timeout=240)
 STEPS.append(dict(sql=q,database=db or ENV['PGDATABASE'],exit=r.returncode,stdout=r.stdout,stderr=r.stderr));(OUT/('runner-'+sys.argv[1]+'-transcript.json')).write_text(json.dumps(STEPS,indent=2)+'\n')
 if not error:assert r.returncode==0,r.stderr[-4000:]
 return r if error else r.stdout.strip()
def j(q,db=None):return json.loads(sql(q,db).splitlines()[-1])
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n')
CAT="""select coalesce(jsonb_agg(jsonb_build_object('signature',p.oid::regprocedure::text,'definition',pg_get_functiondef(p.oid),'sha256',encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex'),'owner',pg_get_userbyid(p.proowner),'acl',p.proacl::text,'volatility',p.provolatile,'definer',p.prosecdef,'settings',p.proconfig) order by p.oid::regprocedure::text),'[]'::jsonb) from pg_proc p where pronamespace='public'::regnamespace and prokind='f';"""
if sys.argv[1]=='reconcile':
 old=ROOT/'docs/audit/play-production-readiness-final/phase-8-evidence'
 retained=json.loads((old/'hosted-functions.json').read_text())
 latest=json.loads((ROOT/'docs/audit/medveda-master-production-release/continuation/b-shared/postflight.json').read_text())['public_function_fingerprints']
 before=j(CAT);save('replayed-functions.json',before);by={r['signature']:r for r in before};known={r['signature']:r for r in retained};changes=[]
 for r in latest:
  sig=r['signature'];local=by.get(sig);expected=r['definition_sha256']
  if local and local['sha256']==expected:continue
  assert sig in known and known[sig]['definition_sha256']==expected,('no retained exact definition',sig)
  sql(known[sig]['definition']);changes.append(dict(signature=sig,before=local['sha256'] if local else None,after=expected))
 # Match function ACLs explicitly to the later retained fingerprint list.
 for r in latest:
  sig=r['signature'];sql('revoke all on function public.'+sig+' from public,anon,authenticated,service_role;')
  for acl in r['acl']:
   role,perm=acl.split('=',1)
   if role!='postgres' and 'X' in perm:sql('grant execute on function public.'+sig+' to '+(role or 'public')+';')
 after=j(CAT);save('baseline-functions.json',after)
 assert len(after)==len(latest)==171
 assert all(next(x for x in after if x['signature']==r['signature'])['sha256']==r['definition_sha256'] for r in latest)
 save('hosted-definition-reconciliation.json',dict(functions=171,exact_hash_matches=171,substitutions=changes,source='phase-8 full definitions bracketed by b-shared postflight fingerprints; no newer local definition silently accepted'))
 comparisons={}
 for name,keys in [('relations',['schema','name']),('columns',['schema','relation','column']),('constraints',['schema','relation','name']),('indexes',['schema','relation','name']),('triggers',['schema','relation','name']),('policies',['schemaname','tablename','policyname'])]:
  q=json.loads((old/('hosted-'+name+'-sql.json')).read_text())['query'];q=q[q.index('SELECT'):q.rfind('ROLLBACK;')].strip().rstrip(';')
  rows=j('select coalesce(jsonb_agg(to_jsonb(x)),\'[]\'::jsonb) from ('+q+') x;');save('baseline-'+name+'.json',rows)
  def norm(r):
   return {k:v for k,v in r.items() if k not in ['total_bytes']}
  retained_rows=[r for r in json.loads((old/('hosted-'+name+'.json')).read_text()) if r.get('schema',r.get('schemaname'))=='public']
  local_rows=[r for r in rows if r.get('schema',r.get('schemaname'))=='public']
  a={tuple(r[k] for k in keys):norm(r) for r in retained_rows};b={tuple(r[k] for k in keys):norm(r) for r in local_rows}
  comparisons[name]=dict(retained=len(a),local=len(b),missing=[a[k] for k in a.keys()-b.keys()],extra=[b[k] for k in b.keys()-a.keys()],different=[dict(key=k,retained=a[k],local=b[k]) for k in a.keys()&b.keys() if a[k]!=b[k]])
 save('baseline-schema-comparison.json',comparisons)
 sql("update public.referral_settings set enabled=true,friend_discount_percent=15,friend_discount_max=50,referrer_credit_amount=50,credit_hold_days=1,credit_expiry_days=30,wallet_max_percent=70,wallet_product_types=array['notes','notes_bundle'],apply_window_days=2,require_verified_phone=false,max_referrals_per_user=5 where id=true;")
 sql('create database ap_ci_ref03_candidate template '+ENV['PGDATABASE']+';',db='postgres')
 migration=ROOT/'supabase/migrations/20261129210503_ref03_transaction_coordination.sql'
 assert hashlib.sha256(migration.read_bytes()).hexdigest()=='2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878'
 sql(migration.read_text(),db='ap_ci_ref03_candidate');candidate=j(CAT,db='ap_ci_ref03_candidate');save('candidate-functions.json',candidate)
 delta=[dict(signature=a['signature'],old=a['sha256'],new=b['sha256']) for a,b in zip(after,candidate) if a!=b]
 assert [x['signature'] for x in delta]==['apply_referral_code(text)','wallet_lock_order_parties(text)'];save('function-delta.json',delta)
 for a,b in zip(after,candidate):
  assert {k:v for k,v in a.items() if k not in ['sha256','definition']}=={k:v for k,v in b.items() if k not in ['sha256','definition']}
 print('PASS exact 171 retained function hashes; candidate changes only two functions. Schema differences:')
 for k,v in comparisons.items():print(k, {a:len(v[a]) for a in ['missing','extra','different']})
elif sys.argv[1]=='exec':
 script=Path(sys.argv[2]).resolve();assert script.is_relative_to(OUT)
 r=subprocess.run([sys.executable,str(script)]+sys.argv[3:],env={'PATH':os.environ['PATH'],'TZ':'UTC'},cwd=ROOT)
 raise SystemExit(r.returncode)
elif sys.argv[1]=='stop':
 r=subprocess.run([str(PG/'pg_ctl'),'-D',META['work']+'/data','-m','fast','-w','stop'],env=ENV,text=True,capture_output=True,timeout=30);save('stop.json',dict(exit=r.returncode,stdout=r.stdout,stderr=r.stderr));print(r.stdout);assert r.returncode==0
