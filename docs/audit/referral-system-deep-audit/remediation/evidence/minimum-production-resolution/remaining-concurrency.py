from pathlib import Path
import subprocess,sys,os,json
OUT=Path(__file__).resolve().parent;rows=[]
for config,name in [('test','supplementary'),('production','probes'),('production','supplementary')]:
 f=OUT/config/(name+'.py');r=subprocess.run([sys.executable,str(f)],env={'PATH':os.environ['PATH'],'TZ':'UTC'},cwd='/home/ganeshp8545/AyurPulse',capture_output=True,text=True,timeout=1800)
 (OUT/config/(name+'.log')).write_text(r.stdout+r.stderr);rows.append(dict(config=config,suite=name,exit=r.returncode));(OUT/'remaining-concurrency-commands.json').write_text(json.dumps(rows,indent=2)+'\n');print(config,name,r.returncode,flush=True);assert r.returncode==0,r.stderr[-1500:]
