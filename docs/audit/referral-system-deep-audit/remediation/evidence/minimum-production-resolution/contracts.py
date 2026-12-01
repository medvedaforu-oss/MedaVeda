from pathlib import Path
import json,sys,subprocess,os,uuid,time,concurrent.futures
OUT=Path(__file__).resolve().parent
src=(OUT/'run.py').read_text();exec(src[:src.index("\nif sys.argv[1]=='reconcile':")].replace("sys.argv[1]","'contracts'"),globals())
rows=[]
def check(name,ok,**data):
 rows.append(dict(name=name,result='PASS' if ok else 'FAIL',**data));save('contract-results.json',rows);print(rows[-1]['result'],name,flush=True);assert ok,rows[-1]
for template in ['ap_ci_ref03_baseline','ap_ci_ref03_candidate']:
 db='ap_ci_minimum_contract_'+uuid.uuid4().hex[:8];sql('create database '+db+' template '+template+';',db='postgres')
 try:
  # Existing executable suites preserve their own documented synthetic settings.
  for name in ['razorpay_compensation_consumer_checks.sql','razorpay_snapshot_retry_checks.sql','billing-settlement-recovery.sql','referral_limits_checks.sql','referral_off_wallet_checks.sql','batch3b_checks.sql']:
   f=ROOT/'supabase/tests'/name
   if not f.exists():check(name,False,reason='suite missing');continue
   query=f.read_text()
   if name=='billing-settlement-recovery.sql':
    # Fixture provenance column is absent by design in the reduced hosted contract.
    query=query.replace(',play_order_lane)',')').replace(",'production')",")")
    (OUT/'billing-settlement-recovery-reduced-fixtures.sql').write_text(query)
   r=sql(query,db,error=True);(OUT/(template+'-'+name+'.log')).write_text(r.stdout+r.stderr);check(template+'-'+name,r.returncode==0 and not re.search(r'(?m)^\s*FAIL\s*\|',r.stdout) and not re.search(r'(?m)^\s*[1-9][0-9]* FAIL',r.stdout),exit=r.returncode)
  # Exact hosted stale null-refund behavior, contrasted with stale lease replacement.
  for attempts in [1,12]:
   pay='pay_expired_'+str(attempts);lease=str(uuid.uuid4())
   sql(f"insert into public.payment_captures(payment_id,razorpay_order_id,amount_paise,status,failure_reason) values('{pay}','order_expired',4900,'compensation_pending','unknown_order');insert into public.payment_compensations(payment_id,amount_paise,reason,refund_request_id,status,worker_lease_id,lease_until,attempts) values('{pay}',4900,'unknown_order','medveda_comp_'||md5('{pay}'),'processing','{lease}',now()-interval '1 second',{attempts});",db)
   r=j(f"select json_build_object('returned',public.finish_razorpay_compensation('{pay}','{lease}',null));",db)
   after=j(f"select json_build_object('status',status,'lease_cleared',worker_lease_id is null,'dispatch',refund_dispatched_at,'delay',round(extract(epoch from next_attempt_at-now()))) from public.payment_compensations where payment_id='{pay}';",db)
   check(template+'-expired-null-finish-'+str(attempts),r['returned'] and after['status']==('parked' if attempts==12 else 'pending') and after['lease_cleared'],actual=after,existing_behavior=True)
   # A replaced lease must remain fenced, including null refund.
   sql(f"update public.payment_compensations set status='processing',worker_lease_id=gen_random_uuid(),lease_until=now()+interval '3 minutes' where payment_id='{pay}';",db)
   check(template+'-replaced-lease-fenced-'+str(attempts),sql(f"select public.finish_razorpay_compensation('{pay}','{lease}',null);",db)=='f')
  # ACL runtime calls: helper owner-only; financial callers only service_role.
  for role in ['anon','authenticated','service_role']:
   r=sql('begin;set local role '+role+";select public.wallet_lock_order_parties('nonexistent');rollback;",db,error=True)
   check(template+'-helper-denied-'+role,r.returncode!=0 and 'permission denied' in r.stderr)
  for role in ['anon','authenticated']:
   for sig in ["public.settle_play_purchase(null,null,null,null,null,null)","public.settle_razorpay_payment(null,null,null,null,null)"]:
    r=sql('begin;set local role '+role+';select '+sig+';rollback;',db,error=True);check(template+'-settlement-denied-'+role+'-'+sig.split('(')[0],r.returncode!=0 and 'permission denied' in r.stderr)
  # Force a real guard timeout in compensation preparation on an existing buyer/order.
  if template.endswith('candidate'):
   uid=str(uuid.uuid4());sql(f"insert into auth.users(id,email) values('{uid}','guard-comp@example.invalid');update public.profiles set course_id='bams' where id='{uid}';",db)
   order=j(f"select public.create_priced_order('{uid}','seed_product',false);",db);oid=order['order_id'];amount=int(float(order['amount'])*100)
   sql(f"update public.orders set razorpay_order_id='order_guard_comp' where id='{oid}';select public.settle_razorpay_payment('evt_guard_comp','order_guard_comp','pay_guard_original',{amount},now());select public.settle_razorpay_payment('evt_guard_add','order_guard_comp','pay_guard_add',{amount},now());",db)
   job=j("select public.claim_razorpay_compensation(now()-interval '1 hour');",db)
   # Earlier synthetic pending retries have future next_attempt_at. Park remaining unrelated probes.
   if job['payment_id']!='pay_guard_add':raise AssertionError(job)
   lease=job['worker_lease_id']
   h=subprocess.Popen(P+['-d',db],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=ENV,text=True)
   h.stdin.write(f"begin;select pg_advisory_xact_lock(hashtextextended('referral-eligibility:{uid}',0));select 'READY';\n");h.stdin.flush()
   while h.stdout.readline().strip()!='READY':pass
   try:
    r=sql(f"begin;set local lock_timeout='100ms';select public.prepare_razorpay_compensation('pay_guard_add','{lease}',true);commit;",db,error=True)
    actual=j("select json_build_object('status',status,'dispatch',refund_dispatched_at) from public.payment_compensations where payment_id='pay_guard_add';",db)
    check('compensation-guard-timeout-rolls-back',r.returncode!=0 and 'lock timeout' in r.stderr and actual==dict(status='processing',dispatch=None),actual=actual)
   finally:h.communicate('commit;\n',timeout=10)
   # A fresh retry proceeds, keeps dispatch idempotent, completes and preserves original entitlement.
   r=j(f"select public.prepare_razorpay_compensation('pay_guard_add','{lease}',true);",db)
   check('compensation-retry-after-wait',r is not None)
   check('compensation-repeat-dispatch-denied',sql(f"select public.prepare_razorpay_compensation('pay_guard_add','{lease}',true) is null;",db)=='t')
   check('compensation-finish-after-wait',sql(f"select public.finish_razorpay_compensation('pay_guard_add','{lease}','rfnd_guard');",db)=='t')
   check('compensation-original-entitlement-preserved',sql(f"select public.razorpay_entitlement_committed('{oid}','pay_guard_original');",db)=='t')
 finally:sql('drop database '+db+' with(force);',db='postgres')
