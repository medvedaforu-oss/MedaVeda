import pathlib,json,subprocess,os,uuid,concurrent.futures,time,re,hashlib
from decimal import Decimal,ROUND_HALF_UP,ROUND_FLOOR
ROOT=pathlib.Path('/home/ganeshp8545/AyurPulse');OUT=pathlib.Path(__file__).resolve().parent;meta=json.loads((OUT/'instance.json').read_text());ENV=dict(meta['environment'],PGOPTIONS='-c search_path=public,extensions -c statement_timeout=120000 -c lock_timeout=5000');ENV['PGDATABASE']='ap_ci_ref03_baseline';DB='ap_ci_referral_deep_'+uuid.uuid4().hex[:10];assert ENV['PGHOST'].startswith('/tmp/medveda-ref03-final-')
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
 o=j(f"select public.create_play_order('{u}','{pid}');");assert o['ok'],o;return o
def playsettle(u,pid,o,token):return j(f"select public.settle_play_purchase('{u}','{o['order_id']}','{pid}','{o['play_sku']}','{token}',now());")
def worker(query,app):
 return subprocess.Popen(P+['-d',DB],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,cwd=ROOT,env=dict(ENV,PGAPPNAME=app))
def finish(p,query=None):
 a,b=p.communicate(query,timeout=30);assert p.returncode==0,b;return a.strip()
try:
 sql('create database '+DB+' template '+ENV['PGDATABASE']+';',db='postgres')
 sql("update public.referral_settings set enabled=true,friend_discount_percent=15,friend_discount_max=50,referrer_credit_amount=50,credit_hold_days=1,credit_expiry_days=30,wallet_max_percent=70,require_verified_phone=false,max_referrals_per_user=null where id=true;")
 # All 21 financial matrix rows call the actual unmodified pricing/settlement RPCs.
 for price in [5,10,49,99,199,499,999]:
  for mode in ['razorpay','razorpay_wallet','play']:
   a=user('matrix-referrer');b=user('matrix-buyer');rid=refer(a,b);pid=product('matrix',price)
   if mode=='razorpay_wallet':sql(f"insert into public.wallet_ledger(user_id,entry_type,status,amount,source) values('{b}','credit','available',1000,'admin_adjustment');")
   if mode=='play':
    marktiers();o=playorder(b,pid);playsettle(b,pid,o,'synthetic-matrix-'+uuid.uuid4().hex)
   else:o=order(b,pid,mode=='razorpay_wallet');settle(o)
   actual=j(f"select json_build_object('price',list_price,'discount',referral_discount,'wallet',wallet_amount,'payable',amount,'reward',(select coalesce(sum(amount),0) from public.wallet_ledger where order_id=o.id and source='referral_reward'),'pending',(select pending from public.wallet_balance_of('{a}')),'available',(select available from public.wallet_balance_of('{a}'))) from public.orders o where id='{o['order_id']}';")
   discount=min(Decimal(50),(Decimal(price)*Decimal('.15')).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)) if mode!='play' else Decimal(0)
   w=((Decimal(price)-discount)*Decimal('.70')).quantize(Decimal('.01'),rounding=ROUND_FLOOR) if mode=='razorpay_wallet' else Decimal(0)
   expected=dict(price=price,discount=float(discount),wallet=float(w),payable=float(Decimal(price)-discount-w),reward=50,pending=50,available=0)
   row={'scenario_id':f'CALC-{mode}-{price}','provider':mode,'expected':expected,'actual':actual,'reward_base':'not applicable; configured fixed credit','result':'PASS' if expected==actual else 'FAIL'};calculations.append(row)
   print(row['result'],row['scenario_id'],flush=True)

finally:
 (OUT/'baseline-calculation-results.json').write_text(json.dumps(calculations,indent=2)+'\n');(OUT/'baseline-independent-sql-results.json').write_text(json.dumps(records,indent=2)+'\n');(OUT/'baseline-calculation-transcript.json').write_text(json.dumps(steps,indent=2)+'\n')
 sql('drop database if exists '+DB+' with(force);',db='postgres')
 print('FINISHED calculations',len(calculations),'checks',len(records),flush=True)
