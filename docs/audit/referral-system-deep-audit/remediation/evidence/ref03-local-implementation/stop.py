"""Inspect and stop only the private cluster created by prepare.py."""
import json
from pathlib import Path
import subprocess

out=Path(__file__).resolve().parent;meta=json.loads((out/'instance.json').read_text());env=meta['environment'];work=Path(meta['work'])
assert work.resolve()==work and str(work).startswith('/tmp/medveda-ref03-final-')
assert env['PGHOST']==str(work/'socket') and env['PGDATABASE']=='ap_ci_ref03_baseline'
p=['/usr/lib/postgresql/17/bin/psql','-XqAtw','-v','ON_ERROR_STOP=1']
q="select json_build_object('data',current_setting('data_directory'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr(),'version',version(),'isolation',current_setting('transaction_isolation'),'helper_volatility',(select provolatile from pg_proc where oid='public.wallet_lock_order_parties(text)'::regprocedure));"
r=subprocess.run(p,input=q,env=env,text=True,capture_output=True,timeout=10);assert r.returncode==0,r.stderr
identity=json.loads(r.stdout);assert identity['data']==str(work/'data') and identity['listen']=='' and identity['addr'] is None and identity['isolation']=='read committed'
log=(work/'server.log').read_text();errors=[line for line in log.splitlines() if 'ERROR:  deadlock detected' in line]
(out/'runtime-verification.json').write_text(json.dumps(dict(identity=identity,server_deadlock_errors=len(errors),deadlock_error_lines=errors,expected_negative_deadlocks=12),indent=2)+'\n')
assert len(errors)==12,errors
r=subprocess.run(['/usr/lib/postgresql/17/bin/pg_ctl','-D',str(work/'data'),'-m','fast','-w','stop'],env=env,text=True,capture_output=True,timeout=30)
(out/'stop.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
meta.update(stopped=True,stop_exit=r.returncode);(out/'instance.json').write_text(json.dumps(meta,indent=2)+'\n')
print('PASS private cluster stopped; READ COMMITTED; exactly 12 intentional negative-control deadlocks')
