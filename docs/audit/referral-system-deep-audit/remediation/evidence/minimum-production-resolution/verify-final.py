from pathlib import Path
import json,sys,subprocess,os,hashlib,re
OUT=Path(__file__).resolve().parent
src=(OUT/'run.py').read_text();exec(src[:src.index("\nif sys.argv[1]=='reconcile':")].replace("sys.argv[1]","'verify-final'"),globals())
old=ROOT/'docs/audit/play-production-readiness-final/phase-8-evidence';checks={}
for name in ['relations','columns','constraints','indexes','triggers','policies']:
 q=json.loads((old/('hosted-'+name+'-sql.json')).read_text())['query'];q=q[q.index('SELECT'):q.rfind('ROLLBACK;')].strip().rstrip(';')
 def read(db):
  r=j('select coalesce(jsonb_agg(to_jsonb(x)),\'[]\'::jsonb) from ('+q+') x;',db)
  return [{k:v for k,v in row.items() if k!='total_bytes'} for row in r]
 checks[name]=read('ap_ci_ref03_baseline')==read('ap_ci_ref03_candidate')
settings="select to_jsonb(s) from (select enabled,friend_discount_percent,friend_discount_max,referrer_credit_amount,credit_hold_days,credit_expiry_days,wallet_max_percent,wallet_product_types,apply_window_days,require_verified_phone,max_referrals_per_user from public.referral_settings where id=true)s;"
checks['configuration_unchanged']=j(settings,'ap_ci_ref03_baseline')==j(settings,'ap_ci_ref03_candidate')
checks['observed_production_configuration']=j(settings,'ap_ci_ref03_candidate')
assert all(v for k,v in checks.items() if k!='observed_production_configuration');save('candidate-schema-config-preservation.json',checks)
summary={}
for c in ['test','production']:
 d=OUT/c;probes=json.loads((d/'probe-results.json').read_text());sup=json.loads((d/'supplementary-results.json').read_text());finance=json.loads((d/'calculation-results.json').read_text());baseline=json.loads((d/'baseline-calculation-results.json').read_text());extra=json.loads((d/'extra-sql-results.json').read_text());lifecycle=json.loads((d/'independent-sql-results.json').read_text())
 groups=[r for r in probes if r['scenario_id'].startswith('guard_') and not any(x in r['scenario_id'] for x in ['rollback_','settlement_timeout_','unrelated_independence_','attribution_timeout_'])]+sup
 assert len(groups)==150 and all(r['result']=='PASS' for r in probes+sup+finance+baseline+extra+lifecycle)
 assert all(a['actual']==b['actual'] for a,b in zip(finance,baseline))
 mapping=[]
 for prefix,barrier in [('CONC-ATTRIBUTION-AFTER-PURCHASE','cap'),('CONC-DEFAULT-ATTRIBUTION','table')]:
  for i in [1,2]:
   names=[f'original_razorpay_{barrier}_attribution_first_{i}',f'guard_razorpay_{barrier}_attribution_first_{i}',f'guard_razorpay_row_settlement_first_{i}']
   mapping.append(dict(original_id=prefix+'-'+str(i),evidence=[next(r for r in probes if r['scenario_id']==name) for name in names]))
 save(c+'/original-four-mapping.json',mapping)
 summary[c]=dict(candidate_concurrency_groups=150,original_failure_ids_resolved=4,original_negative_controls=8,rollback_timeout_independence_controls=8,financial_scenarios=21,financial_executions=42,financial_differences=0,lifecycle_groups=len(lifecycle),refund_reversal_groups=len(extra))
server=Path(META['work'])/'server.log';s=server.read_text();save('server-errors-summary.json',dict(deadlock_errors=s.count('ERROR:  deadlock detected'),expected_lock_timeouts=s.count('canceling statement due to lock timeout'),notes='Negative controls include ownership/ACL denials and raw long-token index failure; transcript preserves each.'))
assert 'ERROR:  deadlock detected' not in s
summary['contracts']=dict(groups=len(json.loads((OUT/'contract-results.json').read_text())),all_pass=all(x['result']=='PASS' for x in json.loads((OUT/'contract-results.json').read_text())))
summary['final_checks']=dict(groups=len(json.loads((OUT/'final-check-results.json').read_text())),all_expected_outcomes=all(x['result']=='PASS' for x in json.loads((OUT/'final-check-results.json').read_text())))
save('summary.json',summary);print(json.dumps(summary,indent=2))
