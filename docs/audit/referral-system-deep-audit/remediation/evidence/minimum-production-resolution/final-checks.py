from pathlib import Path
import json,sys,subprocess,os,uuid,re,time
OUT=Path(__file__).resolve().parent
src=(OUT/'run.py').read_text();exec(src[:src.index("\nif sys.argv[1]=='reconcile':")].replace("sys.argv[1]","'final-checks'"),globals())
rows=[]
def check(name,ok,**data):
 rows.append(dict(name=name,result='PASS' if ok else 'FAIL',**data));save('final-check-results.json',rows);print(rows[-1]['result'],name,flush=True);assert ok,rows[-1]
# Normalize only known PostgreSQL JSON/array and deparser representations.
raw=json.loads((OUT/'baseline-schema-comparison.json').read_text());normalized={}
for name,v in raw.items():
 remaining=[]
 for d in v['different']:
  a,b=d['retained'].copy(),d['local'].copy()
  if name=='policies':
   a['roles']=a['roles'].strip('{}').split(',') if isinstance(a['roles'],str) else a['roles']
  if name=='indexes':
   a['definition']=a['definition'].replace('extensions.digest(', 'digest(')
  if a!=b:remaining.append(d)
 normalized[name]=dict(retained=v['retained'],local=v['local'],missing=v['missing'],extra=v['extra'],different=remaining)
check('retained-public-schema-semantic-parity',all(not v[k] for v in normalized.values() for k in ['missing','extra','different']))
save('baseline-schema-normalized-comparison.json',normalized)
# Real runtime identity, caller lock-order and isolation checks.
identity=j("select json_build_object('listen',current_setting('listen_addresses'),'addr',inet_server_addr(),'isolation',current_setting('transaction_isolation'),'version',version());")
check('private-read-committed-cluster',identity['listen']=='' and identity['addr'] is None and identity['isolation']=='read committed',actual=identity)
for file in ['baseline-functions.json','candidate-functions.json']:
 cat=json.loads((OUT/file).read_text());callers=[r for r in cat if 'wallet_lock_order_parties' in r['definition'] and not r['signature'].startswith('wallet_lock_order_parties(')]
 check(file+'-six-direct-helper-callers',len(callers)==6,callers=[r['signature'] for r in callers])
 for r in callers:
  body=r['definition'].split('AS $function$',1)[1];helper=body.index('wallet_lock_order_parties');pre=body[:helper]
  check(file+'-guard-before-financial-locks-'+r['signature'],not re.search(r'for update|pg_advisory_xact_lock',pre,re.I))
# Exact production configuration, hold/expiry facts and actual five-referral cap.
db='ap_ci_minimum_final_'+uuid.uuid4().hex[:8];sql('create database '+db+' template ap_ci_ref03_candidate;',db='postgres')
try:
 def user(label):
  uid=str(uuid.uuid4());sql(f"insert into auth.users(id,email) values('{uid}','{label}-{uid}@example.invalid');update public.profiles set course_id='bams' where id='{uid}';",db);return uid
 ref=user('hold-ref');buyer=user('hold-buyer');code=sql(f"select referral_code from public.profiles where id='{ref}';",db)
 def apply(uid):return f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{uid}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;"
 check('production-attribution',j(apply(buyer),db)['status']=='success')
 order=j(f"select public.create_priced_order('{buyer}','seed_product',false);",db);oid=order['order_id']
 check('production-49-razorpay-pricing',order['referral_discount']==7.35 and order['amount']==41.65,actual=order)
 sql(f"update public.orders set razorpay_order_id='order_exact_hold' where id='{oid}';select public.settle_razorpay_payment('evt_exact_hold','order_exact_hold','pay_exact_hold',4165,now());",db)
 facts=j(f"select json_build_object('reward',l.amount,'hold_seconds',extract(epoch from l.available_at-l.created_at),'expiry_duration',extract(epoch from p.duration),'status',l.status,'first_available',p.first_available_at,'effective_expiry',p.effective_expires_at) from public.wallet_ledger l join public.wallet_credit_policy p on p.credit_id=l.id where l.order_id='{oid}' and source='referral_reward';",db)
 check('production-50-reward-1-day-hold-30-day-policy',facts==dict(reward=50,hold_seconds=86400,expiry_duration=2592000,status='pending',first_available=None,effective_expiry=None),actual=facts)
 for i in range(5):
  u=user('cap');status=j(apply(u),db)['status'];check('production-cap-attribution-'+str(i+2),status==('success' if i<4 else 'referrer_limit_reached'),status=status)
 # Isolation boundary counterexample: an old transaction-wide snapshot survives the new guard.
 rrref=user('rrref');rrcode=sql(f"select referral_code from public.profiles where id='{rrref}';",db)
 uid=user('rr');o=j(f"select public.create_priced_order('{uid}','seed_product',false);",db);oid=o['order_id']
 sql(f"update public.orders set razorpay_order_id='order_rr' where id='{oid}';",db)
 h=subprocess.Popen(P+['-d',db],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=ENV,text=True)
 h.stdin.write(f"begin isolation level repeatable read;select count(*) from public.orders where user_id='{uid}';select 'READY';\n");h.stdin.flush()
 while h.stdout.readline().strip()!='READY':pass
 sql(f"select public.settle_razorpay_payment('evt_rr','order_rr','pay_rr',4900,now());",db)
 out,err=h.communicate(f"select set_config('request.jwt.claims','{{\"sub\":\"{uid}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{rrcode}');commit;\n",timeout=15)
 check('repeatable-read-is-outside-contract',h.returncode==0 and '"status": "success"' in out,output=out,error=err,negative_control=True)
 # Separate prepared Play path: demonstrate raw token-index limit then exact prerequisites.
 sql("do $$declare j record;begin loop select * into j from public.claim_play_price_sync();exit when not found;assert public.finish_play_price_sync(j.price_inr,j.lease_id,j.candidate_sku,'buy');end loop;end$$;",db)
 uid=user('longtoken');o=j(f"select public.create_play_order('{uid}','seed_product');",db);oid=o['order_id'];sku=o['play_sku']
 wrong=sql(f"begin;set local role service_role;select public.settle_play_purchase('{buyer}','{oid}','seed_product','{sku}','ownership-negative-token',now());commit;",db,error=True)
 check('six-argument-play-ownership-enforced',wrong.returncode!=0 and 'ownership or product mismatch' in wrong.stderr)
 token=sql("select string_agg(md5(random()::text),'') from generate_series(1,120);",db)
 settle=f"select public.settle_play_purchase('{uid}','{oid}','seed_product','{sku}','{token}',now());"
 r=sql(settle,db,error=True)
 check('play-long-token-needs-digest-separately',r.returncode!=0 and ('index row size' in r.stderr or 'index row requires' in r.stderr),error=r.stderr,negative_control=True)
 for name in ['20261126190200_play_token_digest_indexes.sql','20261127090000_play_order_lane_isolation.sql']:
  f=ROOT/'supabase/migrations'/name;sql(f.read_text(),db);check('later-play-migration-'+name,True,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
 # Original unknown-lane order remains unknown; never backfill it to force success.
 check('later-play-old-order-remains-unknown',j(settle.replace(',now());',",now(),'production');"),db)['code']=='play_order_lane_unknown')
 # Each SQL acceptance suite expects no pre-existing production order revenue.
 # Switch to a clean disposable candidate clone before those suites.
 sql('drop database '+db+' with(force);',db='postgres')
 db='ap_ci_minimum_play_'+uuid.uuid4().hex[:8]
 sql('create database '+db+' template ap_ci_ref03_candidate;',db='postgres')
 for name in ['20261126190200_play_token_digest_indexes.sql','20261127090000_play_order_lane_isolation.sql']:
  sql((ROOT/'supabase/migrations'/name).read_text(),db)
 for name in ['play_order_lane_checks.sql','play_test_financial_isolation_checks.sql','play_duplicate_settlement_checks.sql']:
  sql("update public.play_price_sync set status='pending',attempts=0,lease_id=null,lease_until=null,next_attempt_at=now() where price_inr=49;",db)
  r=sql((ROOT/'supabase/tests'/name).read_text(),db,error=True);(OUT/(name+'.log')).write_text(r.stdout+r.stderr);
  if name=='play_test_financial_isolation_checks.sql':
   check('two-play-migrations-reproduce-separate-analytics-gap',r.returncode!=0 and 'explicit paid test order inflated production revenue' in r.stderr,error=r.stderr,expected_failure=True)
   # Separate local experiment only: minimum additional correction for this analytics assertion.
   f=ROOT/'supabase/migrations/20261127121000_explicit_test_analytics_isolation.sql'
   sql(f.read_text(),db)
   r=sql((ROOT/'supabase/tests'/name).read_text(),db,error=True);(OUT/'play-isolation-with-analytics.log').write_text(r.stdout+r.stderr)
   check('separate-analytics-prerequisite-resolves-full-suite',r.returncode==0,exit=r.returncode)
  else:check('later-play-'+name,r.returncode==0,exit=r.returncode,error=r.stderr[-1000:] if r.returncode else '')
 for sig in ['apply_referral_code(text)','wallet_lock_order_parties(text)','finish_razorpay_compensation(text,uuid,text)']:
  before=next(x for x in json.loads((OUT/'candidate-functions.json').read_text()) if x['signature']==sig)
  after=j(CAT,db);a=next(x for x in after if x['signature']==sig);check('later-play-preserves-'+sig,a==before)
finally:sql('drop database '+db+' with(force);',db='postgres')
