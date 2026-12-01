"""Additional alternative rejection and shared-guard compatibility probes."""
from pathlib import Path
source=Path(__file__).with_name('probes.py').read_text()
exec(source[:source.index('\ntry:\n')],globals())

def record(name,ok,**data):
 row=dict(scenario_id=name,result='PASS' if ok else 'FAIL',**data);RESULTS.append(row)
 (OUT/'supplementary-results.json').write_text(json.dumps(RESULTS,indent=2)+'\n')
 print(row['result'],name,flush=True);assert ok,row

try:
 sql('create database '+DB+' template '+ENV['PGDATABASE']+';',db='postgres')
 sql("update public.referral_settings set enabled=true,friend_discount_percent=10,friend_discount_max=100,referrer_credit_amount=50,credit_hold_days=7,credit_expiry_days=null,wallet_max_percent=50,require_verified_phone=false,max_referrals_per_user=null where id=true;")
 # A second eligibility check cannot see a settlement that starts afterwards.
 recheck=ORIGINAL.replace("  return jsonb_build_object('status', 'success'", "  if exists(select 1 from public.purchases where user_id=v_uid and status='success') or exists(select 1 from public.orders where user_id=v_uid and status='paid') then\n    raise exception 'eligibility changed' using errcode='40001';\n  end if;\n  return jsonb_build_object('status', 'success'",1)
 (OUT/'rejected-recheck.sql').write_text('-- REJECTED EXPERIMENT. DO NOT DEPLOY.\n'+recheck)
 sql(recheck)
 for provider in ['razorpay','play']:
  for i in range(1,3):
   f=fixture(provider)
   query=f['apply'].replace('commit;',"select 'READY';")
   # Suppress function output while keeping the transaction open after success.
   auth=f"perform set_config('request.jwt.claims','{{\"sub\":\"{f['buyer']}\",\"role\":\"authenticated\"}}',true);"
   code=sql(f"select referral_code from public.profiles where id='{f['ref']}';")
   a=hold(auth+f"assert public.apply_referral_code('{code}')->>'status'='success';",f'recheck_{provider}_{i}')
   sql(f['settle']);finish(a,'commit;\n');actual=facts(f)
   record(f'reject_recheck_{provider}_{i}',actual['referrals']==1 and actual['purchases']==1 and actual['rewards']==0 and not actual['first_order'],actual=actual,defect_reproduced=True)
 # Broad relation locks do serialize writes, but block unrelated users.
 table=ORIGINAL.replace('  select * into v_caller','  lock table public.orders,public.purchases in share mode;\n  select * into v_caller',1)
 (OUT/'rejected-table-lock.sql').write_text('-- REJECTED EXPERIMENT. DO NOT DEPLOY.\n'+table)
 sql(table)
 for provider in ['razorpay','play']:
  f=fixture(provider);g=fixture(provider)
  code=sql(f"select referral_code from public.profiles where id='{f['ref']}';")
  a=hold(f"perform set_config('request.jwt.claims','{{\"sub\":\"{f['buyer']}\",\"role\":\"authenticated\"}}',true);assert public.apply_referral_code('{code}')->>'status'='success';",'table_'+provider)
  r=sql("begin;set local lock_timeout='100ms';"+g['settle']+'commit;',error=True)
  record('reject_table_lock_independence_'+provider,r['exit']!=0 and 'lock timeout' in r['stderr'] and facts(g)['purchases']==0,worker=r,unrelated_user_blocked=True)
  finish(a,'rollback;\n')
 install('guard')
 # Distinct products for the same buyer, rather than duplicate callbacks alone.
 for provider in ['razorpay','play']:
  for i in range(1,11):
   f=fixture(provider);g=fixture(provider,buyer=f['buyer']);sql(f['apply'])
   with cf.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(lambda q:sql(q),[f['settle'],g['settle']]))
   actual=j(f"select json_build_object('purchases',(select count(*) from public.purchases where user_id='{f['buyer']}' and status='success'),'rewards',(select count(*) from public.wallet_ledger where referral_id=(select id from public.referrals where referred_id='{f['buyer']}') and source='referral_reward'),'discount',(select sum(referral_discount) from public.orders where user_id='{f['buyer']}'));")
   record(f'guard_distinct_{provider}_{i}',actual==dict(purchases=2,rewards=1,discount=0),actual=actual)
 # Cross-user reciprocal referrals exercise a shared Wallet set with two guards.
 for i in range(1,11):
  f=fixture('razorpay');g=fixture('play',buyer=f['ref'])
  sql(f['apply'])
  code=sql(f"select referral_code from public.profiles where id='{f['buyer']}';")
  sql(f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{f['ref']}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;")
  with cf.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(lambda q:sql(q),[f['settle'],g['settle']]))
  record(f'guard_reciprocal_wallets_{i}',facts(f)['purchases']==1 and facts(g)['purchases']==1 and facts(f)['rewards']==1 and facts(g)['rewards']==1,first=facts(f),second=facts(g))
 # Fresh direct baseline calculation run, using the same 21 original assertions.
 baseline=(OUT/'referral-deep-synthetic.py').read_text()
 a=baseline.index(' # Duplicate settlement plus concurrent maturity')
 b=baseline.index('\nfinally:')
 baseline=baseline[:a]+baseline[b:]
 baseline=baseline.replace("ENV['PGDATABASE']='ap_ci_ref03_candidate'","ENV['PGDATABASE']='ap_ci_ref03_baseline'")
 baseline=baseline.replace("OUT/'calculation-results.json'","OUT/'baseline-calculation-results.json'").replace("OUT/'independent-sql-results.json'","OUT/'baseline-independent-sql-results.json'").replace("OUT/'independent-sql-transcript.json'","OUT/'baseline-calculation-transcript.json'")
 exec(compile(baseline,'baseline-calculation', 'exec'),{'__name__':'__main__'})
 before=json.loads((OUT/'baseline-calculation-results.json').read_text());after=json.loads((OUT/'calculation-results.json').read_text())
 changes=[dict(scenario_id=a['scenario_id'],before=a['actual'],after=b['actual']) for a,b in zip(before,after) if a['scenario_id']!=b['scenario_id'] or a['actual']!=b['actual'] or a['expected']!=b['expected']]
 assert len(before)==len(after)==21
 record('financial_21_direct_parity',not changes,rows=21,differences=changes)
finally:
 for p in CHILDREN:
  if p.poll() is None:p.kill();p.communicate()
 (OUT/'supplementary-transcript.json').write_text(json.dumps(STEPS,indent=2)+'\n')
 sql('drop database if exists '+DB+' with(force);',db='postgres')
