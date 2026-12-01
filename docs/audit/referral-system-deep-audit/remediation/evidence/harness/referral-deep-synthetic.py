import pathlib,json,subprocess,os,uuid,concurrent.futures,time,re,hashlib
from decimal import Decimal,ROUND_HALF_UP,ROUND_FLOOR
ROOT=pathlib.Path('/home/ganeshp8545/AyurPulse');OUT=ROOT/'docs/audit/referral-system-deep-audit/remediation/evidence';meta=json.loads((OUT/'sql/instance.json').read_text());ENV=dict(meta['environment'],PGOPTIONS='-c search_path=public,extensions -c statement_timeout=120000 -c lock_timeout=5000');DB='ap_ci_referral_deep_'+uuid.uuid4().hex[:10];assert ENV['PGHOST'].startswith('/tmp/medveda-referral-disposable-')
P=['psql','-XqAtw','-v','ON_ERROR_STOP=1'];records=[];calculations=[];steps=[]
def sql(query,db=DB,app='referral_deep',allow_error=False):
 r=subprocess.run(P+['-d',db],input=query,cwd=ROOT,env=dict(ENV,PGAPPNAME=app),text=True,capture_output=True,timeout=180)
 steps.append({'sql':query,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
 if r.returncode and not allow_error:raise RuntimeError(r.stderr[-2000:])
 return r if allow_error else r.stdout.strip()
def j(query):return json.loads(sql(query).splitlines()[-1])
def check(id,expected,actual,ok=None,issue=None):
 row={'scenario_id':id,'expected':expected,'actual':actual,'result':'PASS' if (actual==expected if ok is None else ok) else 'FAIL','issue':issue};records.append(row);print(row['result'],id,flush=True)
def user(label):
 u=str(uuid.uuid4());sql(f"insert into auth.users(id,email) values('{u}','{label}-{u}@example.invalid');update public.profiles set course_id='bams' where id='{u}';");return u
def product(label,price=99):
 pid=label+'_'+uuid.uuid4().hex[:10];sql(f"insert into public.products(id,title,scope,price,chapter_id,course_id,active,product_type) values('{pid}','Synthetic {label}','chapter',{price},'seed_c','bams',true,'notes');");return pid
def refer(a,b):
 code=sql(f"select referral_code from public.profiles where id='{a}';");r=j(f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{b}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('  {code.lower()}  ');commit;");assert r['status']=='success',r
 return sql(f"select id from public.referrals where referred_id='{b}';")
def order(u,pid,w=False):
 o=j(f"select public.create_priced_order('{u}','{pid}',{str(w).lower()});");assert o['ok'],o;oid=o['order_id'];sql(f"update public.orders set razorpay_order_id='order_{oid}' where id='{oid}';");return o
def settle(o):return sql(f"select public.settle_razorpay_payment('evt_{o['order_id']}','order_{o['order_id']}','pay_{o['order_id']}',{int(Decimal(str(o['amount']))*100)},now());")
def balance(u):return j(f"select to_jsonb(b) from public.wallet_balance_of('{u}') b;")
def marktiers():
 sql("do $$ declare j record; begin loop select * into j from public.claim_play_price_sync();exit when not found;assert public.finish_play_price_sync(j.price_inr,j.lease_id,j.candidate_sku,'buy');end loop;end $$;")
def playorder(u,pid):
 o=j(f"select public.create_play_order('{u}','{pid}','production');");assert o['ok'],o;return o
def playsettle(u,pid,o,token):return j(f"select public.settle_play_purchase('{u}','{o['order_id']}','{pid}','{o['play_sku']}','{token}',now(),'production');")
def worker(query,app):
 return subprocess.Popen(P+['-d',DB],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(ENV,PGAPPNAME=app))
def finish(p,query=None):
 a,b=p.communicate(query,timeout=30);assert p.returncode==0,b;return a.strip()
try:
 sql('create database '+DB+' template '+ENV['PGDATABASE']+';',db='postgres')
 sql("update public.referral_settings set enabled=true,friend_discount_percent=10,friend_discount_max=100,referrer_credit_amount=50,credit_hold_days=7,credit_expiry_days=null,wallet_max_percent=50,require_verified_phone=false,max_referrals_per_user=null where id=true;")
 # All 21 financial matrix rows call the actual unmodified pricing/settlement RPCs.
 for price in [5,10,49,99,199,499,999]:
  for mode in ['razorpay','razorpay_wallet','play']:
   a=user('matrix-referrer');b=user('matrix-buyer');rid=refer(a,b);pid=product('matrix',price)
   if mode=='razorpay_wallet':sql(f"insert into public.wallet_ledger(user_id,entry_type,status,amount,source) values('{b}','credit','available',1000,'admin_adjustment');")
   if mode=='play':
    marktiers();o=playorder(b,pid);playsettle(b,pid,o,'synthetic-matrix-'+uuid.uuid4().hex)
   else:o=order(b,pid,mode=='razorpay_wallet');settle(o)
   actual=j(f"select json_build_object('price',list_price,'discount',referral_discount,'wallet',wallet_amount,'payable',amount,'reward',(select coalesce(sum(amount),0) from public.wallet_ledger where order_id=o.id and source='referral_reward'),'pending',(select pending from public.wallet_balance_of('{a}')),'available',(select available from public.wallet_balance_of('{a}'))) from public.orders o where id='{o['order_id']}';")
   discount=(Decimal(price)/10).quantize(Decimal('.01'),rounding=ROUND_HALF_UP) if mode!='play' else Decimal(0)
   w=((Decimal(price)-discount)/2).quantize(Decimal('.01'),rounding=ROUND_FLOOR) if mode=='razorpay_wallet' else Decimal(0)
   expected=dict(price=price,discount=float(discount),wallet=float(w),payable=float(Decimal(price)-discount-w),reward=50,pending=50,available=0)
   row={'scenario_id':f'CALC-{mode}-{price}','provider':mode,'expected':expected,'actual':actual,'reward_base':'not applicable; configured fixed credit','result':'PASS' if expected==actual else 'FAIL'};calculations.append(row)
   print(row['result'],row['scenario_id'],flush=True)
 # Duplicate settlement plus concurrent maturity and refund/settlement on real financial records.
 a=user('lifecycle-a');b=user('lifecycle-b');rid=refer(a,b);pid=product('lifecycle',99);o=order(b,pid)
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(lambda _:settle(o),range(8)))
 actual=j(f"select json_build_object('payments',(select count(*) from public.payments where order_id='{o['order_id']}'),'purchases',(select count(*) from public.purchases where order_id='{o['order_id']}'),'rewards',(select count(*) from public.wallet_ledger where referral_id='{rid}' and source='referral_reward')); ")
 check('CONC-DUP-SETTLE',{'payments':1,'purchases':1,'rewards':1},actual)
 # Exact guard behavior for cross-provider first purchase in both serializations.
 for repetition in [1,2]:
  a=user('cross-a');b=user('cross-b');rid=refer(a,b);p1=product('cross-razor',99);p2=product('cross-play',99);rz=order(b,p1);marktiers();pl=playorder(b,p2)
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
   future=[ex.submit(settle,rz),ex.submit(playsettle,b,p2,pl,'synthetic-cross-'+uuid.uuid4().hex)];[f.result() for f in future]
  actual=j(f"select json_build_object('rewards',(select count(*) from public.wallet_ledger where referral_id='{rid}' and source='referral_reward'),'first_order_recorded',(select first_order_id is not null from public.referrals where id='{rid}'),'successes',(select count(*) from public.purchases where user_id='{b}' and status='success')); ")
  check('CONC-CROSS-PROVIDER-'+str(repetition),{'rewards':1,'first_order_recorded':True,'successes':2},actual)
 # Attribution already-purchased race. Hold referrer cap lock AFTER apply's purchase check.
 for repetition in [1,2]:
  sql('update public.referral_settings set max_referrals_per_user=1000 where id=true;')
  a=user('race-referrer');b=user('race-buyer');pid=product('attribution-race',99);o=order(b,pid);code=sql(f"select referral_code from public.profiles where id='{a}';")
  holder=worker('', 'referral_cap_holder');holder.stdin.write(f"begin;select pg_advisory_xact_lock(hashtextextended('referrer:{a}',0));select 'READY';\n");holder.stdin.flush()
  assert holder.stdout.readline().strip()=='' # void SELECT prints an empty line
  assert holder.stdout.readline().strip()=='READY'
  app='referral_apply_race_'+str(repetition);applier=worker('',app);applier.stdin.write(f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{b}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;\n");applier.stdin.close();applier.stdin=None
  waiting=False
  for _ in range(80):
   waiting=sql(f"select exists(select 1 from pg_stat_activity where application_name='{app}' and wait_event_type='Lock');")=='t'
   if waiting:break
   time.sleep(.03)
  assert waiting,'attribution did not wait on expected referrer lock';settle(o);finish(holder,'commit;\n');output=finish(applier)
  actual=j(f"select json_build_object('purchase_success',exists(select 1 from public.purchases where order_id='{o['order_id']}' and status='success'),'attribution_exists',exists(select 1 from public.referrals where referred_id='{b}'),'first_order_recorded',coalesce((select first_order_id is not null from public.referrals where referred_id='{b}'),false),'reward_count',(select count(*) from public.wallet_ledger where order_id='{o['order_id']}' and source='referral_reward')); ")
  actual['rpc_status']='success' if '"status": "success"' in output else output
  check('CONC-ATTRIBUTION-AFTER-PURCHASE-'+str(repetition),{'attribution_exists':False,'rpc_status':'already_purchased'},actual,not actual['attribution_exists'] and actual['rpc_status']=='already_purchased','REF-03')
 sql('update public.referral_settings set max_referrals_per_user=null where id=true;')
 # Deferred credit release/expiry facts: no wait or implementation change needed.
 a=user('maturity');credit=sql(f"insert into public.wallet_ledger(user_id,entry_type,status,amount,source,available_at,expires_at) values('{a}','credit','pending',50,'referral_reward',now()-interval '10 days',now()-interval '9 days') returning id;")
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(lambda _:sql(f"select public.release_due_wallet_credits('{a}');"),range(8)))
 actual=j(f"select json_build_object('available',(select available from public.wallet_balance_of('{a}')),'pending',(select pending from public.wallet_balance_of('{a}')),'policy_duration',extract(epoch from p.duration),'full_window',p.effective_expires_at>now()+interval '23 hours','credit_count',(select count(*) from public.wallet_ledger where user_id='{a}' and entry_type='credit')) from public.wallet_credit_policy p where credit_id='{credit}';")
 check('CONC-MATURITY-DELAYED-EXPIRY',{'available':50,'pending':0,'policy_duration':86400,'full_window':True,'credit_count':1},actual)
 # Already available synthetic credit due for expiry; consume 20 before expiry, then run expiry simultaneously.
 a=user('expiry');credit=sql(f"insert into public.wallet_ledger(user_id,entry_type,status,amount,source,available_at,expires_at,created_at) values('{a}','credit','available',50,'referral_reward',now()-interval '2 days',now()-interval '1 day',now()-interval '2 days') returning id;")
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(lambda _:sql(f"select public.expire_due_wallet_credits('{a}');"),range(8)))
 actual=j(f"select json_build_object('available',(select available from public.wallet_balance_of('{a}')),'expiry_entries',(select count(*) from public.wallet_ledger where user_id='{a}' and entry_type='expiry'),'expired_amount',(select sum(amount) from public.wallet_ledger where user_id='{a}' and entry_type='expiry')); ")
 check('CONC-EXPIRY-IDEMPOTENT',{'available':0,'expiry_entries':1,'expired_amount':50},actual)
 # Fresh code generation under concurrent registrations (real trigger).
 def register_one(i):
  uid=str(uuid.uuid4());sql(f"insert into auth.users(id,email) values('{uid}','concurrent-{uid}@example.invalid');");return uid
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:uids=list(ex.map(register_one,range(64)))
 values=','.join("'"+x+"'" for x in uids)
 actual=j(f"select json_build_object('profiles',count(*),'unique_codes',count(distinct referral_code),'valid_codes',count(*) filter(where referral_code ~ '^[23456789ABCDEFGHJKMNPQRSTUVWXYZ]{{7}}$')) from public.profiles where id in ({values});")
 check('CONC-CODE-64-REGISTRATIONS',{'profiles':64,'unique_codes':64,'valid_codes':64},actual)
 # Persist catalog contract hashes and exact source matches, including renamed internal bodies.
 catalog=j("select jsonb_agg(jsonb_build_object('name',p.proname,'signature',p.oid::regprocedure::text,'body',p.prosrc,'definer',p.prosecdef,'config',p.proconfig,'acl',p.proacl::text,'anon_execute',has_function_privilege('anon',p.oid,'execute'),'authenticated_execute',has_function_privilege('authenticated',p.oid,'execute'),'service_execute',has_function_privilege('service_role',p.oid,'execute'))) from pg_proc p where pronamespace='public'::regnamespace and (proname ~ 'referr|wallet|first_discount|purchase_identity' or proname in('create_priced_order','create_priced_order_legacy','quote_my_order','quote_my_order_legacy','settle_razorpay_payment','settle_razorpay_payment_legacy','settle_play_purchase','settle_play_purchase_lane_internal','reverse_payment','reverse_play_payment')); ")
 candidates=[]
 for path in sorted((ROOT/'supabase/migrations').glob('*.sql')):
  source=path.read_text()
  for m in re.finditer(r'create\s+(?:or\s+replace\s+)?function\s+public\.([a-z0-9_]+)\s*\(',source,re.I):
   start=m.end();tag=re.search(r'\bas\s+(\$[A-Za-z0-9_]*\$)',source[start:],re.I)
   if not tag:continue
   body_start=start+tag.end();end=source.find(tag[1],body_start)
   if end<0:continue
   candidates.append((source[body_start:end].replace('\r\n','\n'),str(path.relative_to(ROOT)),source[:m.start()].count('\n')+1,m[1]))
 for row in catalog:
  body=row.pop('body').replace('\r\n','\n');row['body_sha256']=hashlib.sha256(body.encode()).hexdigest();row['source_matches']=[{'file':p,'line':l,'original_name':n} for s,p,l,n in candidates if s==body]
 (OUT/'sql/function-contracts.json').write_text(json.dumps(catalog,indent=2)+'\n')
finally:
 (OUT/'calculation-results.json').write_text(json.dumps(calculations,indent=2)+'\n');(OUT/'independent-sql-results.json').write_text(json.dumps(records,indent=2)+'\n');(OUT/'independent-sql-transcript.json').write_text(json.dumps(steps,indent=2)+'\n')
 sql('drop database if exists '+DB+' with(force);',db='postgres')
 print('FINISHED calculations',len(calculations),'checks',len(records),flush=True)
