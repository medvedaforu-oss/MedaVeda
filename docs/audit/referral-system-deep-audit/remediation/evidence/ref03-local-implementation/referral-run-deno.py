import os,subprocess,json,pathlib,concurrent.futures
root=pathlib.Path('/home/ganeshp8545/AyurPulse');out=root/'docs/audit/referral-system-deep-audit/remediation/evidence/ref03-local-implementation/deno';out.mkdir(exist_ok=True)
suites=['razorpay-env-selftest.ts','razorpay-refund-selftest.ts','razorpay-order-recovery-selftest.ts','payment-gate-selftest.ts','razorpay-compensation-refund-test.ts']
def run(n):
 cmd=['deno','test' if n.endswith('-test.ts') else 'run','--cached-only','--allow-env',str(root/'supabase/tests'/n)];r=subprocess.run(cmd,cwd=root,env={'PATH':os.environ['PATH'],'TZ':'UTC'},text=True,capture_output=True,timeout=150);(out/(n+'.log')).write_text(r.stdout+r.stderr);return {'command':cmd,'exit':r.returncode,'log':str((out/(n+'.log')).relative_to(root))}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:rs=list(ex.map(run,suites))
(out/'results.json').write_text(json.dumps(rs,indent=2)+'\n')
for r in rs:print('PASS' if r['exit']==0 else 'FAIL',r['command'][-1])
