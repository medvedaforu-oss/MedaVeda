"""Credential-free Phase C SQL acceptance; explicit local /tmp socket only.
Never invokes hosted functions, provider HTTP or a scheduled worker.
"""
import os, subprocess, uuid, json, re, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
assert os.environ.get('PGHOST','').startswith('/tmp/')
assert os.environ.get('PGPORT') and os.environ.get('PGUSER')
db='mv003_'+uuid.uuid4().hex[:12]
env={k:os.environ[k] for k in ('PATH','PGHOST','PGPORT','PGUSER')}
env.update(PGDATABASE=db,PGOPTIONS='-c search_path=public,extensions')
evidence=Path('/tmp/medveda-phase-c-checks')
evidence.mkdir(parents=True, exist_ok=True)
def run(args,**kw):return subprocess.run(args,cwd=root,env=env,check=True,**kw)
def sql(*args,database=db,**kw):return run(['psql','-Xq','-v','ON_ERROR_STOP=1','-d',database,*args],**kw)
def query(q):return subprocess.check_output(['psql','-XqAt','-v','ON_ERROR_STOP=1','-c',q],cwd=root,env=env,text=True).strip()
def apply(path):
 try:sql('-f',str(path),stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 except subprocess.CalledProcessError as e:print(e.stderr.decode());raise
def fingerprint():
 tables=['orders','payments','purchases','products','wallet_ledger','referrals','payment_captures','payment_compensations','provider_events']
 return query('select jsonb_build_array('+','.join("(select md5(coalesce(string_agg((to_jsonb(t)-ARRAY['ucb_transaction_time','external_report_test_purchase','blocks_entitlement'])::text,'' order by to_jsonb(t)::text),'')) from public."+t+' t)' for t in tables)+')')
try:
 sql('-c',f'create database {db}',database='postgres')
 apply(root/'supabase/tests/support/supabase_stub.sql')
 for m in sorted((root/'supabase/migrations').glob('*.sql')):
  if m.name.split('_')[0]<='20261104110000':apply(m)
 apply(root/'supabase/tests/support/phase_b_production_normalize_phone.sql')
 apply(root/'supabase/tests/support/seed.sql')
 apply(root/'supabase/migrations/20261110100000_mv003_razorpay_entitlement_commitment.sql')
 for name in ['mv005-transitions','mv006-ownership']:
  run(['python3',f'supabase/tests/{name}-local.py','baseline'])
 before=fingerprint()
 for name in ['20261110100000_mv003_razorpay_entitlement_commitment.sql','20261110120000_mv005_razorpay_order_transitions.sql','20261110130000_mv006_purchase_ownership_guard.sql','20261108100000_notes_choice_checkout.sql','20261109100000_billing_settlement_recovery.sql']:
  apply(root/'supabase/migrations'/name)
 assert fingerprint()==before,'migration changed historical financial/catalog fields'
 weak=query("select pg_get_functiondef('public.razorpay_entitlement_committed(text,text)'::regprocedure)")
 assert 'payment_compensations' not in weak,'expected recovery overwrite not reproduced'
 final=root/'supabase/migrations/20261111100000_phase_c_final_mv003_commitment.sql'
 apply(final);apply(final)
 play_final=root/'supabase/migrations/20261111110000_phase_c_play_entitlement_snapshot.sql'
 apply(play_final);apply(play_final)
 assert fingerprint()==before,'final override changed history'
 definition=query("select pg_get_functiondef('public.razorpay_entitlement_committed(text,text)'::regprocedure)")
 assert all(x in definition for x in ['payment_compensations','payment_captures',"'parked'",'m.provider','p.razorpay_order_id'])
 print('PASS Phase A -> Notes choice -> recovery -> final override twice; weaker overwrite reproduced; history preserved',flush=True)
 # Real schema inventory, ACLs, RLS, indexes and full function definitions kept locally.
 funcs=json.loads(query("select json_agg(json_build_object('name',proname,'args',pg_get_function_identity_arguments(oid),'definition',pg_get_functiondef(oid))) from pg_proc where pronamespace='public'::regnamespace"))
 (evidence/'sql-function-inventory.json').write_text(json.dumps(funcs,indent=2)+'\n')
 relations=json.loads(query("select json_agg(json_build_object('name',c.relname,'kind',c.relkind,'rls',c.relrowsecurity,'acl',c.relacl,'view',case when c.relkind='v' then pg_get_viewdef(c.oid) else null end)) from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and c.relkind in ('r','v','m')"))
 triggers=json.loads(query("select json_agg(json_build_object('table',c.relname,'function',p.proname,'definition',pg_get_triggerdef(t.oid))) from pg_trigger t join pg_proc p on p.oid=t.tgfoid join pg_class c on c.oid=t.tgrelid where not t.tgisinternal and p.pronamespace='public'::regnamespace"))
 metadata={'relations':relations,'triggers':triggers,
 'columns':json.loads(query("select json_agg(row_to_json(c)) from (select table_name,column_name,data_type,is_nullable,column_default from information_schema.columns where table_schema='public' order by table_name,ordinal_position) c")),
 'indexes':json.loads(query("select json_agg(row_to_json(c)) from (select tablename,indexname,indexdef from pg_indexes where schemaname='public') c")),
 'policies':json.loads(query("select json_agg(row_to_json(c)) from pg_policies c where schemaname='public'")),
 'function_security':json.loads(query("select json_agg(json_build_object('name',proname,'args',pg_get_function_identity_arguments(oid),'owner',pg_get_userbyid(proowner),'definer',prosecdef,'config',proconfig,'acl',proacl)) from pg_proc where pronamespace='public'::regnamespace"))}
 (evidence/'sql-schema-inventory.json').write_text(json.dumps(metadata,indent=2)+'\n')

 for name in ['notes-choice-checkout','billing-settlement-recovery','razorpay_snapshot_retry_checks','phase-c-contracts','payment_queue_checks','play_payment_pg_checks','play_entitlement_snapshot_checks','phase-c-play-duplicates','play_catalog_queue_regression_checks','play_catalog_failure_access_checks']:
  sql('-f',f'supabase/tests/{name}.sql');print('PASS real SQL '+name,flush=True)
 for name in ['mv005-transitions','mv006-ownership']:
  run(['python3',f'supabase/tests/{name}-local.py','fixed'])
 for name in ['mv003-entitlement','mv005-history']:
  run(['node',f'supabase/tests/{name}-selftest.cjs'])
 # Retained concurrency test, redirected only to this explicit disposable socket/database.
 source=(root/'supabase/tests/notes-choice-concurrency.py').read_text()
 source=source.replace("assert os.environ.get('PGHOST') in ('/tmp','127.0.0.1','localhost')", "assert os.environ.get('PGHOST', '').startswith('/tmp/')")
 source=source.replace("db.startswith('ap_ci_')", "db.startswith('mv003_')")
 env['TEMPLATE_DB']=db
 run(['python3','-c',source])
 print('PASS complete Phase C real SQL acceptance',flush=True)
finally:
 sql('-c',f'drop database if exists {db}',database='postgres')
