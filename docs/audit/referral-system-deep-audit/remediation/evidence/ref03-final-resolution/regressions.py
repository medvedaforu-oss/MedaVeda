"""Re-exercise existing financial assertions against the disposable candidate."""
import concurrent.futures as cf
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

ROOT=Path('/home/ganeshp8545/AyurPulse');OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'instance.json').read_text());env=meta['environment']
assert meta['prepared'] and meta['identity']['listen']=='' and meta['identity']['addr'] is None
assert Path(env['PGHOST']).resolve()==Path(env['PGHOST']) and env['PGHOST'].startswith('/tmp/medveda-ref03-final-')
p=['/usr/lib/postgresql/17/bin/psql','-XqAtw','-v','ON_ERROR_STOP=1']
def sql(q,db='postgres'):
 r=subprocess.run(p+['-d',db],input=q,env=env,text=True,capture_output=True,timeout=35)
 assert r.returncode==0,r.stderr
 return r.stdout

# Existing tests retain their assertions; only output/connection metadata differs.
commands=[(n,['python3',str(OUT/n)]) for n in ['referral-deep-synthetic.py','referral-extra-synthetic.py','boundary-security.py']]
suites=['phase2_referral_wallet_checks','referral_limits_checks','referral_off_wallet_checks','referral_switch_off_paths','batch3_checks','batch3b_checks','f7_checks','f8_checks','razorpay_snapshot_retry_checks','billing-settlement-recovery','p0-classified-reversal','audit-batch1-refund','play_order_lane_checks','play_test_financial_isolation_checks','play_duplicate_settlement_checks','play_entitlement_snapshot_checks','play_terminal_recovery_checks','play_payment_pg_checks']
commands += [(n,p+['-f',str(ROOT/'supabase/tests'/(n+'.sql'))]) for n in suites]
commands += [(n,['bash' if n.endswith('.sh') else 'python3',str(ROOT/'supabase/tests'/n)]) for n in ['wallet-concurrency.sh','discount-concurrency.sh','razorpay-retry-concurrency.py','payment-concurrency.sh','play-settlement-concurrency-local.py','play-worker-concurrency-local.py']]
commands += [('original-client-11',['node',str(OUT/'referral-independent-node.cjs')])]

def run(item):
 n,cmd=item;db='ap_ci_ref03_regression_'+uuid.uuid4().hex[:8]
 sql('create database '+db+' template ap_ci_ref03_candidate;')
 try:
  e=dict(env,PGDATABASE=db,TEMPLATE_DB=db)
  if cmd[0]=='node':
   e={'PATH':os.environ['PATH'],'TZ':'UTC','NODE_OPTIONS':'--require='+str(OUT.parent/'harness/referral-node-network-guard.cjs')}
  r=subprocess.run(cmd,cwd=ROOT,env=e,text=True,capture_output=True,timeout=180)
  (OUT/(n+'.log')).write_text(r.stdout+r.stderr)
  summary=re.search(r'(\d+) FAIL,\s*(\d+) PASS',r.stdout)
  ok=r.returncode==0 and not re.search(r'(?<![A-Za-z])FAIL(?![,A-Za-z])|ERROR:',r.stdout+r.stderr)
  if summary:ok=r.returncode==0 and int(summary[1])==0 and 'ERROR:' not in r.stderr
  if cmd[0]=='node':ok=r.returncode==0 and all(x['result']=='PASS' for x in json.loads((OUT/'independent-node.json').read_text()))
  return dict(scenario_id=n,result='PASS' if ok else 'FAIL',exit=r.returncode,summary=summary.group(0) if summary else None,log=n+'.log')
 finally:sql('drop database if exists '+db+' with(force);')

rows=[]
if '--retry-failed' in sys.argv:
 previous=json.loads((OUT/'regression-results.json').read_text())
 (OUT/'initial-regression-results.json').write_text(json.dumps(previous,indent=2)+'\n')
 for row in previous:
  if row['result']=='FAIL':
   path=OUT/row['log'];(OUT/('initial-'+row['log'])).write_text(path.read_text())
 rows=[r for r in previous if r['result']=='PASS']
 failed={r['scenario_id'] for r in previous if r['result']!='PASS'}
 commands=[c for c in commands if c[0] in failed]
with cf.ThreadPoolExecutor(max_workers=3) as ex:
 for row in ex.map(run,commands):
  rows.append(row);(OUT/'regression-results.json').write_text(json.dumps(rows,indent=2)+'\n')
  print(row['result'],row['scenario_id'],row['summary'] or '',flush=True)

# All public function definitions, attributes and execution ACLs, not just a selection.
query="""select coalesce(jsonb_object_agg(p.oid::regprocedure::text,jsonb_build_object('definition',pg_get_functiondef(p.oid),'acl',p.proacl::text,'owner',pg_get_userbyid(p.proowner))), '{}'::jsonb) from pg_proc p where p.pronamespace='public'::regnamespace and p.prokind='f';"""
before=json.loads(sql(query,'ap_ci_ref03_baseline'));after=json.loads(sql(query,'ap_ci_ref03_candidate'))
changed=[n for n in sorted(set(before)|set(after)) if before.get(n)!=after.get(n)]
assert changed==['apply_referral_code(text)','wallet_lock_order_parties(text)'],changed
for n in changed:
 assert before[n]['acl']==after[n]['acl'] and before[n]['owner']==after[n]['owner']
contracts=dict(functions_checked=len(before),changed=changed,acl_and_owner_unchanged=True,before={n:hashlib.sha256(v['definition'].encode()).hexdigest() for n,v in before.items()},after={n:hashlib.sha256(v['definition'].encode()).hexdigest() for n,v in after.items()})
(OUT/'function-preservation.json').write_text(json.dumps(contracts,indent=2)+'\n')
assert all(r['result']=='PASS' for r in rows), rows
print('PASS all',len(rows),'regression commands; function changes limited to proposal',flush=True)
