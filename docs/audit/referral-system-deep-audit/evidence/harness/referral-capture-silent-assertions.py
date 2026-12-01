from pathlib import Path
import subprocess,json,uuid,re
R=Path('/home/ganeshp8545/AyurPulse');E=R/'docs/audit/referral-system-deep-audit/evidence';p=E/'sql/instance.json';m=json.loads(p.read_text());env=m['environment'];work=Path(m['work']);assert str(work).startswith('/tmp/medveda-referral-disposable-') and work.resolve()==work
r=subprocess.run(['/usr/lib/postgresql/17/bin/pg_ctl','-D',str(work/'data'),'-l',str(work/'server.log'),'-w','start'],env=env,text=True,capture_output=True,timeout=60);assert r.returncode==0,r.stderr
try:
 for name,table in [('referral_limits_checks','rl_results'),('referral_off_wallet_checks','off_results'),('admin_mfa_checks','mfa_results')]:
  source=(R/'supabase/tests'/(name+'.sql')).read_text()
  # Discover actual temp result table, then change only the final output filter.
  table=re.search(r'create temp table (\w+)\(name text',source,re.I)[1] if re.search(r'create temp table (\w+)\(name text',source,re.I) else re.search(r'create temp table (\w+)\s*\(',source,re.I)[1]
  assert re.search(r'from '+table+r' where not ok',source)
  instrumented=re.sub(r'(from '+table+r') where not ok',r'\1',source)
  path=Path('/tmp')/('referral-visible-'+name+'.sql');path.write_text(instrumented)
  db='ap_ci_referral_visible_'+uuid.uuid4().hex[:8]
  def run(query=None,file=None,database='postgres'):
   return subprocess.run(['psql','-XqAtw','-v','ON_ERROR_STOP=1','-d',database]+(['-f',str(file)] if file else []),input=query,cwd=R,env=env,text=True,capture_output=True,timeout=120)
  q=run('create database '+db+' template '+env['PGDATABASE']+';');assert q.returncode==0,q.stderr
  try:
   q=run(file=path,database=db);log=E/'sql'/('visible-'+name+'.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and '0 FAIL,' in q.stdout and not re.search(r'ERROR:',q.stderr),q.stderr
   (E/'harness'/path.name).write_text(instrumented);print('PASS per-scenario visibility only:',name,flush=True)
  finally:
   q=run('drop database '+db+' with(force);');assert q.returncode==0,q.stderr
finally:
 q=subprocess.run(['/usr/lib/postgresql/17/bin/pg_ctl','-D',str(work/'data'),'-m','fast','-w','stop'],env=env,text=True,capture_output=True,timeout=60);assert q.returncode==0,q.stderr
 m['stopped']=True;m['visibility_capture_complete']=True;p.write_text(json.dumps(m,indent=2)+'\n')
