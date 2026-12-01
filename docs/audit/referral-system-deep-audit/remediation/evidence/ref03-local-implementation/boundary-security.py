import pathlib,json,subprocess,os,uuid,concurrent.futures,time,re,hashlib
from decimal import Decimal,ROUND_HALF_UP,ROUND_FLOOR
ROOT=pathlib.Path('/home/ganeshp8545/AyurPulse');OUT=ROOT/'docs/audit/referral-system-deep-audit/remediation/evidence/ref03-local-implementation';meta=json.loads((OUT/'instance.json').read_text());ENV=dict(meta['environment'],PGOPTIONS='-c search_path=public,extensions -c statement_timeout=120000 -c lock_timeout=5000');ENV['PGDATABASE']='ap_ci_ref03_candidate';DB='ap_ci_referral_deep_'+uuid.uuid4().hex[:10];assert ENV['PGHOST'].startswith('/tmp/medveda-ref03-final-')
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
 for provider in ['razorpay','play']:
  for ordering in ['attribution_first','settlement_first']:
   a=user('boundary-a');b=user('boundary-b');pid=product('boundary',99)
   if ordering=='attribution_first':refer(a,b)
   if provider=='play':marktiers();o=playorder(b,pid);playsettle(b,pid,o,'synthetic-boundary-'+uuid.uuid4().hex)
   else:o=order(b,pid);settle(o)
   code=sql(f"select referral_code from public.profiles where id='{a}';")
   result=j(f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{b}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;")
   actual=j(f"select json_build_object('referrals',(select count(*) from public.referrals where referred_id='{b}'),'rewards',(select count(*) from public.wallet_ledger where order_id='{o['order_id']}' and source='referral_reward'),'discount',(select referral_discount from public.orders where id='{o['order_id']}')); ")
   actual['status']=result['status'];expected=dict(referrals=1 if ordering=='attribution_first' else 0,rewards=1 if ordering=='attribution_first' else 0,discount=9.9 if ordering=='attribution_first' and provider=='razorpay' else 0,status='already_referred' if ordering=='attribution_first' else 'already_purchased')
   check('SERIAL-CONTROL-'+provider+'-'+ordering,expected,actual)
 a=user('parallel-a');b=user('parallel-b');code=sql(f"select referral_code from public.profiles where id='{a}';")
 query=f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{b}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;"
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:responses=list(ex.map(lambda _:j(query),range(8)))
 actual=dict(success=sum(x['status']=='success' for x in responses),already_referred=sum(x['status']=='already_referred' for x in responses),rows=int(sql(f"select count(*) from public.referrals where referred_id='{b}';")))
 check('CONCURRENT-ATTRIBUTION-8',dict(success=1,already_referred=7,rows=1),actual)
 a=user('interrupt-a');b=user('interrupt-b');code=sql(f"select referral_code from public.profiles where id='{a}';")
 auth=f"select set_config('request.jwt.claims','{{\"sub\":\"{b}\",\"role\":\"authenticated\"}}',true);"
 sql(f"begin;{auth}select public.apply_referral_code('{code}');rollback;")
 check('INTERRUPTED-ATTRIBUTION-ROLLBACK',0,int(sql(f"select count(*) from public.referrals where referred_id='{b}';")))
 sql('update public.referral_settings set max_referrals_per_user=1000 where id=true;')
 holder=worker('', 'timeout-cap-holder');holder.stdin.write(f"begin;do $$begin perform pg_advisory_xact_lock(hashtextextended('referrer:{a}',0));end$$;select 'READY';\n");holder.stdin.flush();assert holder.stdout.readline().strip()=='READY'
 r=sql(f"begin;set local lock_timeout='100ms';{auth}select public.apply_referral_code('{code}');commit;",allow_error=True)
 finish(holder,'commit;\n')
 check('LOCK-TIMEOUT-NO-PARTIAL-ATTRIBUTION',True,r.returncode!=0 and 'lock timeout' in r.stderr and int(sql(f"select count(*) from public.referrals where referred_id='{b}';"))==0)
 refer(a,b);pid=product('settlement-rollback');o=order(b,pid)
 sql(f"begin;select public.settle_razorpay_payment('evt_rollback','order_{o['order_id']}','pay_{o['order_id']}',{int(Decimal(str(o['amount']))*100)},now());rollback;")
 check('SETTLEMENT-ROLLBACK-NO-PARTIAL-CREDIT',dict(rewards=0,paid=False),j(f"select json_build_object('rewards',(select count(*) from public.wallet_ledger where order_id='{o['order_id']}'),'paid',(select status='paid' from public.orders where id='{o['order_id']}'));"))
 r=sql("begin;set local role anon;select public.apply_referral_code('ABC2345');rollback;",allow_error=True)
 check('ANONYMOUS-RPC-DENIED',True,r.returncode!=0 and 'permission denied' in r.stderr)
 r=j("select public.apply_referral_code('ABC2345');")
 check('NO-AUTH-IDENTITY-ERROR','error',r['status'])
finally:
 (OUT/'boundary-security-results.json').write_text(json.dumps(records,indent=2)+'\n');(OUT/'boundary-security-transcript.json').write_text(json.dumps(steps,indent=2)+'\n');sql('drop database if exists '+DB+' with(force);',db='postgres')
