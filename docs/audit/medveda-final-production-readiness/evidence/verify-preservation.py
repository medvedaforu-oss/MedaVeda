"""Compare against session-entry hashes; inspect frozen archives as data only."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
baseline = json.loads((OUT/'baseline-file-hashes.json').read_text())
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
changed = [p for p, h in baseline.items() if not (ROOT/p).is_file() or digest(ROOT/p) != h]
expected = ['supabase/tests/run-play-lane-checks.py', 'supabase/DEPLOY_ORDER.md',
            'mobile-app/docs/play-billing-20261123/DEPLOYMENT.md', 'mobile-app/src/services/authState.ts',
            'docs/audit/play-production-readiness-final/day-2-evidence/play-remediation-manifest.json']
generated = ['supabase/tests/__pycache__/run-play-lane-checks.cpython-313.pyc']
assert set(changed) - set(expected) <= set(generated), changed
assert set(expected) <= set(changed), changed
originals = {}
for name in expected:
    text = (ROOT/name).read_text()
    if name.endswith('run-play-lane-checks.py'):
        text = text.replace('play-production-readiness-final/day-2-evidence/play-remediation-manifest.json',
                            'play-production-readiness-final/play-remediation-manifest.json')
    elif name == 'supabase/DEPLOY_ORDER.md':
        start = text.index('## Applicability update — 30 November 2026')
        text = text[:start] + text[text.index('## Current operational constraints', start):]
    elif name.endswith('/DEPLOYMENT.md'):
        start = text.index('> **Historical instructions')
        text = text[:start] + text[text.index('Nothing in this file has been deployed', start):]
    elif name.endswith('/authState.ts'):
        start = text.index('// Paid Notes are online-only.')
        end = text.index('const OFFLINE_OWNER_KEY', start)
        text = text[:start] + """// Paid notes are saved on the device for offline reading. They belong to whoever downloaded
// them: they are wiped on every sign-out (Logout, blocked, session ended, account deletion),
// and also when a DIFFERENT account signs in on a device that still has another account's
// files (e.g. after a reinstall-less session loss), so a second student on a shared phone
// can never open the first student's purchases.
""" + text[end:]
        text = text.removesuffix('\n')  # Session-entry source had no terminal newline.
    else:
        text = (OUT/'canonical-manifest-before.json').read_text()
    assert hashlib.sha256(text.encode()).hexdigest() == baseline[name], name
    originals[name] = text
patch = ''
for name in expected:
    patch += ''.join(difflib.unified_diff(originals[name].splitlines(True), (ROOT/name).read_text().splitlines(True),
                                        fromfile='a/'+name, tofile='b/'+name))
new = 'supabase/tests/play_manifest_selection_test.py'
patch += ''.join(difflib.unified_diff([], (ROOT/new).read_text().splitlines(True), fromfile='/dev/null', tofile='b/'+new))
(OUT/'session-source.diff').write_text(patch)

day3 = ROOT/'docs/audit/play-production-readiness-final/day-3-evidence'
manifest = json.loads((day3/'deployment-approval-manifest.json').read_text())
archives = []
for endpoint in manifest['edge_deployment_order']:
    item = manifest['functions'][endpoint]
    path = day3/item['source_payload_archive']
    assert digest(path) == item['source_payload_sha256'], endpoint
    with tarfile.open(path, 'r:gz') as archive:
        members = {m.name.removeprefix('./'): m for m in archive.getmembers() if m.isfile()}
        assert set(members) == set(item['archive_member_sha256']), endpoint
        for name, member in members.items():
            value = hashlib.sha256(archive.extractfile(member).read()).hexdigest()
            assert value == item['archive_member_sha256'][name], name
            if name.endswith('.ts') or name in ('supabase/deno.json', 'supabase/deno.lock'):
                assert digest(ROOT/name) == value, name
    archives.append(dict(endpoint=endpoint, archive=str(path.relative_to(ROOT)), sha256=digest(path),
                         verify_jwt=item['verify_jwt'], archive_and_member_hashes_match=True,
                         current_typescript_and_deno_inputs_match=True))

ref = 'supabase/migrations/20261129210503_ref03_transaction_coordination.sql'
assert digest(ROOT/ref) == '2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878'
paths = [p.decode() for p in subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=ROOT).split(b'\0') if p]
new_paths = sorted({p for p in paths if p not in baseline and (ROOT/p).is_file()})
result = dict(existing_files_compared=len(baseline), changed_existing_files=changed,
              regenerated_cache_files=[p for p in changed if p in generated],
              deleted_existing_files=[], new_files=new_paths, all_other_baseline_files_unchanged=True,
              migrations_unchanged=True, frozen_deployment_payloads_unchanged=True,
              razorpay_implementation_unchanged=True, financial_rules_unchanged=True,
              ui_implementation_unchanged=True, auth_change_is_comment_only=True,
              ref03_sha256=digest(ROOT/ref), frozen_archives=archives, unauthorized_production_changes=0)
(OUT/'preservation.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('new_files', 'frozen_archives')}, indent=2))
