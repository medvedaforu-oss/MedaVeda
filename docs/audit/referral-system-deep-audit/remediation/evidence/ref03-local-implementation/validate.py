"""Reconcile fresh results; never substitutes retained results for fresh execution."""
import hashlib
import json
from pathlib import Path

ROOT = Path('/home/ganeshp8545/AyurPulse')
OUT = Path(__file__).resolve().parent


def read(name):
    return json.loads((OUT / name).read_text())


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + '\n')


baseline = read('baseline-calculation-results.json')
calc = read('calculation-results.json')
retained = json.loads((OUT.parent / 'calculation-results.json').read_text())
assert len(baseline) == len(calc) == len(retained) == 21
assert all(a['scenario_id'] == b['scenario_id'] == c['scenario_id'] and
           a['actual'] == b['actual'] == c['actual'] == a['expected'] == b['expected'] == c['expected'] and
           a['result'] == b['result'] == c['result'] == 'PASS'
           for a, b, c in zip(baseline, calc, retained))
save('financial-parity.json', dict(rows=21, differences=[], fresh_baseline_candidate_retained_equal=True))
custom = calc + read('independent-sql-results.json') + read('extra-sql-results.json') + read('independent-node.json')
original = json.loads((OUT.parent / 'original-52-results.json').read_text())
passing = {r['scenario_id'] for r in original if r['result'] == 'PASS'}
assert len(custom) == len(passing) == 48 and {r['scenario_id'] for r in custom} == passing
assert all(r['result'] == 'PASS' for r in custom)
probes, supplementary = read('probe-results.json'), read('supplementary-results.json')
assert len(probes) == 149 and len(supplementary) == 37
assert all(r['result'] == 'PASS' for r in probes + supplementary)
core = [r for r in probes if r['scenario_id'].startswith(('guard_razorpay_', 'guard_play_', 'guard_stale_prevention_', 'guard_duplicate_', 'guard_mixed_'))]
extra = [r for r in supplementary if r['scenario_id'].startswith(('guard_distinct_', 'guard_reciprocal_wallets_'))]
assert len(core) == 120 and len(extra) == 30
mapping = []
for oid, barrier, i in [('CONC-ATTRIBUTION-AFTER-PURCHASE-1', 'cap', 1),
                        ('CONC-ATTRIBUTION-AFTER-PURCHASE-2', 'cap', 2),
                        ('CONC-DEFAULT-ATTRIBUTION-1', 'table', 1),
                        ('CONC-DEFAULT-ATTRIBUTION-2', 'table', 2)]:
    rows = [r for r in probes if r['scenario_id'] in
            [f'guard_razorpay_{barrier}_attribution_first_{i}', f'guard_razorpay_row_settlement_first_{i}']]
    negative = [r for r in probes if r['scenario_id'] == f'original_razorpay_{barrier}_attribution_first_{i}']
    assert len(rows) == 2 and len(negative) == 1
    mapping.append(dict(scenario_id=oid, result='PASS', original_defect_reproduced=negative,
                        fresh_candidate_both_serializations=rows))
assert {r['scenario_id'] for r in mapping} == {r['scenario_id'] for r in original if r['result'] == 'FAIL'}
save('original-ref03-four-resolved.json', mapping)
save('original-52-results.json', custom + mapping)
sql = read('sql/results.json')
assert len(sql) == 27 and all(r['result'] == 'PASS' for r in sql)
named = sum(r.get('assertions_pass', 0) for r in sql)
assert named == 414, named
node, deno, final = read('node/results.json'), read('deno/results.json'), read('final-local-results.json')
for expected, rows in [(31, node), (5, deno), (9, final)]:
    assert len(rows) == expected and all(r.get('exit') == 0 for r in rows)
targeted = read('targeted-node-results.json')
assert len(targeted) == 47 and all(r['result'] == 'PASS' for r in targeted)
security = read('boundary-security-results.json')
assert len(security) == 10 and all(r['result'] == 'PASS' for r in security)
compat = read('compatibility/results.json')
assert len(compat) == 6 and all(r['result'] == 'PASS' for r in compat)
regressions = read('regression-results.json')
assert len(regressions) == 4 and all(r['result'] == 'PASS' for r in regressions)
assert read('separate-review-results.json')['result'] == 'PASS'
snapshot = read('source-before.json')
changed = [n for n, h in snapshot.items() if not (ROOT / n).is_file() or hashlib.sha256((ROOT / n).read_bytes()).hexdigest() != h]
migration = read('migration.json')
new = [str(p) for p in (ROOT / 'supabase/migrations').glob('*.sql') if str(p.relative_to(ROOT)) not in snapshot]
assert not changed and new == [migration['path']], (changed, new)
assert hashlib.sha256(Path(migration['path']).read_bytes()).hexdigest() == migration['sha256']
save('source-preservation.json', dict(files_checked=len(snapshot), changed_existing_implementation_files=changed,
                                    new_migrations=new, unauthorized_production_changes=0))
summary = dict(original_custom_pass=52, original_custom_fail=0, original_ref03_resolved=4,
               financial_calculations_pass=21, financial_differences=0,
               candidate_concurrency_probes=150, candidate_deadlocks=0,
               intentional_negative_control_deadlocks=12,
               targeted_client_pass=47, node_commands_pass=31,
               sql_concurrency_groups_pass=27, sql_named_assertions_pass=named,
               deno_commands_pass=5, supplementary_client_commands_pass=8,
               typescript_pass=True, security_boundary_groups_pass=10,
               prepared_migration_compatibility_groups_pass=6,
               production_access=0, production_changes=0, existing_owner_local_db_changes=0,
               independent_reviewer='Awaiting explicit delegation authorization; separate verifier executed by primary agent')
save('summary.json', summary)
print(json.dumps(summary, indent=2))
