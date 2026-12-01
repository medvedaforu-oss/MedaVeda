#!/usr/bin/env python3
"""Task-owned Unix-socket PostgreSQL only; no inherited DB credentials or endpoints."""
import os, sys, json, subprocess, tempfile, secrets, re, hashlib, shutil, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
EVID=Path(__file__).resolve().parent
ENV={k:os.environ[k] for k in ('PATH','HOME','LANG') if k in os.environ}
ENV.update(EXPO_NO_DOTENV='1',CI='1',DENO_NO_UPDATE_CHECK='1',DENO_NO_REMOTE='1',PGPASSFILE='/dev/null',PGCONNECT_TIMEOUT='3')
PG=Path('/usr/lib/postgresql/17/bin')
mode=sys.argv[1]; label=sys.argv[2] if len(sys.argv)>2 else mode
out=EVID/label;out.mkdir(exist_ok=False)
records=[]
def run(name,cmd,sql=None,env=None,timeout=1800):
 t=time.monotonic()
 r=subprocess.run(cmd,cwd=ROOT,env=env or ENV,input=sql,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
 (out/(name+'.log')).write_text(r.stdout)
 records.append(dict(name=name,command=[str(c) for c in cmd],exit=r.returncode,seconds=round(time.monotonic()-t,2),log=name+'.log'))
 (out/'results.json').write_text(json.dumps(records,indent=2)+'\n')
 print(name,'exit',r.returncode,flush=True)
 if r.returncode: print(r.stdout[-2000:],flush=True)
 return r
pointer=EVID/'instance.json'
if mode=='init':
 assert not pointer.exists(), 'Task instance already exists; inspect before reuse'
 work=Path(tempfile.mkdtemp(prefix='medveda-phase7-'));os.chmod(work,0o700)
 (work/'socket').mkdir(mode=0o700)
 password=work/'password';password.write_text(secrets.token_urlsafe(48)+'\n');os.chmod(password,0o600)
 pointer.write_text(json.dumps({'work':str(work),'port':'55457','database':'ap_ci_phase7'})+'\n')
 assert run('initdb',[str(PG/'initdb'),'-D',str(work/'data'),'-U','postgres','--pwfile='+str(password),'--auth-local=trust','--auth-host=scram-sha-256','--no-instructions']).returncode==0
 with (work/'data/postgresql.conf').open('a') as f:
  f.write("\nlisten_addresses=''\nunix_socket_directories='"+str(work/'socket')+"'\nunix_socket_permissions=0700\nport=55457\nmax_connections=60\n")
 r=run('start',[str(PG/'pg_ctl'),'-D',str(work/'data'),'-l',str(work/'server.log'),'-w','start'])
 sys.exit(r.returncode)
info=json.loads(pointer.read_text());work=Path(info['work']);db=sys.argv[3] if len(sys.argv)>3 else info['database']
assert re.fullmatch(r'/tmp/medveda-phase7-[a-z0-9_]+',str(work)) and re.fullmatch(r'ap_ci_[a-z0-9_]+',db)
ENV.update(PGHOST=str(work/'socket'),PGPORT=info['port'],PGUSER='postgres',PGOPTIONS='-c search_path=public,extensions -c statement_timeout=60000 -c lock_timeout=5000')
P=['psql','-XqAt','-w','-v','ON_ERROR_STOP=1','-v','VERBOSITY=sqlstate','-v','SHOW_CONTEXT=never']
query="select jsonb_build_object('db',current_database(),'user',current_user,'version',current_setting('server_version'),'data_directory',current_setting('data_directory'),'socket',current_setting('unix_socket_directories'),'listen',current_setting('listen_addresses'),'port',current_setting('port'),'server_addr',inet_server_addr(),'system_identifier',(select system_identifier::text from pg_control_system()));"
r=run('identity',P+['-d','postgres','-c',query]);assert r.returncode==0
identity=json.loads(next(line for line in r.stdout.splitlines() if line.startswith('{')))
assert identity['data_directory']==str(work/'data') and identity['socket']==str(work/'socket') and identity['listen']=='' and identity['port']==info['port'] and identity['server_addr'] is None and identity['user']=='postgres'
identityfile=EVID/'identity.json'
if identityfile.exists():assert json.loads(identityfile.read_text())==identity
else:identityfile.write_text(json.dumps(identity,indent=2)+'\n')
if mode=='replay':
 assert run('create',P+['-d','postgres','-c','create database '+db]).returncode==0
 assert run('db-identity',P+['-d',db,'-c',query]).returncode==0
 assert run('stub',P+['-d',db,'-f','supabase/tests/support/supabase_stub.sql']).returncode==0
 migrations=[]
 for f in sorted((ROOT/'supabase/migrations').glob('*.sql')):
  if not re.match(r'^[0-9]{8,14}_',f.name):continue
  r=run(f.stem,P+['-d',db,'-f',str(f)])
  migrations.append({'file':str(f.relative_to(ROOT)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'exit':r.returncode})
  (out/'migrations.json').write_text(json.dumps(migrations,indent=2)+'\n')
  if r.returncode:sys.exit(r.returncode)
 assert run('seed',P+['-d',db,'-f','supabase/tests/support/seed.sql']).returncode==0
elif mode=='independent':run('independent',P+['-d',db,'-f',str(EVID/'independent-database.sql')])
elif mode=='catalog':run('catalog',P+['-d',db,'-f',str(EVID/'catalog.sql')])
elif mode=='guards':run('runner-guards',['python3','supabase/tests/play_prepared_runner_test.py'])
elif mode=='medium':
 for suite in ['private_purchase_history_checks','medium_security_privacy_checks','medium_purchase_destinations_checks','medium_financial_retention_checks','medium_admin_policy_checks']:
  run(suite,P+['-d',db,'-f','supabase/tests/'+suite+'.sql'])
elif mode=='diagnostic':
 for suite in ['medium_security_privacy_checks','medium_purchase_destinations_checks']:
  run(suite,P+['-v','VERBOSITY=terse','-d',db,'-f','supabase/tests/'+suite+'.sql'])
elif mode=='projections':
 run('current-client-projections',P+['-d',db,'-f',str(EVID/'current-client-projections.sql')])
elif mode=='counted-admin':
 for file in sorted((EVID/'counted-inputs-final').glob('*.sql')):
  run(file.stem,P+['-d',db,'-f',str(file)])
elif mode=='counted':
 for file in sorted((EVID/'counted-inputs').glob('*.sql')):
  run(file.stem,P+['-d',db,'-f',str(file)])
elif mode=='question':
 for suite in ['question_papers_checks','medium_question_paper_sessions_checks','question_papers_subject_delete_checks']:
  run(suite,P+['-v','qp_module=true','-d',db,'-f','supabase/tests/'+suite+'.sql'])
elif mode=='full':
 run('all-suites',['bash','supabase/tests/run-all.sh'],env=dict(ENV,PLAY_SQL_OUTPUT_DIR=str(out/'prepared-sql')))
elif mode=='remaining':run('remaining',['python3','supabase/tests/run-remaining-audit-local.py'])
elif mode=='prepared':run('prepared',['python3','supabase/tests/run-play-lane-checks.py','--socket-dir',ENV['PGHOST'],'--port',ENV['PGPORT'],'--database',db,'--output-dir',str(out/'sql')])
elif mode=='cleanup':
 inventory=run('database-inventory',P+['-d','postgres','-c','select datname from pg_database order by datname'])
 assert inventory.returncode==0
 names=[line for line in inventory.stdout.splitlines() if line.strip() and not line.startswith('WARNING:')]
 assert all(name in ('postgres','template0','template1','ap_wh') or name.startswith('ap_ci_') for name in names), 'Unexpected database; stop cleanup for review'
 assert run('stop',[str(PG/'pg_ctl'),'-D',str(work/'data'),'-m','fast','-w','stop']).returncode==0
 shutil.rmtree(work/'data');(work/'password').unlink();(work/'server.log').unlink(missing_ok=True)
 (out/'cleanup.json').write_text(json.dumps({'stopped':True,'data_removed':not(work/'data').exists(),'password_removed':not(work/'password').exists(),'socket_removed':not(work/'socket/.s.PGSQL.55457').exists(),'unrelated_services_modified':False},indent=2)+'\n')
else:raise ValueError('unknown mode')
sys.exit(any(r['exit'] for r in records))
