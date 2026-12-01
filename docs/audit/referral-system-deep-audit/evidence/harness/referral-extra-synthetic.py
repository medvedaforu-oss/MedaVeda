import pathlib,json,subprocess,os,uuid,concurrent.futures,time,re,hashlib
from decimal import Decimal,ROUND_HALF_UP,ROUND_FLOOR
ROOT=pathlib.Path('/home/ganeshp8545/AyurPulse');OUT=ROOT/'docs/audit/referral-system-deep-audit/evidence';meta=json.loads((OUT/'sql/instance.json').read_text());ENV=meta['environment'];ENV=dict(ENV,PGOPTIONS='-c search_path=public,extensions -c statement_timeout=120000 -c lock_timeout=5000');DB='ap_ci_referral_deep_'+uuid.uuid4().hex[:10];assert ENV['PGHOST'].startswith('/tmp/medveda-referral-disposable-')
P=['psql','-XqAtw','-v','ON_ERROR_STOP=1'];records=json.loads((OUT/'extra-sql-results-first-attempt.json').read_text());calculations=[];steps=[]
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
 for provider in ['play']:
  for stage,spent in [('pending',0),('available',0),('partial_spent',20),('fully_spent',50)]:
   sql("update public.referral_settings set credit_hold_days="+('7' if stage=='pending' else '0')+" where id=true;")
   a=user('refund-a');b=user('refund-b');rid=refer(a,b);pid=product('refund',99)
   if provider=='play':marktiers();o=playorder(b,pid);token='synthetic-refund-'+uuid.uuid4().hex;playsettle(b,pid,o,token)
   else:o=order(b,pid);settle(o)
   if stage!='pending':sql(f"select public.release_due_wallet_credits('{a}');")
   if spent:
    spendprod=product('reward-redemption',spent*2);spendo=order(a,spendprod,True);settle(spendo);assert spendo['wallet_amount']==spent
   reverse=(f"select public.reverse_play_payment('{token}');" if provider=='play' else f"select public.handle_payment_refund('pay_{o['order_id']}',true);")
   sql(reverse);sql(reverse)
   actual=j(f"select json_build_object('available',(select available from public.wallet_balance_of('{a}')),'pending',(select pending from public.wallet_balance_of('{a}')),'reversal_entries',(select count(*) from public.wallet_ledger where order_id='{o['order_id']}' and entry_type='reversal'),'reversed',(select coalesce(sum(amount),0) from public.wallet_ledger where order_id='{o['order_id']}' and entry_type='reversal'),'unrecovered',(select count(*) from public.order_review_flags where order_id='{o['order_id']}' and reason='referral_credit_unrecovered'),'access',(select count(*) from public.purchases where order_id='{o['order_id']}' and status='success')); ")
   expected=dict(available=0,pending=0,reversal_entries=0 if stage=='pending' or spent==50 else 1,reversed=0 if stage=='pending' else 50-spent,unrecovered=1 if spent else 0,access=0)
   check('REFUND-'+provider+'-'+stage,expected,actual)
 # Default unlimited-referral setting: barrier blocks attribution INSERT after all checks.
 sql('update public.referral_settings set credit_hold_days=7,max_referrals_per_user=null where id=true;')
 for repetition in [1,2]:
  a=user('default-race-a');b=user('default-race-b');pid=product('default-race',99);o=order(b,pid);code=sql(f"select referral_code from public.profiles where id='{a}';")
  holder=worker('', 'default_referral_barrier');holder.stdin.write("begin;lock table public.referrals in share mode;select 'READY';\n");holder.stdin.flush();assert holder.stdout.readline().strip()=='READY'
  app='default_referral_apply_'+str(repetition);applier=worker('',app);applier.stdin.write(f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{b}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;\n");applier.stdin.close();applier.stdin=None
  waiting=False
  for _ in range(80):
   waiting=sql(f"select exists(select 1 from pg_stat_activity where application_name='{app}' and wait_event_type='Lock');")=='t'
   if waiting:break
   time.sleep(.03)
  assert waiting;settle(o);finish(holder,'commit;\n');r=finish(applier)
  actual=j(f"select json_build_object('purchase_success',exists(select 1 from public.purchases where order_id='{o['order_id']}' and status='success'),'attribution_exists',exists(select 1 from public.referrals where referred_id='{b}'),'first_order_recorded',coalesce((select first_order_id is not null from public.referrals where referred_id='{b}'),false),'reward_count',(select count(*) from public.wallet_ledger where order_id='{o['order_id']}' and source='referral_reward')); ")
  actual['rpc_status']='success' if '\"status\": \"success\"' in r else r
  check('CONC-DEFAULT-ATTRIBUTION-'+str(repetition),{'attribution_exists':False,'rpc_status':'already_purchased'},actual,not actual['attribution_exists'],'REF-03')
 # Refund versus settlement and release races; no additional credit after reversal.
 for repetition in [1,2]:
  sql('update public.referral_settings set credit_hold_days=0 where id=true;');a=user('reverse-race-a');b=user('reverse-race-b');rid=refer(a,b);pid=product('reverse-race');o=order(b,pid);settle(o)
  def action(i):
   if i%3==0:return sql(f"select public.handle_payment_refund('pay_{o['order_id']}',true);")
   if i%3==1:return settle(o)
   return sql(f"select public.release_due_wallet_credits('{a}');")
  with concurrent.futures.ThreadPoolExecutor(max_workers=9) as ex:list(ex.map(action,range(9)))
  actual=j(f"select json_build_object('available',(select available from public.wallet_balance_of('{a}')),'pending',(select pending from public.wallet_balance_of('{a}')),'reward_count',(select count(*) from public.wallet_ledger where referral_id='{rid}' and entry_type='credit'),'access',(select count(*) from public.purchases where order_id='{o['order_id']}' and status='success'),'max_reversal',(select count(*)<=1 from public.wallet_ledger where referral_id='{rid}' and entry_type='reversal')); ")
  check('CONC-REFUND-SETTLE-MATURE-'+str(repetition),dict(available=0,pending=0,reward_count=1,access=0,max_reversal=True),actual)
finally:
 (OUT/'extra-sql-results.json').write_text(json.dumps(records,indent=2)+'\n');(OUT/'extra-sql-transcript.json').write_text(json.dumps(steps,indent=2)+'\n');sql('drop database if exists '+DB+' with(force);',db='postgres');print('FINISHED extra checks',len(records),flush=True)
