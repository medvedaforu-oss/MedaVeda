import pathlib,subprocess,json,time,os,hashlib
root=pathlib.Path.cwd();out=root/'docs/audit/play-production-readiness-final/final-independent-evidence';(out/'tests').mkdir(exist_ok=True)
paths=json.loads((out/'test-selection.json').read_text())
commands=[('shared-rpc-reproduction',['node',str(out/'shared-rpc-probe.cjs')])]+[(p.replace('/','-'),['node',p]) for p in paths]+[('mobile-types',['mobile-app/node_modules/.bin/tsc','--noEmit','--incremental','false','--project','mobile-app/tsconfig.json'])]
env={k:os.environ[k] for k in ['PATH','HOME','LANG','TMPDIR'] if k in os.environ};env['NODE_OPTIONS']='--require='+str(out/'no-network.cjs');env['CI']='1';records=[]
for name,cmd in commands:
 started=time.monotonic()
 try:
  p=subprocess.run(cmd,cwd=root,env=env,capture_output=True,text=True,timeout=90);code=p.returncode;raw=p.stdout+p.stderr
 except subprocess.TimeoutExpired as e:code=124;raw='AUDIT TIMEOUT\n'+str(e.stdout or '')+str(e.stderr or '')
 log=out/'tests'/(name+'.log');log.write_text(raw)
 records.append({'name':name,'command':cmd,'exit':code,'seconds':round(time.monotonic()-started,3),'log':str(log.relative_to(root)),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()})
 (out/'test-results.json').write_text(json.dumps(records,indent=2)+'\n')
 print(('PASS' if code==0 else 'FAIL')+' '+name,flush=True)
print('TOTAL',len(records),'PASS',sum(x['exit']==0 for x in records),'FAIL',sum(x['exit']!=0 for x in records),flush=True)
