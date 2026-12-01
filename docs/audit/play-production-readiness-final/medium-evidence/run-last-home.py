import pathlib,subprocess,json,os,time
ROOT=pathlib.Path(__file__).resolve().parents[4];out=pathlib.Path(__file__).parent/'home-final';out.mkdir(exist_ok=False)
env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG')};env.update(CI='1',EXPO_NO_DOTENV='1')
results=[]
for i,cmd in enumerate([['node','mobile-app/scripts/medium-home-states-selftest.cjs'],['node','mobile-app/node_modules/typescript/bin/tsc','--noEmit','-p','mobile-app/tsconfig.json'],['node','tooling/node_modules/eslint/bin/eslint.js','mobile-app/App.tsx','mobile-app/src','admin-panel/src']]):
 started=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);log=f'{i}.log';(out/log).write_text(r.stdout);results.append({'command':cmd,'exit':r.returncode,'seconds':round(time.monotonic()-started,2),'log':log});(out/'results.json').write_text(json.dumps(results,indent=2)+'\n');print(i,r.returncode,r.stdout[-1000:],flush=True)
raise SystemExit(any(r['exit'] for r in results))
