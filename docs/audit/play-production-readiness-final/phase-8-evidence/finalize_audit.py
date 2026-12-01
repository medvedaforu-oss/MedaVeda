"""Read-only preservation, report consistency and credential-pattern checks."""
from pathlib import Path
import hashlib,json,datetime,subprocess,re,os,collections

ROOT=Path.cwd();OUT=ROOT/'docs/audit/play-production-readiness-final/phase-8-evidence'
BASE=OUT.parent;REPORT=BASE/'PHASE-8-HOSTED-READ-ONLY-PARITY-AUDIT.txt'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def load(name):return json.loads((OUT/name).read_text())
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def write(name,data):
 p=OUT/name
 if p.exists():p=OUT/(p.stem+'-rechecked'+p.suffix)
 if p.exists():raise RuntimeError('Refusing evidence overwrite')
 p.write_text(json.dumps(data,indent=2)+'\n')

started=utc();baseline=load('baseline.json');changes=[];missing=[]
for p,v in baseline['files'].items():
 path=ROOT/p
 if not path.is_file():missing.append(p)
 elif sha(path)!=v['sha256']:changes.append(p)
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
head=subprocess.check_output(['git','rev-parse','HEAD'],env=env,text=True).strip()
status=subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],env=env,text=True)
(OUT/'git-after.txt').write_text(status)
before=set((OUT/'git-before.txt').read_text().splitlines());after=set(status.splitlines())
added=sorted(after-before);lost=sorted(before-after)
allowed=['docs/audit/play-production-readiness-final/phase-8-evidence/',
         'docs/audit/play-production-readiness-final/PHASE-8-HOSTED-READ-ONLY-PARITY-AUDIT.txt']
unexpected=[s for s in added if not any(s[3:].startswith(a) for a in allowed)]
preservation={'started_at_utc':started,'finished_at_utc':utc(),'baseline_files':len(baseline['files']),
 'unchanged':len(baseline['files'])-len(changes)-len(missing),'changed':changes,'missing':missing,
 'head_before':baseline['head'],'head_after':head,'head_unchanged':head==baseline['head'],
 'lost_original_git_status_entries':lost,'added_git_status_entries':added,'unexpected_additions':unexpected}
write('preservation-final.json',preservation)

requests=[]
for p in sorted(OUT.glob('*-request.json')):
 item=json.loads(p.read_text());requests.append({'evidence':p.name,**item})
write('api-request-ledger.json',{'requests':requests,'counts':dict(collections.Counter(str(x.get('http_status',x.get('result'))) for x in requests))})
commands=[
 {'command':'rg --files ... (initial local discovery)','exit_code':127,'timestamp':'Not separately recorded; tool transcript retained'},
 {'command':'hosted_readonly.py identity','exit_code':2,'note':'Initial restricted network transport error'},
 {'command':'hosted_readonly.py identity-permitted','exit_code':0},
 {'command':'hosted_readonly.py sql-preflight','exit_code':0},
 *[{'command':n,'exit_code':0,'note':'Per-request nested HTTP/parse outcomes are separately retained; process success alone is not complete evidence.'} for n in ['capture_metadata.py','capture_operations.py','source_probe.py','capture_edge_sources.py (initial and corrected captures)','capture_secret_presence.py','capture_delivery_details.py','capture_job_references.py','capture_flag_agreement.py','capture_postflight.py']],
 {'command':"pkill -INT -f '^python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_edge_sources.py$'",'exit_code':1,'note':'No matching audit-owned process; no unrelated process targeted'},
 {'command':'node scripts/check-play-release-contracts.cjs','exit_code':0,'evidence':'local-contract-check.json'},
 *[{'command':n,'exit_code':0} for n in ['compare_local_hosted.py','normalize_metadata_comparison.py','compare_edge_contracts.py','write_gates.py','write_report.py']],
]
write('command-ledger.json',{'recorded_at_utc':utc(),'script_directory':str(OUT.relative_to(ROOT)),
 'commands':commands,'api_evidence':'api-request-ledger.json','initial_exact_shell_timestamps':'Not all initially recorded; no fabricated timestamps',
 'collection_versions':'Collectors were corrected during audit; earlier raw request/capture/unnormalized artifacts are preserved and limitations described in report.'})

scan=[]
patterns={'PAT':r'\bsbp_[A-Za-z0-9]{30,}',
          'JWT':r'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}',
          'private_key_material':r'-----BEGIN (?:RSA |EC )?PRIVATE KEY-----\s+[A-Za-z0-9+/=]{40,}',
          'postgres_uri_with_credentials':r'postgres(?:ql)?://[^\s"\']+:[^\s"\']+@'}
for p in [REPORT,*OUT.rglob('*')]:
 if not p.is_file() or p.suffix=='.pyc':continue
 text=p.read_text(errors='replace')
 for kind,pattern in patterns.items():
  if re.search(pattern,text):scan.append({'file':str(p.relative_to(ROOT)),'pattern':kind})
write('credential-pattern-review.json',{'at_utc':utc(),'matches':scan,'scope':'New text report/evidence only; no secret values returned. Heuristic, not a general credential-free guarantee. Bytecode derives only from retained collector source, not runtime credentials.'})

text=REPORT.read_text();gates=load('release-gates-g01-g24.json')['gates']
matrix=load('schema-rpc-parity-matrix-normalized.json');migration=load('migration-parity-matrix.json');edge=load('edge-function-parity-matrix.json')
checks={
 'baseline_preserved':not changes and not missing,
 'head_preserved':head==baseline['head'],
 'all_original_worktree_entries_preserved':not lost,
 'only_authorized_audit_additions':not unexpected,
 'candidate_1939_match':load('candidate-comparison.json')['counts']=={'MATCH':1939,'DRIFT':0,'MISSING':0},
 'all_103_migration_hashes_match':len(migration['rows'])==103 and all(x['phase7_source_matches'] and x['phase7_replay_matches'] and x['release_contract_matches'] for x in migration['rows']),
 'nine_missing_no_hosted_only':sum(x['classification']=='Missing' for x in migration['rows'])==9 and not migration['hosted_only'],
 'eight_actual_edge_bundle_drifts':len(edge['functions'])==8 and all(x['status']=='DRIFT' and x['complete_parsed_archive'] for x in edge['functions']),
 'gates_G01_G24_unique':sorted(x['gate'] for x in gates)==[f'G{i:02d}' for i in range(1,25)],
 'gates_all_required_fields':all(all(x.get(k) for k in ['previous_status','current_observed_evidence','updated_status','remaining_blocker','responsible_owner','required_authorization','next_action','dependencies','acceptance_boundary']) for x in gates),
 'twenty_report_sections':[int(x) for x in re.findall(r'^(\d+)\. [A-Z][A-Z0-9 /,()—–-]+$',text,re.M)]==list(range(1,21)),
 'three_verdicts_present':all(x in text for x in ['HOSTED PARITY: DRIFT','CONTROLLED DEPLOYMENT READINESS: BLOCKED','PRODUCTION RELEASE: NO-GO']),
 'normalized_policy_match_67':matrix['counts']['policies']=={'MATCH':67},
 'retained_artifact_matches':load('retained-artifact-identity.json').get('matches_phase7') is True,
 'no_credential_pattern_matches':not scan,
 'postflight_readonly':load('hosted-postflight.json')[0]['transaction_read_only']=='on',
 'edge_revision_metadata_stable':load('edge-inventory-observation-consistency.json')['metadata_unchanged'] is True,
 'postgrest_exclusion_explicit':'explicitly NOT AUTHORIZED' in text,
}
write('report-validation.json',{'started_at_utc':started,'finished_at_utc':utc(),'command':'PYTHONDONTWRITEBYTECODE=1 python3 docs/audit/play-production-readiness-final/phase-8-evidence/finalize_audit.py','checks':checks,'exit_code':0 if all(checks.values()) else 1})
if not all(checks.values()):
 print(json.dumps({'failed_checks':[k for k,v in checks.items() if not v]}));raise SystemExit(1)
files={str(p.relative_to(ROOT)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.rglob('*')) if p.is_file() and p.name not in ['evidence-sha256.json','completion.json']}
write('evidence-sha256.json',{'generated_at_utc':utc(),'files':files})
write('completion.json',{'completed_at_utc':utc(),'report':str(REPORT.relative_to(ROOT)),'report_sha256':sha(REPORT),
 'evidence_inventory_sha256':sha(OUT/'evidence-sha256.json'),'baseline_unchanged':preservation['unchanged'],
 'baseline_changed':len(changes),'baseline_missing':len(missing),'validation_exit_code':0,
 'HOSTED PARITY':'DRIFT','CONTROLLED DEPLOYMENT READINESS':'BLOCKED','PRODUCTION RELEASE':'NO-GO'})
print(json.dumps({'validation_checks':len(checks),'all_pass':True,'baseline_unchanged':preservation['unchanged'],'baseline_changed':len(changes),'baseline_missing':len(missing),'api_request_count':len(requests),'api_results':dict(collections.Counter(str(x.get('http_status',x.get('result'))) for x in requests)),'report_sha256':sha(REPORT)},indent=2))
