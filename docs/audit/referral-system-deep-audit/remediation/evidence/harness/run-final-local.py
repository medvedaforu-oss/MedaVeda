import pathlib,subprocess,os,json,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parents[6];OUT=pathlib.Path(__file__).resolve().parents[1];env={'PATH':os.environ['PATH'],'TZ':'UTC','NODE_OPTIONS':'--require='+str(OUT/'harness/referral-node-network-guard.cjs')}
commands=[['node','mobile-app/scripts/'+name+'.cjs'] for name in ['referral-remediation-selftest','referral-registration-lifecycle-selftest','final-registration-warning-selftest','home-context-selftest','medium-home-states-selftest','low-recommendations-selftest','remaining-audit-selftest','master-payment-disclosures-selftest']]+[['mobile-app/node_modules/.bin/tsc','--noEmit','-p','mobile-app/tsconfig.json']]
def run(cmd):
 r=subprocess.run(cmd,env=env,cwd=ROOT,capture_output=True,text=True,timeout=180);name=pathlib.Path(cmd[1] if cmd[0]=='node' else 'typecheck').name;log=OUT/(name+'.final.log');log.write_text(r.stdout+r.stderr);return dict(command=cmd,exit=r.returncode,log=str(log.relative_to(ROOT)))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 rows=list(ex.map(run,commands))
(OUT/'final-local-results.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:print('PASS' if r['exit']==0 else 'FAIL',' '.join(r['command']),flush=True)
