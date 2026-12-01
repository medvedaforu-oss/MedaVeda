from pathlib import Path
import os,sys,json,subprocess,time
E=Path(__file__).resolve().parent;R=E.parents[3];label=sys.argv[1];out=E/label;out.mkdir(exist_ok=False)
env={k:os.environ[k] for k in ('PATH','HOME','LANG','DENO_DIR') if k in os.environ};env.update(EXPO_NO_DOTENV='1',CI='1',DENO_NO_UPDATE_CHECK='1')
cmd=sys.argv[2:];t=time.monotonic()
with (out/'output.log').open('w') as f:r=subprocess.run(cmd,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
(out/'results.json').write_text(json.dumps({'command':cmd,'exit':r.returncode,'seconds':round(time.monotonic()-t,2)},indent=2)+'\n')
print(label,r.returncode);print((out/'output.log').read_text()[-2400:]);sys.exit(r.returncode)
