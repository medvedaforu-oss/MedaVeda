import ast,concurrent.futures,hashlib,json,os,pathlib,subprocess,time
root=pathlib.Path('/home/ganeshp8545/AyurPulse')
out=pathlib.Path('/tmp/medveda-high-v2/final-checks');out.mkdir(exist_ok=True)
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','DENO_DIR','LANG','TMPDIR'}}
env.update(CI='1',EXPO_NO_DOTENV='1')
commands=[
 ('mobile-types',['node','mobile-app/node_modules/typescript/bin/tsc','--noEmit','-p','mobile-app/tsconfig.json']),
 ('mobile-lint',['node','tooling/node_modules/eslint/bin/eslint.js','mobile-app/src/services/playBillingCore.ts','mobile-app/src/screens/payment/PlayOrderSummaryScreen.tsx','mobile-app/src/screens/purchases/MyPurchasesScreen.tsx']),
 ('manifest',['node','scripts/check-play-release-contracts.cjs']),
 ('manifest-mutations',['node','supabase/tests/play-release-contracts-selftest.cjs']),
 ('sql-fixture-contracts',['node','supabase/tests/play-lane-fixtures-selftest.cjs']),
 ('h03-final-launch',['node','mobile-app/scripts/final-play-launch-selftest.cjs']),
 ('shell-syntax',['bash','-n','supabase/tests/run-all.sh','supabase/tests/payment-concurrency.sh','supabase/tests/disposable-db-env.sh']),
 ('python-syntax',['python3','-c',"import ast,pathlib; [ast.parse(pathlib.Path(f).read_text()) for f in ['supabase/tests/run-play-lane-checks.py','supabase/tests/play_prepared_runner_test.py','supabase/tests/play-settlement-concurrency-local.py']]; print('PASS Python syntax; SQL not executed')"]),
 ('diff-whitespace',['git','diff','--check'])]
def run(item):
 name,cmd=item;t=time.monotonic();r=subprocess.run(cmd,cwd=root,env=env,capture_output=True,text=True,timeout=90)
 log=out/(name+'.log');log.write_text(r.stdout+r.stderr)
 return dict(name=name,command=cmd,cwd=str(root),exit_code=r.returncode,seconds=round(time.monotonic()-t,2),log=log.name,sha256=hashlib.sha256(log.read_bytes()).hexdigest())
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex: rows=list(ex.map(run,commands))
(out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows: print(r['name'],r['exit_code'])
raise SystemExit(int(any(r['exit_code'] for r in rows)))
