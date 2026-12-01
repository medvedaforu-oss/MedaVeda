import os,sys,json,subprocess,time,re,hashlib
from pathlib import Path
ROOT=Path('/home/ganeshp8545/AyurPulse')
WORK=Path(__file__).parent
EVID=WORK/'evidence'
DATABASE=sys.argv[3] if len(sys.argv)>3 else 'ap_ci_phase2'
assert re.fullmatch(r'ap_ci_[a-z0-9_]+', DATABASE)
ENV={k:os.environ[k] for k in ('PATH','HOME','LANG') if k in os.environ}
ENV.update(PGHOST=str(WORK/'socket'),PGPORT='55439',PGUSER='postgres',PGDATABASE=DATABASE,PGPASSFILE='/dev/null',PGCONNECT_TIMEOUT='2',PGOPTIONS='-c search_path=public,extensions -c statement_timeout=30000 -c lock_timeout=5000',EXPO_NO_DOTENV='1',CI='1',DENO_NO_UPDATE_CHECK='1')
P=['psql','-XqAt','-w','-v','ON_ERROR_STOP=1','-v','VERBOSITY=sqlstate','-v','SHOW_CONTEXT=never']
records=[]
runid=sys.argv[2] if len(sys.argv)>2 else str(time.time_ns())
out=EVID/runid;out.mkdir(exist_ok=False)
def run(label,args,sql=None,env=ENV,timeout=180):
 t=time.monotonic();r=subprocess.run(args,input=sql,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=ROOT,env=env,timeout=timeout)
 (out/(label+'.log')).write_text(r.stdout)
 records.append(dict(label=label,command=args,exit=r.returncode,seconds=round(time.monotonic()-t,3),log=label+'.log'))
 (out/'results.json').write_text(json.dumps(records,indent=2)+'\n')
 print(label,'exit',r.returncode,flush=True)
 if r.returncode:print(r.stdout[-3000:],flush=True)
 return r
identity="select jsonb_build_object('db',current_database(),'user',current_user,'version',current_setting('server_version'),'data_directory',current_setting('data_directory'),'socket',current_setting('unix_socket_directories'),'listen',current_setting('listen_addresses'),'port',current_setting('port'),'server_addr',inet_server_addr(),'system_identifier',(select system_identifier::text from pg_control_system()));"
r=run('identity',P+['-d','postgres','-c',identity]);assert r.returncode==0
info=json.loads(next(line for line in r.stdout.splitlines() if line.startswith('{')));assert info['data_directory']==str(WORK/'data') and info['socket']==str(WORK/'socket') and info['listen']=='' and info['port']=='55439' and info['server_addr'] is None and info['user']=='postgres' and info['db']=='postgres'
identity_file=EVID/'identity.json'
if identity_file.exists():assert json.loads(identity_file.read_text())==info
else:identity_file.write_text(json.dumps(info,indent=2))
mode=sys.argv[1]
if mode=='replay':
 assert run('create',P+['-d','postgres','-c','create database ' + DATABASE]).returncode==0
 assert run('db-identity',P+['-d',DATABASE,'-c',identity]).returncode==0
 assert run('stub',P+['-d',DATABASE,'-f','supabase/tests/support/supabase_stub.sql']).returncode==0
 migration_results=[]
 for f in sorted((ROOT/'supabase/migrations').glob('*.sql')):
  if not re.match(r'^[0-9]{8,14}_',f.name):continue
  r=run(f.stem,P+['-d',DATABASE,'-f',str(f)])
  migration_results.append(dict(file=str(f.relative_to(ROOT)),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),exit=r.returncode))
  (out/'migrations.json').write_text(json.dumps(migration_results,indent=2))
  if r.returncode:sys.exit(2)
 assert run('seed',P+['-d',DATABASE,'-f','supabase/tests/support/seed.sql']).returncode==0
elif mode=='prepared':
 r=run('prepared', ['python3','supabase/tests/run-play-lane-checks.py','--socket-dir',ENV['PGHOST'],'--port',ENV['PGPORT'],'--database',DATABASE,'--output-dir',str(out/'sql')],timeout=240)
 sys.exit(r.returncode)
elif mode=='race':
 env=dict(ENV,TEMPLATE_DB=DATABASE)
 r=run('race',['python3','supabase/tests/play-settlement-concurrency-local.py'],env=env);sys.exit(r.returncode)
elif mode=='full':
 env=dict(ENV,PLAY_SQL_OUTPUT_DIR=str(out/'prepared-sql'))
 r=run('full',['bash','supabase/tests/run-all.sh'],env=env,timeout=1800);sys.exit(r.returncode)
elif mode=='worker-race':
 r=run('worker-race',['python3','supabase/tests/play-worker-concurrency-local.py'],env=dict(ENV,TEMPLATE_DB=DATABASE));sys.exit(r.returncode)
elif mode=='status':
 run('activity',P+['-d','postgres','-c',"select datname,state,wait_event_type,wait_event,now()-query_start from pg_stat_activity where backend_type='client backend'"]);
 run('processes',['ps','-eo','pid,ppid,etime,comm'])
elif mode=='reruns':
 for label,cmd in [('closed',['node','mobile-app/scripts/closed-testing-selftest.cjs']),('build-inputs',['node','mobile-app/scripts/play-billing-tests/build-inputs.cjs']),('guards',['python3','supabase/tests/play_prepared_runner_test.py'])]:
  run(label,cmd)
 sys.exit(any(r['exit'] for r in records))
elif mode=='counted':
 for file in sorted((EVID/'counted-inputs').glob('*.sql')):
  run(file.stem,P+['-d',DATABASE,'-f',str(file)])
 sys.exit(any(r['exit'] for r in records))
elif mode=='contracts':
 manifest=json.loads((ROOT/'docs/audit/play-production-readiness-final/play-remediation-manifest.json').read_text())
 definitions={d['signature']:d for d in manifest['database_contracts']}
 for f in manifest['functions'].values():
  for call in f['rpc_calls']: definitions[call['definition']['signature']]=call['definition']
 for client in manifest['clients']:
  for call in client['rpc_calls']: definitions[call['definition']['signature']]=call['definition']
 for signature,d in sorted(definitions.items()):
  query="select jsonb_build_object('hash',encode(sha256(convert_to(p.prosrc,'UTF8')),'hex'),'args',coalesce(p.proargnames[1:p.pronargs],array[]::text[]),'definer',p.prosecdef,'owner',pg_get_userbyid(p.proowner),'service',has_function_privilege('service_role',p.oid,'execute'),'authenticated',has_function_privilege('authenticated',p.oid,'execute'),'anon',has_function_privilege('anon',p.oid,'execute'),'config',p.proconfig) from pg_proc p where p.oid=to_regprocedure('public."+signature+"');"
  r=run(d['name']+'-'+str(len(records)),P+['-d',DATABASE,'-c',query]);assert r.returncode==0
  actual=json.loads(next(line for line in r.stdout.splitlines() if line.startswith('{')))
  assert actual['hash']==d['body_sha256'] and actual['args']==[p['name'] for p in d['parameters']] and actual['definer']==d['security_definer'] and actual['owner']=='postgres',signature
 run('schema-inventory',P+['-d',DATABASE,'-c',"select extname,extversion from pg_extension order by extname; select tablename,rowsecurity from pg_tables where schemaname='public' order by tablename; select tablename,count(*) from pg_policies where schemaname='public' group by tablename order by tablename; select indexname,indexdef from pg_indexes where schemaname='public' and (indexdef like '%digest%' or indexdef like '%sha256%');"])
 print('PASS actual database contracts',len(definitions),flush=True)
elif mode=='sql-all':
 groups=re.findall(r'for s in (.*?); do',(ROOT/'supabase/tests/run-all.sh').read_text(),re.S)
 suites=[]
 for group in groups:
  suites.extend(group.replace('\\','').split())
 assert len(suites)==len(set(suites))
 for suite in suites:
  run(suite,P+['-d',DATABASE,'-f','supabase/tests/'+suite+'.sql'])
 sys.exit(any(r['exit'] for r in records))
elif mode=='counted-final':
 for file in sorted((EVID/'counted-inputs-final').glob('*.sql')):
  run(file.stem,P+['-d',DATABASE,'-f',str(file)])
 sys.exit(any(r['exit'] for r in records))
elif mode=='focused':
 commands=[['node','scripts/check-play-release-contracts.cjs'],['node','supabase/tests/play-release-contracts-selftest.cjs'],['node','supabase/tests/play-lane-fixtures-selftest.cjs'],['node','mobile-app/node_modules/typescript/bin/tsc','--noEmit','-p','mobile-app/tsconfig.json'],['node','supabase/tests/play-worker-boundary-selftest.cjs'],['node','supabase/tests/play-payment-worker-selftest.cjs'],['node','supabase/tests/play-catalog-worker-selftest.cjs'],['node','supabase/tests/play-catalog-creation-selftest.cjs'],['node','supabase/tests/razorpay-compensation-worker-selftest.cjs'],['node','mobile-app/scripts/play-billing-tests/lifecycle.test.cjs'],['node','mobile-app/scripts/final-play-launch-selftest.cjs'],['bash','-n','supabase/tests/run-all.sh','supabase/tests/disposable-db-env.sh','supabase/tests/payment-concurrency.sh'],['git','diff','--check']]
 for i,cmd in enumerate(commands):run('check-'+str(i),cmd)
 sys.exit(any(r['exit'] for r in records))
elif mode=='repeat-new':
 tables=['orders','payments','purchases','wallet_ledger','first_purchase_identities','referrals','play_price_sync','payment_compensations']
 query="select jsonb_build_array("+','.join("(select md5(coalesce(string_agg(to_jsonb(t)::text,'' order by to_jsonb(t)::text),'')) from public."+t+" t)" for t in tables)+")"
 before=run('rows-before',P+['-d',DATABASE,'-c',query]).stdout
 for i in range(2):
  for f in ['20261127120000_worker_crash_retry_fences.sql','20261127121000_explicit_test_analytics_isolation.sql']:
   assert run(str(i)+'-'+f,P+['-d',DATABASE,'-f','supabase/migrations/'+f]).returncode==0
 after=run('rows-after',P+['-d',DATABASE,'-c',query]).stdout
 assert before==after,'repeat migration changed financial/catalog facts'
 print('PASS both new migrations repeat without financial/catalog row changes',flush=True)
elif mode=='cleanup':
 r=run('database-inventory',P+['-d','postgres','-c',"select datname from pg_database order by datname"]);assert r.returncode==0
 names=[line for line in r.stdout.splitlines() if not line.startswith('WARNING:') and line.strip()]
 assert all(name in ('postgres','template0','template1','ap_wh') or name.startswith('ap_ci_') for name in names)
 assert run('stop',['/usr/lib/postgresql/17/bin/pg_ctl','-D',str(WORK/'data'),'-m','fast','-w','stop']).returncode==0
 import shutil
 shutil.rmtree(WORK/'data')
 (WORK/'password').unlink()
 (WORK/'server.log').unlink()
 (out/'cleanup.json').write_text(json.dumps({'stopped':True,'data_directory_removed':not (WORK/'data').exists(),'credential_file_removed':not (WORK/'password').exists(),'socket_removed':not (WORK/'socket/.s.PGSQL.55439').exists(),'unrelated_services_modified':False},indent=2))
 print('PASS stopped private instance; removed only its data and local-only credential file',flush=True)
elif mode=='guards':
 r=run('guards',['python3','supabase/tests/play_prepared_runner_test.py']);sys.exit(r.returncode)
elif mode=='remaining':
 r=run('remaining',['python3','supabase/tests/run-remaining-audit-local.py'],timeout=400);sys.exit(r.returncode)
