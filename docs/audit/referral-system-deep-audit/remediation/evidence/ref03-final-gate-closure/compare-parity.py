"""Compare the one retained production response; never connects to a database."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[5]
BASE = OUT.parent / 'minimum-production-resolution'
current = json.loads((OUT / 'production-verification.json').read_text())
tables = {r['name'] for r in current['relations']}
keys = {'functions': ['signature'], 'relations': ['schema', 'name'],
        'columns': ['schema', 'relation', 'column'],
        'constraints': ['schema', 'relation', 'name'],
        'indexes': ['schema', 'relation', 'name'],
        'triggers': ['schema', 'relation', 'name'],
        'policies': ['schemaname', 'tablename', 'policyname']}

def normalized(row, category):
    row = dict(row)
    row.pop('total_bytes', None)
    if category == 'functions':
        row.pop('definition', None)  # full pg_get_functiondef SHA256 is compared
    if row.get('acl') is not None:
        row['acl'] = sorted(row['acl'].strip('{}').split(','))
    if category == 'indexes':
        row['definition'] = row['definition'].replace('extensions.digest(', 'digest(')
    return row

result = {}
for category, identity in keys.items():
    baseline = json.loads((BASE / ('baseline-' + category + '.json')).read_text())
    if category != 'functions':
        baseline = [r for r in baseline
                    if r.get('schema', r.get('schemaname')) == 'public'
                    and r.get('relation', r.get('tablename', r.get('name'))) in tables]
    a = {tuple(r[k] for k in identity): normalized(r, category) for r in baseline}
    b = {tuple(r[k] for k in identity): normalized(r, category) for r in current[category]}
    result[category] = dict(baseline=len(a), current=len(b),
        missing=sorted(a.keys() - b.keys()), extra=sorted(b.keys() - a.keys()),
        different=[dict(key=k, baseline=a[k], current=b[k])
                   for k in sorted(a.keys() & b.keys()) if a[k] != b[k]])

ledger_baseline = json.loads((ROOT / 'docs/audit/medveda-master-production-release/PRODUCTION-MIGRATION-LEDGER-BASELINE.json').read_text())['entries']
a = {r['version']: dict(name=r['name'], statement_count=r['statement_count'],
                       statements_sha256=r['ledger_statements_sha256']) for r in ledger_baseline}
b = {r['version']: {k: v for k, v in r.items() if k != 'version'} for r in current['ledger']}
result['ledger'] = dict(baseline=len(a), current=len(b), missing=sorted(a.keys() - b.keys()),
    extra=sorted(b.keys() - a.keys()),
    different=[dict(version=k, baseline=a[k], current=b[k]) for k in sorted(a.keys() & b.keys()) if a[k] != b[k]])
expected_settings = dict(enabled=True, friend_discount_percent=15, friend_discount_max=50,
    referrer_credit_amount=50, credit_hold_days=1, credit_expiry_days=30,
    wallet_max_percent=70, wallet_product_types=['notes', 'notes_bundle'],
    apply_window_days=2, require_verified_phone=False, max_referrals_per_user=5)
result['settings_match'] = current['settings'] == [expected_settings]
candidate = ROOT / 'supabase/migrations/20261129210503_ref03_transaction_coordination.sql'
result['candidate_sha256'] = hashlib.sha256(candidate.read_bytes()).hexdigest()
result['candidate_hash_match'] = result['candidate_sha256'] == '2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878'
result['normalizations'] = ['ACL array ordering only; no grant omitted',
    'Known extensions.digest index qualification under differing search paths',
    'Physical relation size excluded; definition represented by complete SHA256']
result['pass'] = all(not result[k][x] for k in [*keys, 'ledger'] for x in ['missing', 'extra', 'different']) and result['settings_match'] and result['candidate_hash_match']
(OUT / 'parity-comparison-normalized.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
assert result['pass']
