import hashlib,json,os,pathlib,subprocess,time
root=pathlib.Path('/home/ganeshp8545/AyurPulse');out=pathlib.Path('/tmp/medveda-high-v2/environment-reruns');out.mkdir(exist_ok=True)
env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','DENO_DIR','LANG','TMPDIR'}}
env.update(CI='1',EXPO_NO_DOTENV='1');rows=[]
for name,cmd in [
 ('closed-testing',['node','mobile-app/scripts/closed-testing-selftest.cjs']),
 ('native-inputs',['node','mobile-app/scripts/play-billing-tests/build-inputs.cjs']),
 ('runner-guards',['python3','supabase/tests/play_prepared_runner_test.py'])]:
 t=time.monotonic();r=subprocess.run(cmd,cwd=root,env=env,capture_output=True,text=True,timeout=90)
 log=out/(name+'.log');log.write_text(r.stdout+r.stderr)
 rows.append(dict(name=name,command=cmd,cwd=str(root),exit_code=r.returncode,seconds=round(time.monotonic()-t,2),log=log.name,sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
 (out/'results.json').write_text(json.dumps(rows,indent=2)+'\n');print(name,r.returncode,flush=True)
raise SystemExit(int(any(r['exit_code'] for r in rows)))
