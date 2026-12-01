import json,os,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];out=Path(__file__).parent/'focused-post-review';out.mkdir(exist_ok=False)
env={k:os.environ[k] for k in ('PATH','HOME','LANG','DENO_DIR') if k in os.environ};env.update(CI='1',EXPO_NO_DOTENV='1')
commands=[['node','mobile-app/node_modules/typescript/bin/tsc','--noEmit','-p','mobile-app/tsconfig.json'],['node','tooling/node_modules/eslint/bin/eslint.js','mobile-app/App.tsx','mobile-app/src','admin-panel/src'],['node','mobile-app/scripts/play-billing-tests/restore-summary.cjs'],['node','mobile-app/scripts/mv012-history-selftest.cjs'],['node','mobile-app/scripts/home-context-selftest.cjs'],['python3','supabase/tests/play_prepared_runner_test.py'],['node','scripts/check-play-release-contracts.cjs'],['node','supabase/tests/play-release-contracts-selftest.cjs'],['node','supabase/tests/play-lane-fixtures-selftest.cjs'],['node','supabase/tests/medium-upload-auth-selftest.cjs'],['node','mobile-app/scripts/medium-paper-deadlines-selftest.cjs'],['node','mobile-app/scripts/medium-purchases-screen-selftest.cjs'],['node','mobile-app/scripts/medium-purchase-navigation-selftest.cjs'],['node','mobile-app/scripts/medium-profile-loading-selftest.cjs'],['node','mobile-app/scripts/medium-home-states-selftest.cjs'],['node','mobile-app/scripts/medium-layout-accessibility-selftest.cjs'],['node','mobile-app/scripts/profile-save-selftest.cjs'],['node','mobile-app/scripts/play-billing-tests/lifecycle.test.cjs'],['node','mobile-app/scripts/final-play-launch-selftest.cjs'],['bash','-n','supabase/tests/run-all.sh','supabase/tests/disposable-db-env.sh'],['git','diff','--check']]
results=[]
for i,cmd in enumerate(commands):
 t=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 log=f'{i:02d}.log';(out/log).write_text(r.stdout);results.append({'command':cmd,'exit':r.returncode,'seconds':round(time.monotonic()-t,2),'log':log});(out/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(i,r.returncode,flush=True)
 if r.returncode:print(r.stdout[-2000:],flush=True)
raise SystemExit(any(r['exit'] for r in results))
