from pathlib import Path
import datetime,hashlib,json,subprocess,re
E=Path(__file__).resolve().parent
R=E.parents[3]
REPORT=E.parent/'PHASE-7-INDEPENDENT-TARGETED-VERIFICATION.txt'
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def write(name,value):
 p=E/name
 assert not p.exists(), f'Never overwrite final evidence: {p}'
 p.write_text(json.dumps(value,indent=2)+'\n')
b=json.loads((E/'baseline.json').read_text())
changes=[]
for f in b['files']:
 p=R/f['path'];h=digest(p) if p.is_file() else None
 if h!=f['sha256']:changes.append({'path':f['path'],'before':f['sha256'],'after':h})
assert not changes,changes
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
assert head==b['head']
before=set((E/'git-before.txt').read_text().splitlines())
after=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=R).decode()
assert not (before-set(after.splitlines()))
added=sorted(set(after.splitlines())-before)
assert all('/phase-7-evidence/' in s or s.endswith('/PHASE-7-INDEPENDENT-TARGETED-VERIFICATION.txt') for s in added)
assert not (E/'git-after.txt').exists()
(E/'git-after.txt').write_text(after)
c=json.loads((E/'candidate-source-manifest.json').read_text())
assert all((R/s).is_file() and digest(R/s)==h for s,h in c['files'].items())
text=REPORT.read_text()
assert re.findall(r'^(\d+)\. [A-Z]',text,re.M)==list(map(str,range(1,19)))
gates=text[text.index('13. UPDATED RELEASE GATES'):text.index('14. HOSTED VERIFICATION')]
assert re.findall(r'^G(\d{2}) ',gates,re.M)==[f'{i:02}' for i in range(1,25)]
assert 'LOCAL ENGINEERING VERIFICATION: CONDITIONAL' in text
assert 'PRODUCTION RELEASE: NO-GO' in text
assert json.loads((E/'regression-summary.json').read_text())['all_commands_pass_across_runs']
assert len(json.loads((E/'browser-final-details/results.json').read_text())['tests'])==10
assert not Path(json.loads((E/'instance.json').read_text())['work']).exists()
for f in E.glob('browser-*-details/cleanup.json'):
 cleanup=json.loads(f.read_text());assert cleanup['serverStopped'] and cleanup['temporaryTLSCredentialsRemoved']
write('preservation-completion.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':head,'baseline_files_compared':len(b['files']),'unchanged':len(b['files']),'changes':changes,'candidate_files_compared':len(c['files']),'candidate_drift':False,'old_status_entries_removed':[],'audit_only_additions':added})
inventory={str(p.relative_to(E)):digest(p) for p in sorted(E.rglob('*')) if p.is_file() and p.name not in {'evidence-sha256.json','completion.json'}}
write('evidence-sha256.json',inventory)
write('completion.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'report':str(REPORT.relative_to(R)),'report_sha256':digest(REPORT),'baseline_sha256':digest(E/'baseline.json'),'candidate_manifest_sha256':digest(E/'candidate-source-manifest.json'),'evidence_inventory_sha256':digest(E/'evidence-sha256.json'),'evidence_files_indexed':len(inventory),'local_engineering_verification':'CONDITIONAL','production_release':'NO-GO','source_preserved':True,'audit_disposable_infrastructure_removed':True})
print(json.dumps(json.loads((E/'completion.json').read_text()),indent=2))
