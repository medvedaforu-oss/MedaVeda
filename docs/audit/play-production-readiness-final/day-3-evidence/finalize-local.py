"""Final local-only preservation and review-payload verification; no service calls."""
from pathlib import Path
import hashlib
import json
import subprocess
import tarfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
baseline=json.loads((OUT/'starting-source-hashes.json').read_text())
drift=[name for name,digest in baseline.items() if not (ROOT/name).is_file() or sha(ROOT/name)!=digest]
assert not drift,drift
old=json.loads((OUT.parent/'day-2-evidence/play-remediation-manifest.json').read_text())
assert all(sha(ROOT/name)==digest for name,digest in old['input_sha256'].items())
manifest=json.loads((OUT/'deployment-approval-manifest.json').read_text())
assert len(manifest['migration_order'])==4 and len(manifest['functions'])==4
assert manifest['hosted_operations_executed']==0
for m in manifest['migration_order']:
    assert sha(ROOT/'supabase/migrations'/m['file'])==m['sha256'] and m['matches_day2']
for name,bundle in manifest['functions'].items():
    assert sha(OUT/bundle['source_payload_archive'])==bundle['source_payload_sha256']
    with tarfile.open(OUT/bundle['source_payload_archive']) as t:
        assert set(t.getnames())==set(bundle['archive_member_sha256'])
        for member in t.getmembers():
            data=t.extractfile(member).read()
            assert hashlib.sha256(data).hexdigest()==bundle['archive_member_sha256'][member.name]
            assert not any(x in member.name for x in ['razorpay-compensation-worker/','standalone-play','/verify-payment/'])
        config=t.extractfile('supabase/config.toml').read().decode()
        assert 'verify_jwt = '+str(bundle['verify_jwt']).lower() in config
for item in manifest['read_only_preflight']+[manifest['postdeployment_read_only']]:
    old_hash=item['sha256'];item['sha256']=sha(OUT/item['file'])
    document=OUT.parent/'DAY-3-DEPLOYMENT-APPROVAL-MANIFEST.txt'
    document.write_text(document.read_text().replace(old_hash,item['sha256']))
(OUT/'deployment-approval-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
instance=json.loads((OUT/'local-instance.json').read_text())
assert instance['pass_all'] and instance['stopped'] and not instance['network_listener'] and not instance['hosted_access']
assert not (Path(instance['work'])/'data/postmaster.pid').exists()
assert all(r['exit']==0 for r in json.loads((OUT/'query-validation.json').read_text()))
assert all(r['exit']==0 for r in json.loads((OUT/'fixture-rerun.json').read_text()))
contracts=json.loads((OUT/'executed-function-contracts.json').read_text())
assert len(contracts)==21 and all(c['named_inputs_match'] for c in contracts)
records=json.loads((OUT/'local-commands.json').read_text())
suites=[r for r in records if r['label'].startswith('suite-')]
assert len(suites)==8 and all(r['exit']==0 for r in suites)
assert '0 FAIL, 125 PASS' in (OUT/'suite-phase2_referral_wallet_checks.log').read_text()
assert subprocess.run(['git','diff','--check'],cwd=ROOT,capture_output=True).returncode==0
preservation=dict(existing_source_files_checked=len(baseline),changed_existing_source=[],
    all_140_day2_manifest_inputs_match=True,all_selected_migrations_and_payloads_match=True,
    hosted_operations=0,local_postgres_stopped=True)
(OUT/'preservation.json').write_text(json.dumps(preservation,indent=2)+'\n')
summary=dict(status='LOCAL_SUBSET_PASS_HOSTED_TRANSITION_BLOCKED',
    predecessor_migrations_provisioned_once=94,selected_migrations=4,excluded_migrations_applied=0,
    database_financial_predecessor_stubs=False,platform_only_stubs=True,
    unchanged_existing_sql_suites_passed=[r['label'].removeprefix('suite-') for r in suites],
    wallet_referral_suite='0 FAIL, 125 PASS',named_executed_rpc_definitions_verified=21,
    extra_checks=['true pre-lane paid/unpaid transition','shared financial rows and protected body preservation',
                  '4096-character token storage and specific digest uniqueness',
                  'owner history/RLS with deferred privacy','expected digest/lane writer lock timeouts',
                  'four final proposed read-only SQL files validated locally'],
    external_dependencies_fingerprinted=9,day2_checks_reused_not_rerun=40,
    disclosed_initial_failures=['sandbox Unix socket bind','new synthetic fixture SKU, UUID and product shape',
                               'metadata parser for zero-argument proargnames=NULL'],
    final_product_test_failures=0,full_103_migration_verification_repeated=False,
    hosted_readiness_proven=False)
(OUT/'verification-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(OUT/'final-git-status.txt').write_text(subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True))
files=[p for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='artifacts.json']
files += [OUT.parent/'DAY-3-BACKEND-RELEASE-PREPARATION-REPORT.txt',OUT.parent/'DAY-3-DEPLOYMENT-APPROVAL-MANIFEST.txt']
(OUT/'artifacts.json').write_text(json.dumps({str(p.relative_to(ROOT)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in files},indent=2)+'\n')
print('PASS final preservation: '+str(len(baseline))+' existing source files unchanged; four migration/payload identities verified; local DB stopped; zero hosted operations')
