from pathlib import Path
import json,subprocess,sys,os
ROOT=Path('/home/ganeshp8545/AyurPulse');OUT=Path(__file__).resolve().parent
results=[]
for config in ['test','production']:
 d=OUT/config
 for baseline in [True,False]:
  original=(d/'referral-deep-synthetic.py').read_text()
  if baseline:
   # The original 21 assertion calculations only; no repeated full audit.
   original=original[:original.index(' # Duplicate settlement plus concurrent maturity')]+original[original.index('\nfinally:'):]
   original=original.replace("ENV['PGDATABASE']='ap_ci_ref03_candidate'","ENV['PGDATABASE']='ap_ci_ref03_baseline'")
   original=original.replace("OUT/'calculation-results.json'","OUT/'baseline-calculation-results.json'").replace("OUT/'independent-sql-results.json'","OUT/'baseline-independent-sql-results.json'").replace("OUT/'independent-sql-transcript.json'","OUT/'baseline-calculation-transcript.json'")
  f=d/('baseline-financial.py' if baseline else 'candidate-financial.py');f.write_text(original)
  r=subprocess.run([sys.executable,str(f)],env={'PATH':os.environ['PATH'],'TZ':'UTC'},cwd=ROOT,capture_output=True,text=True,timeout=600)
  (d/(f.stem+'.log')).write_text(r.stdout+r.stderr)
  results.append(dict(config=config,baseline=baseline,exit=r.returncode,log=str((d/(f.stem+'.log')).relative_to(OUT))))
  (OUT/'financial-commands.json').write_text(json.dumps(results,indent=2)+'\n')
  print(config,'baseline' if baseline else 'candidate',r.returncode,flush=True)
  assert r.returncode==0,r.stderr[-1500:]
 before=json.loads((d/'baseline-calculation-results.json').read_text());after=json.loads((d/'calculation-results.json').read_text())
 assert len(before)==len(after)==21
 assert all(a['result']==b['result']=='PASS' and a['actual']==b['actual'] and a['expected']==b['expected'] for a,b in zip(before,after))
 (d/'financial-parity.json').write_text(json.dumps(dict(scenarios=21,all_pass=True,differences=0),indent=2)+'\n')
 # Refund/reversal stages are existing alternative test configurations: hold 7 or 0,
 # actual production monetary percentages retained for production variant.
 f=d/'referral-extra-synthetic.py'
 r=subprocess.run([sys.executable,str(f)],env={'PATH':os.environ['PATH'],'TZ':'UTC'},cwd=ROOT,capture_output=True,text=True,timeout=600)
 (d/'refunds.log').write_text(r.stdout+r.stderr);results.append(dict(config=config,suite='refunds',exit=r.returncode));(OUT/'financial-commands.json').write_text(json.dumps(results,indent=2)+'\n');print(config,'refunds',r.returncode,flush=True);assert r.returncode==0,r.stderr[-1500:]
 assert all(x['result']=='PASS' for x in json.loads((d/'extra-sql-results.json').read_text()))
