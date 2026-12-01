import subprocess,os,json,concurrent.futures
from pathlib import Path
root=Path('/home/ganeshp8545/AyurPulse');out=root/'docs/audit/referral-system-deep-audit/remediation/evidence/ref03-local-implementation/node';out.mkdir(exist_ok=True)
suites=['mobile-app/scripts/'+n for n in ['final-referral-persistence-selftest.cjs','wallet-terms-selftest.cjs','wallet-expired-ui-selftest.cjs','payment-summary-selftest.cjs','checkout-security-selftest.cjs','payment-routing-selftest.cjs','payment-provider-selftest.cjs','browser-sharing-selftest.cjs']]+['admin-panel/scripts/'+n for n in ['final-referral-audit-selftest.cjs','wallet-expiry-selftest.mjs','wallet-settings-save-selftest.cjs','wallet-rejection-selftest.cjs']]+['supabase/tests/'+n+'-selftest.cjs' for n in ['razorpay-security','razorpay-routing','razorpay-compensation-worker','play-verification','play-production-creation','play-test-boundary','play-worker-boundary','play-consumption','play-consumption-guards','play-lane-fixtures','play-order','play-payment-worker','p0-reversal','p0-classified-reversal','recovery','settle-timestamp','billing-recovery-worker','compensation-worker','standalone-play-entitlement','play-release-contracts']]
suites=[p for p in suites if (root/p).exists()]
def run(p):
 env={'PATH':os.environ['PATH'],'TZ':'UTC','NODE_OPTIONS':'--require=/home/ganeshp8545/AyurPulse/docs/audit/referral-system-deep-audit/remediation/evidence/ref03-local-implementation/node-guard.cjs'}
 try:
  r=subprocess.run(['node',p],cwd=root,env=env,capture_output=True,text=True,timeout=120)
  log=out/(p.replace('/','_')+'.log');log.write_text(r.stdout+r.stderr)
  return {'command':['node',p],'exit':r.returncode,'log':str(log.relative_to(root)),'pass_lines':[l for l in r.stdout.splitlines() if 'PASS' in l]}
 except Exception as e:return {'command':['node',p],'error':type(e).__name__}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:results=list(ex.map(run,suites))
(out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
for r in results:print(('PASS' if r.get('exit')==0 else 'FAIL'),r['command'][1])
print('COMMANDS',len(results),'PASS',sum(r.get('exit')==0 for r in results),'FAIL',sum(r.get('exit')!=0 for r in results))
