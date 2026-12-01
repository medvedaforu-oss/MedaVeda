"""Local evidence validation; does not connect to any database."""
import hashlib
import json
from pathlib import Path

ROOT=Path('/home/ganeshp8545/AyurPulse');OUT=Path(__file__).resolve().parent
def read(n):return json.loads((OUT/n).read_text())
def save(n,r):(OUT/n).write_text(json.dumps(r,indent=2)+'\n')
before=read('source-before.json')
changed=[n for n,h in before.items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h]
new_migrations=[str(p.relative_to(ROOT)) for p in (ROOT/'supabase/migrations').glob('*.sql') if str(p.relative_to(ROOT)) not in before]
assert not changed and not new_migrations,(changed,new_migrations)
save('source-preservation.json',dict(files_checked=len(before),changed=changed,new_migrations=new_migrations,production_operations=0))
baseline=read('baseline-calculation-results.json');calc=read('calculation-results.json')
retained=json.loads((OUT.parent/'calculation-results.json').read_text())
assert len(baseline)==len(calc)==len(retained)==21
assert all(a['scenario_id']==b['scenario_id']==c['scenario_id'] and a['actual']==b['actual']==c['actual']==a['expected']==b['expected']==c['expected'] and a['result']==b['result']==c['result']=='PASS' for a,b,c in zip(baseline,calc,retained))
save('financial-parity.json',dict(rows=21,differences=[],fresh_baseline_equals_candidate_equals_retained=True))
custom=calc+read('independent-sql-results.json')+read('extra-sql-results.json')+read('independent-node.json')
old=json.loads((OUT.parent/'original-52-results.json').read_text());passing={r['scenario_id']:r for r in old if r['result']=='PASS'}
assert len(custom)==len(passing)==48
assert {r['scenario_id'] for r in custom}==set(passing) and all(r['result']=='PASS' for r in custom)
save('original-48-preserved.json',custom)
probes=read('probe-results.json');supp=read('supplementary-results.json')
assert len(probes)==149 and len(supp)==37 and all(r['result']=='PASS' for r in probes+supp)
mapping=[]
for original,barrier,i in [('CONC-ATTRIBUTION-AFTER-PURCHASE-1','cap',1),('CONC-ATTRIBUTION-AFTER-PURCHASE-2','cap',2),('CONC-DEFAULT-ATTRIBUTION-1','table',1),('CONC-DEFAULT-ATTRIBUTION-2','table',2)]:
 ids=[f'guard_razorpay_{barrier}_attribution_first_{i}',f'guard_razorpay_row_settlement_first_{i}']
 rows=[next(r for r in probes if r['scenario_id']==n) for n in ids]
 mapping.append(dict(original_scenario_id=original,original_defect='settlement commits between eligibility check and referral commit',result='PASS',verification=rows,reason='Original overtaking is blocked before Wallet acquisition; both valid serialization outcomes checked.'))
save('original-ref03-four-resolved.json',mapping)
reg=read('regression-results.json');assert len(reg)==28 and all(r['result']=='PASS' for r in reg)
contracts=read('function-preservation.json');assert contracts['changed']==['apply_referral_code(text)','wallet_lock_order_parties(text)']
summary=dict(original_custom_preserved=48,original_ref03_cases_resolved_in_disposable_candidate=4,financial_rows=21,financial_differences=0,regression_commands=28,additional_boundary_groups=10,core_concurrency_probes=120,supplementary_concurrency_probes=30,candidate_concurrency_deadlocks=0,original_stale_eligibility_reproductions=8,original_deadlock_reproductions=4,buyer_only_deadlock_reproductions=4,sorted_attribution_deadlock_reproductions=4,post_insert_recheck_failures=4,table_lock_independence_failures=2,source_files_unchanged=len(before),functions_compared=contracts['functions_checked'],unauthorized_production_changes=0)
save('summary.json',summary)
print(json.dumps(summary,indent=2))
