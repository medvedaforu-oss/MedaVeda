import sys,os,subprocess,time,json
from pathlib import Path
E=Path(__file__).resolve().parent
label=sys.argv[1]; out=E/label;out.mkdir(exist_ok=False)
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','LANG','DENO_DIR','TMPDIR'}}
env.update(EXPO_NO_DOTENV='1',CI='1',DENO_NO_UPDATE_CHECK='1')
start=time.monotonic()
with (out/'output.log').open('w') as f:
 r=subprocess.run(sys.argv[2:],env=env,stdout=f,stderr=subprocess.STDOUT)
record={'command':sys.argv[2:],'exit':r.returncode,'seconds':round(time.monotonic()-start,2)}
(out/'result.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record));print((out/'output.log').read_text()[-4000:]);sys.exit(r.returncode)
