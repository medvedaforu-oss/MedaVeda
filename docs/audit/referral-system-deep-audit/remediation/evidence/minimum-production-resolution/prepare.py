import os,pathlib,subprocess,json,tempfile,hashlib
ROOT=pathlib.Path('/home/ganeshp8545/AyurPulse');OUT=pathlib.Path(__file__).resolve().parent
work=pathlib.Path(tempfile.mkdtemp(prefix='medveda-ref03-final-'));(work/'socket').mkdir(mode=0o700)
pg=pathlib.Path('/usr/lib/postgresql/17/bin');env={'PATH':os.environ['PATH'],'LANG':'C.UTF-8','TZ':'UTC','PGHOST':str(work/'socket'),'PGPORT':'55489','PGUSER':'postgres','PGDATABASE':'ap_ci_ref03_baseline','PGPASSFILE':'/dev/null','PGOPTIONS':'-c search_path=public,extensions -c statement_timeout=120000 -c lock_timeout=5000'}
meta=dict(work=str(work),environment=env,prepared=False,started=False,schema_origin='Retained 96-entry version/name reconstruction; duplicate atomic grant, no identity migration; exact hosted catalog reconciliation follows; no owner database reads',migrations_applied=0)
log=[]
def run(cmd,q=None):
 r=subprocess.run(list(map(str,cmd)),input=q,cwd=ROOT,env=env,text=True,capture_output=True,timeout=180);log.append(dict(command=list(map(str,cmd)),exit=r.returncode,stdout=r.stdout,stderr=r.stderr));(OUT/'prepare-disposable-transcript.json').write_text(json.dumps(log,indent=2)+'\n');assert r.returncode==0,r.stderr[-3000:];return r.stdout
try:
 run([pg/'initdb','-D',work/'data','-U','postgres','--auth-local=trust','--auth-host=reject','--no-instructions'])
 with (work/'data/postgresql.conf').open('a') as f:f.write("\nlisten_addresses=''\nunix_socket_directories='"+str(work/'socket')+"'\nunix_socket_permissions=0700\nport=55489\n")
 run([pg/'pg_ctl','-D',work/'data','-l',work/'server.log','-w','start']);meta['started']=True
 p=[pg/'psql','-XqAtw','-v','ON_ERROR_STOP=1'];run(p+['-d','postgres'],'create database '+env['PGDATABASE']+';');run(p+['-f',ROOT/'supabase/tests/support/supabase_stub.sql'])
 ledger=json.loads((ROOT/'docs/audit/medveda-master-production-release/PRODUCTION-MIGRATION-LEDGER-BASELINE.json').read_text())
 local={f.name.split('_',1)[0]:f for f in (ROOT/'supabase/migrations').glob('*.sql')}
 meta['replay_inventory']=[]
 for entry in ledger['entries']:
  version=entry['version']
  # Retained ledger says both entries contain identical atomic-grant statements.
  # Do not replay local identity migration or its profile backfill.
  migration=local['20260801150000'] if version=='20260801' else local[version]
  run(p+['-f',migration]);meta['migrations_applied']+=1
  meta['replay_inventory'].append(dict(ledger_version=version,ledger_name=entry['name'],file=str(migration.relative_to(ROOT)),sha256=hashlib.sha256(migration.read_bytes()).hexdigest()))
 run(p+['-f',ROOT/'supabase/tests/support/seed.sql'])
 meta['identity']=json.loads(run(p,"select json_build_object('database',current_database(),'data',current_setting('data_directory'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr());"));assert meta['identity']['listen']=='' and meta['identity']['addr'] is None
 meta['prepared']=True;print('PASS disposable 96-entry reconstruction; migrations replayed',meta['migrations_applied'],flush=True)
finally:(OUT/'instance.json').write_text(json.dumps(meta,indent=2)+'\n')
