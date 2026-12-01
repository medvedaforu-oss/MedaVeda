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
 sql('update public.referral_settings set enabled=true,friend_discount_percent=10,friend_discount_max=100,referrer_credit_amount=50,credit_hold_days=7,credit_expiry_days=null,wallet_max_percent=50,require_verified_phone=false,max_referrals_per_user=1000 where id=true;')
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

finally:
 for p in CHILDREN:
  if p.poll() is None:p.kill();p.communicate()
 (OUT/'supplementary-transcript.json').write_text(json.dumps(STEPS,indent=2)+'\n')
 sql('drop database if exists '+DB+' with(force);',db='postgres')
