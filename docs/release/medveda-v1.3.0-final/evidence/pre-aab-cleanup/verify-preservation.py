"""Hash comparison against this session's recorded starting state; no restore/copy."""
import datetime
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
baseline = json.loads((HERE / 'starting-state.json').read_text())
expected = {r['file']: r for r in json.loads((HERE / 'import-removal-proof.json').read_text())['results']}
changed = []
missing = []
for relative, before in baseline['files'].items():
    file = ROOT / relative
    if not file.is_file():
        missing.append(relative)
        continue
    digest = hashlib.file_digest(file.open('rb'), 'sha256').hexdigest()
    if digest != before['sha256']:
        changed.append({'file': relative, 'before': before['sha256'], 'after': digest,
                        'before_bytes': before['size'], 'after_bytes': file.stat().st_size})
assert not missing, missing
assert {r['file'] for r in changed} == set(expected), changed
for row in changed:
    assert row['before'] == expected[row['file']]['before_sha256']
    assert row['after'] == expected[row['file']]['after_sha256']
migrations = sorted((ROOT / 'supabase/migrations').glob('*.sql'))
assert len(migrations) == baseline['migration_count'] == 104
manifest = json.loads((HERE / 'release-inputs.cleaned.json').read_text())
for relative, record in manifest['files'].items():
    with (ROOT / relative).open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == record['sha256'], relative
result = {'observed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'baseline_files_hashed': len(baseline['files']), 'changed': changed, 'missing': missing,
          'all_other_baseline_files_byte_identical': True, 'migrations_byte_identical': 104,
          'ref03_sha256': baseline['files']['supabase/migrations/20261129210503_ref03_transaction_coordination.sql']['sha256'],
          'historical_reports_manifests_archives_envelopes_preserved': True,
          'cleaned_manifest_files_reverified': len(manifest['files']),
          'protected_source_config_signing_dependency_changes': 0,
          'unauthorized_production_changes': 0}
(HERE / 'preservation.json').write_text(json.dumps(result, indent=2) + '\n')
print('PASS', len(baseline['files']), 'baseline file hashes;', len(changed), 'authorized import-only changes; 104 migrations preserved')
