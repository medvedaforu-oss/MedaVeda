from pathlib import Path
import json,hashlib,subprocess,re
E=Path(__file__).resolve().parent;R=E.parents[3];report=E.parent/'POST-REMEDIATION-FULL-PROJECT-AUDIT.txt'
base=json.loads((E/'baseline-manifest.json').read_text());changed=[];missing=[]
for n,v in base.items():
 p=R/n
 if not p.exists():missing.append(n)
 elif hashlib.sha256(p.read_bytes()).hexdigest()!=v['sha256']:changed.append(n)
assert not changed and not missing,(changed,missing)
current=set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=R).decode().split('\0'))-{''}
added=sorted(current-set(base))
allowed=[str(E.relative_to(R))+'/',str(report.relative_to(R))]
assert all(n==allowed[1] or n.startswith(allowed[0]) for n in added),[n for n in added if not(n==allowed[1] or n.startswith(allowed[0]))]
refs=[]
for p,line in re.findall(r'((?:mobile-app|supabase|admin-panel|scripts|\.github)/[\w./-]+):(\d+)',report.read_text()):
 f=R/p;assert f.is_file(),p;assert 1<=int(line)<=len(f.read_text().splitlines()),(p,line);refs.append({'path':p,'line':int(line)})
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()=='dbae295073f6e62a8e4fc3d50e3e8983d34a4bc6'
status=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=R);(E/'git-status-after.txt').write_bytes(status)
result={'baseline_files':len(base),'unchanged':len(base),'changed':changed,'missing':missing,'new_paths_only_within_authorized_report_evidence':True,'head_unchanged':True,'validated_source_references':len(refs),'report_sha256':hashlib.sha256(report.read_bytes()).hexdigest(),'disposable_environment_removed':not Path(json.loads((E/'instance.json').read_text())['work']).exists()}
(E/'preservation-final.json').write_text(json.dumps(result,indent=2)+'\n')
ledgers=[]
for p in sorted(E.rglob('results.json')):
 d=json.loads(p.read_text());records=d.get('results',[]) if isinstance(d,dict) else d
 ledgers.append({'path':str(p.relative_to(R)),'commands':len(records),'failed_child_commands':[{'name':x.get('name'),'exit':x.get('exit')} for x in records if x.get('exit')]})
(E/'commands.json').write_text(json.dumps({'root':str(R),'result_ledgers':ledgers,'start_ledger':str((E/'start-permitted.json').relative_to(R)),'exploratory_record':'Read-only exploratory tool calls remain in the task tool transcript; see report section 12.','substantive_commands_retained':True},indent=2)+'\n')
# Hash all evidence payloads and report; omit the self-referential manifest itself.
manifest={str(report.relative_to(R)):hashlib.sha256(report.read_bytes()).hexdigest()}
for p in sorted(E.rglob('*')):
 if p.is_file() and p.name!='evidence-sha256.json':manifest[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
(E/'evidence-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(result,indent=2));print('ledgers',len(ledgers),'evidence payloads',len(manifest))
