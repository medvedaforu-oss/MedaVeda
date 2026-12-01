"""Disposable-only candidate experiment. Never a migration or deployment command."""
import pathlib,json,subprocess,uuid,time,concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parents[6];OUT=pathlib.Path(__file__).resolve().parents[1]
meta=json.loads((OUT/'sql/instance.json').read_text());ENV=dict(meta['environment'],PGOPTIONS='-c search_path=public,extensions -c statement_timeout=120000 -c lock_timeout=60000 -c deadlock_timeout=1000')
assert ENV['PGHOST'].startswith('/tmp/medveda-referral-disposable-') and pathlib.Path(ENV['PGHOST']).resolve()==pathlib.Path(ENV['PGHOST'])
DB='ap_ci_ref_lock_probe_'+uuid.uuid4().hex[:8];P=['psql','-XqAtw','-v','ON_ERROR_STOP=1'];steps=[];results=[]
def sql(q,db=None,app='probe'):
 r=subprocess.run(P+['-d',db or DB],input=q,env=dict(ENV,PGAPPNAME=app),text=True,capture_output=True,timeout=180);steps.append(dict(query=q,exit=r.returncode,stdout=r.stdout,stderr=r.stderr));assert r.returncode==0,r.stderr;return r.stdout.strip()
def j(q):return json.loads(sql(q).splitlines()[-1])
def start(q,app,ready=False):
 p=subprocess.Popen(P+['-d',DB],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=dict(ENV,PGAPPNAME=app),text=True)
 p.stdin.write(q+'\n');p.stdin.flush()
 if ready:
  line=p.stdout.readline().strip();assert line=='READY',(app,line)
 else:p.stdin.close();p.stdin=None
 return p
def finish(p,q=None,allow_error=False):
 a,b=p.communicate(q,timeout=180);steps.append(dict(worker_exit=p.returncode,stdout=a,stderr=b));
 if not allow_error:assert p.returncode==0,b
 return dict(exit=p.returncode,stdout=a,stderr=b)
def wait(app,kind='Lock'):
 for _ in range(100):
  if sql(f"select exists(select 1 from pg_stat_activity where datname='{DB}' and application_name='{app}' and wait_event_type='{kind}');")=='t':return
  time.sleep(.03)
 raise AssertionError('no observed '+kind+' wait: '+app)
def user(uid):sql(f"insert into auth.users(id,email) values('{uid}','probe-{uid}@example.invalid');update public.profiles set course_id='bams' where id='{uid}';")
def fixture(provider):
 a='10000000-0000-0000-0000-'+uuid.uuid4().hex[:12];b='f0000000-0000-0000-0000-'+uuid.uuid4().hex[:12];user(a);user(b)
 pid='probe_'+uuid.uuid4().hex[:10];sql(f"insert into public.products(id,title,scope,price,chapter_id,course_id,active,product_type) values('{pid}','Synthetic probe','chapter',99,'seed_c','bams',true,'notes');")
 code=sql(f"select referral_code from public.profiles where id='{a}';")
 if provider=='razorpay':
  o=j(f"select public.create_priced_order('{b}','{pid}',false);");sql(f"update public.orders set razorpay_order_id='order_{o['order_id']}' where id='{o['order_id']}';")
  settle=f"select public.settle_razorpay_payment('evt_{o['order_id']}','order_{o['order_id']}','pay_{o['order_id']}',9900,now());"
 else:
  sql("do $$ declare j record;begin loop select * into j from public.claim_play_price_sync();exit when not found;assert public.finish_play_price_sync(j.price_inr,j.lease_id,j.candidate_sku,'buy');end loop;end $$;")
  o=j(f"select public.create_play_order('{b}','{pid}','production');")
  settle=f"select public.settle_play_purchase('{b}','{o['order_id']}','{pid}','{o['play_sku']}','probe-token-{uuid.uuid4().hex}',now(),'production');"
 apply=f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{b}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;"
 return a,b,o,apply,settle
try:
 sql('create database '+DB+' template '+ENV['PGDATABASE']+';',db='postgres')
 sql("update public.referral_settings set enabled=true,friend_discount_percent=10,friend_discount_max=100,referrer_credit_amount=50,credit_hold_days=7,credit_expiry_days=null,wallet_max_percent=50,require_verified_phone=false,max_referrals_per_user=1000 where id=true;")
 source=(ROOT/'supabase/migrations/20260927130000_batch3b_antifarming.sql').read_text();a=source.index('create or replace function public.apply_referral_code(');b=source.index('$$;',a)+3
 original=source[a:b];candidate=original.replace('  select * into v_caller',"  perform pg_advisory_xact_lock(hashtextextended('wallet:' || v_uid::text, 0));\n\n  select * into v_caller",1)
 (OUT/'ref03-candidate-NOT-APPROVED.sql').write_text(candidate+'\n');sql(candidate)
 for provider in ['razorpay','play']:
  for iteration in range(1,3):
   ref,buyer,o,apply,settle=fixture(provider);oid=o['order_id'];tag=provider+str(iteration)
   cap=start(f"begin;do $$begin perform pg_advisory_xact_lock(hashtextextended('referrer:{ref}',0));end$$;select 'READY';",tag+'cap',True)
   row=start(f"begin;do $$begin perform 1 from public.orders where id='{oid}' for update;end$$;select 'READY';",tag+'row',True)
   attribution=start(apply,tag+'apply');wait(tag+'apply')
   s=start(settle,tag+'S');wait(tag+'S') # no committed referral in party-discovery snapshot
   finish(cap,'commit;\n');ar=finish(attribution);assert '"status": "success"' in ar['stdout']
   wait(tag+'S') # buyer lock obtained, blocked on deliberately held order row
   t=start(settle,tag+'T');wait(tag+'T') # sees referral; holds smaller referrer wallet, waits buyer
   finish(row,'commit;\n')
   sr=finish(s,allow_error=True);tr=finish(t,allow_error=True)
   deadlocks=sum('deadlock detected' in x['stderr'] for x in [sr,tr]);assert deadlocks==1,(sr,tr)
   actual=j(f"select json_build_object('purchases',(select count(*) from public.purchases where order_id='{oid}' and status='success'),'rewards',(select count(*) from public.wallet_ledger where order_id='{oid}' and source='referral_reward'),'first_order_recorded',(select first_order_id='{oid}' from public.referrals where referred_id='{buyer}')); ")
   results.append(dict(scenario_id='CANDIDATE-STALE-PARTIES-'+tag,deadlocks=deadlocks,actual=actual,result='CONFIRMED_UNSAFE_CANDIDATE',S=sr,T=tr));print('CONFIRMED candidate deadlock',provider,iteration,flush=True)
finally:
 (OUT/'ref03-lock-order-probe-results.json').write_text(json.dumps(results,indent=2)+'\n');(OUT/'ref03-lock-order-probe-transcript.json').write_text(json.dumps(steps,indent=2)+'\n')
 sql('drop database if exists '+DB+' with(force);',db='postgres')
