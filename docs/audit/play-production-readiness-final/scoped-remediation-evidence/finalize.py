from pathlib import Path
import json,hashlib,re,subprocess
E=Path(__file__).resolve().parent;R=E.parents[3];report=E.parent/'POST-AUDIT-SCOPED-REMEDIATION-REPORT.txt'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
baseline=json.loads((E/'baseline.json').read_text());changes=json.loads((E/'changes.json').read_text());allowed={i['path'] for i in changes['modified']}
changed={n for n,h in baseline.items() if not(R/n).is_file() or sha(R/n)!=h};assert changed==allowed,(changed,allowed)
assert all((R/n).is_file() for n in baseline)
previous=json.loads((E/'prior-audit-hashes.json').read_text());pchanged={n for n,h in previous.items() if not(R/n).is_file() or sha(R/n)!=h}
assert pchanged=={'docs/audit/play-production-readiness-final/play-remediation-manifest.json'},pchanged
candidate=json.loads((E/'candidate-source-manifest.json').read_text());assert all(sha(R/n)==h for n,h in candidate['files'].items())
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert head==candidate['head']
current=set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=R).decode().split('\0'))-{''};new=sorted(current-set(baseline));prefix=str(E.relative_to(R))+'/'
permitted=set(changes['new_tests'])|{str(report.relative_to(R))}
assert all(n in permitted or n.startswith(prefix) for n in new),new
refs=re.findall(r'((?:mobile-app|supabase|scripts)/[\w./-]+):(\d+)',report.read_text())
for n,l in refs:assert (R/n).is_file() and 1<=int(l)<=len((R/n).read_text().splitlines()),(n,l)
assert not Path(json.loads((E/'instance.json').read_text())['work']).exists()
ledgers=[]
for p in sorted(E.rglob('results.json')):
 d=json.loads(p.read_text());records=d if isinstance(d,list) else d.get('results',[d]);ledgers.append({'path':str(p.relative_to(R)),'exit_records':[{'name':i.get('name'),'command':i.get('command'),'exit':i.get('exit')} for i in records if isinstance(i,dict) and 'exit' in i]})
(E/'commands.json').write_text(json.dumps(ledgers,indent=2)+'\n')
result={'head':head,'baseline_files':len(baseline),'intentionally_modified':len(changed),'unchanged':len(baseline)-len(changed),'missing':[],'new_source_tests':changes['new_tests'],'prior_audit_directory_files':len(previous),'historical_files_unchanged':len(previous)-1,'authorized_current_review_manifest_refresh':sorted(pchanged),'unrelated_new_paths':[],'candidate_manifest_sha256':sha(E/'candidate-source-manifest.json'),'report_sha256':sha(report),'validated_source_references':len(refs),'disposable_environment_removed':True}
(E/'preservation-final.json').write_text(json.dumps(result,indent=2)+'\n')
(E/'git-after.txt').write_bytes(subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=R))
manifest={str(report.relative_to(R)):sha(report)}
for p in sorted(E.rglob('*')):
 if p.is_file() and p.name!='evidence-sha256.json':manifest[str(p.relative_to(R))]=sha(p)
(E/'evidence-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(result,indent=2));print('result ledgers',len(ledgers),'evidence hashes',len(manifest))
