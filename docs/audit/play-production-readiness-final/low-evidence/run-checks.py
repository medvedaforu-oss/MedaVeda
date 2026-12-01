"""Safe offline command ledger. Does not load application/PG credentials."""
import json,os,pathlib,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[4]
out=pathlib.Path(__file__).resolve().parent/sys.argv[1]
out.mkdir(exist_ok=False)
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','DENO_DIR','LANG','TMPDIR'}}
env.update(EXPO_NO_DOTENV='1',CI='1')
commands=json.loads(sys.argv[2]);results=[]
for i,command in enumerate(commands):
 start=time.monotonic()
 with (out/f'{i:02}.log').open('w') as log:r=subprocess.run(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=False)
 row={'command':command,'exit':r.returncode,'seconds':round(time.monotonic()-start,2),'log':f'{i:02}.log'};results.append(row)
 print(json.dumps(row),flush=True)
 if r.returncode:print((out/f'{i:02}.log').read_text()[-4000:],flush=True)
(out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
sys.exit(any(r['exit'] for r in results))
