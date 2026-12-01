"""Real local worker lease/fence regressions; synthetic clone, no provider calls."""
import concurrent.futures
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import uuid

spec = importlib.util.spec_from_file_location('play_runner', Path(__file__).with_name('run-play-lane-checks.py'))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
template = os.environ['TEMPLATE_DB']
assert re.fullmatch(r'ap_ci_[A-Za-z0-9_]+', template), 'disposable template required'
env = runner.local_environment(os.environ.get('PGHOST', ''), template,
                               int(os.environ.get('PGPORT', '5432')), os.environ.get('PGUSER', 'postgres'))
database = 'ap_ci_worker_race_' + uuid.uuid4().hex[:12]
checks = 0
failures = []


def sql(query, db=database):
    result = subprocess.run(['psql', '-XqAt', '-w', '-v', 'ON_ERROR_STOP=1',
                             '-v', 'VERBOSITY=sqlstate', '-v', 'SHOW_CONTEXT=never', '-d', db],
                            input=query, capture_output=True, text=True, env=env, timeout=20)
    assert result.returncode == 0, 'synthetic SQL failed: exit ' + str(result.returncode) + ' SQLSTATE ' + ','.join(re.findall(r'ERROR:\s+([A-Z0-9]{5})', result.stderr))
    return result.stdout.strip()


def check(condition, message):
    global checks
    checks += 1
    assert condition, message


def race(query):
    barrier = threading.Barrier(8)
    def one(_):
        barrier.wait(timeout=10)
        # Hold the claimed row lock while other independent sessions arrive.
        return sql('begin; ' + query + '; select pg_sleep(0.15); commit;').strip()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(one, range(8)))


def scenario(name, fn):
    try:
        fn()
        print('PASS ' + name, flush=True)
    except Exception as error:
        failures.append(name)
        print('FAIL ' + name + ': ' + str(error), flush=True)


def payment_jobs():
    sql("insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,provider,status,play_sku,purchase_token,play_consumption_status,play_order_lane) "
        "values('worker_race','5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,'play','paid','synthetic_sku','synthetic-worker-race-token','pending','production');"
        "select public.enqueue_play_payment_jobs(); select public.enqueue_play_payment_jobs();")
    check(sql("select count(*) from public.play_payment_jobs where order_id='worker_race'") == '2', 'duplicate enqueue')
    replies = race("select coalesce(jsonb_agg(to_jsonb(j)),'[]'::jsonb) from public.claim_play_payment_jobs('consume',1) j")
    claims = [j for reply in replies for j in json.loads(reply)]
    check(len(claims) == 1, 'concurrent job claim duplicated')
    old = claims[0]['lease_id']
    sql("update public.play_payment_jobs set lease_until=now()-interval '1 second' where kind='consume';")
    check(sql(f"select public.finish_play_payment_job('consume','worker_race','{old}',true)") == 'lease_lost', 'expired job finished')
    new = json.loads(sql("select to_jsonb(j) from public.claim_play_payment_jobs('consume',1) j"))['lease_id']
    check(new != old, 'lease was not replaced')
    check(sql(f"select public.finish_play_payment_job('consume','worker_race','{old}',true)") == 'lease_lost', 'old lease finished after replacement')
    check(sql(f"select public.finish_play_payment_job('consume','worker_race','{new}',false,'synthetic timeout')") == 'pending', 'retry state')
    check(sql("select next_attempt_at>now() and attempts=2 and last_error='synthetic timeout' from public.play_payment_jobs where kind='consume'") == 't', 'backoff/visibility missing')
    check(sql("select count(*) from public.claim_play_payment_jobs('consume',1)") == '0', 'backoff bypassed')
    # Crash on the last allowed attempt: no finish RPC ever arrived.
    sql("update public.play_payment_jobs set status='leased',attempts=12,lease_id=gen_random_uuid(),lease_until=now()-interval '1 second',next_attempt_at=now() where kind='consume'")
    check(sql("select count(*) from public.claim_play_payment_jobs('consume',1)") == '0', 'crashed job exceeded retry limit')
    check(sql("select status='parked' and attempts=12 and lease_id is null and last_error is not null from public.play_payment_jobs where kind='consume'") == 't', 'exhausted job invisible')
    check(sql('select parked_count from public.play_recovery_metrics') == '1', 'parked metric missing')
    sql('select public.enqueue_play_payment_jobs()')
    check(sql("select status from public.play_payment_jobs where kind='consume'") == 'parked', 'enqueue silently reset parked job')


def catalog_jobs():
    replies = race("select coalesce(jsonb_agg(to_jsonb(j)),'[]'::jsonb) from public.claim_play_price_sync() j")
    claims = [j for reply in replies for j in json.loads(reply)]
    check(len(claims) == 1, 'concurrent catalog claim duplicated')
    job = claims[0]
    sql("update public.play_price_sync set lease_until=now()-interval '1 second' where price_inr=49")
    check(sql(f"select public.finish_play_price_sync(49,'{job['lease_id']}','{job['candidate_sku']}','buy')") == 'f', 'expired catalog lease activated tier')
    new = json.loads(sql('select to_jsonb(j) from public.claim_play_price_sync() j'))
    check(new['lease_id'] != job['lease_id'] and new['candidate_sku'] == job['candidate_sku'], 'reclaim lost candidate identity')
    sql("update public.play_price_sync set attempts=12,lease_until=now()-interval '1 second' where price_inr=49")
    check(sql('select count(*) from public.claim_play_price_sync()') == '0', 'crashed catalog job exceeded retry limit')
    check(sql("select status='failed' and attempts=12 and lease_id is null and last_error is not null from public.play_price_sync where price_inr=49") == 't', 'catalog failure invisible')
    check(sql("select count(*) from public.play_price_sync_logs where price_inr=49 and event='failed'") == '1', 'catalog failure not recorded exactly once')
    sql("insert into public.admins(id,email) values('5eed0000-0000-0000-0000-00000000000b','worker-admin@example.invalid')")
    reply = sql("begin; set local role authenticated; set local request.jwt.claims='{\"sub\":\"5eed0000-0000-0000-0000-00000000000b\",\"role\":\"authenticated\",\"aal\":\"aal2\"}'; select public.retry_play_price_sync(49); commit")
    check(reply == 't', 'explicit admin retry denied')
    check(sql('select attempts from public.play_price_sync where price_inr=49') == '0', 'admin retry did not reset retry budget')
    current = json.loads(sql('select to_jsonb(j) from public.claim_play_price_sync() j'))
    check(current['candidate_sku'] == job['candidate_sku'], 'admin retry rotated SKU')
    check(sql(f"select public.finish_play_price_sync(49,'{current['lease_id']}','{current['candidate_sku']}','buy')") == 't', 'retried catalog could not finish')
    sql("update public.play_price_sync set last_synced_at=now()-interval '25 hours',attempts=12 where price_inr=49")
    check(sql('select public.requeue_stale_play_price_sync()') == '1', 'fresh verification cycle not queued')
    check(sql('select attempts from public.play_price_sync where price_inr=49') == '0', 'fresh cycle inherited exhausted budget')


def void_cursor():
    replies = race('select public.claim_play_recovery_cursor()')
    claims = [json.loads(reply) for reply in replies if json.loads(reply)['ok']]
    check(len(claims) == 1, 'concurrent cursor claim duplicated')
    old = claims[0]['lease_id']
    before = sql('select jsonb_build_array(start_time_ms,end_time_ms,next_page_token) from public.play_recovery_cursor')
    sql("update public.play_recovery_cursor set lease_until=now()-interval '1 second'")
    check(sql(f"select public.finish_play_recovery_cursor('{old}',true,'synthetic-page')") == 'lease_lost', 'expired cursor advanced')
    new = json.loads(sql('select public.claim_play_recovery_cursor()'))['lease_id']
    check(sql(f"select public.finish_play_recovery_cursor('{new}',false,null,'synthetic timeout')") == 'retry', 'cursor did not retry')
    check(before == sql('select jsonb_build_array(start_time_ms,end_time_ms,next_page_token) from public.play_recovery_cursor'), 'failed page advanced cursor')
    check(json.loads(sql('select public.claim_play_recovery_cursor()'))['ok'] is False, 'cursor backoff bypassed')


def compensation():
    sql("select public.record_payment_capture('pay_worker_expiry','order_synthetic_unknown',4900,now());"
        "update public.payment_captures set status='compensation_pending',failure_reason='unknown_order' where payment_id='pay_worker_expiry';"
        "insert into public.payment_compensations(payment_id,amount_paise,reason,refund_request_id) values('pay_worker_expiry',4900,'unknown_order','medveda_comp_'||md5('pay_worker_expiry'))")
    replies = race("select public.claim_razorpay_compensation(now()-interval '1 day')")
    claims = [json.loads(reply) for reply in replies if reply and reply != 'null']
    check(len(claims) == 1, 'concurrent compensation claim duplicated')
    old = claims[0]['worker_lease_id']
    sql("update public.payment_compensations set lease_until=now()-interval '1 second' where payment_id='pay_worker_expiry'")
    check(sql(f"select public.finish_razorpay_compensation('pay_worker_expiry','{old}',null)") == 'f', 'expired compensation lease changed queue')
    new = json.loads(sql("select public.claim_razorpay_compensation(now()-interval '1 day')"))['worker_lease_id']
    replies = race(f"select public.prepare_razorpay_compensation('pay_worker_expiry','{new}',true)")
    check(sum(bool(reply and reply != 'null') for reply in replies) == 1, 'refund dispatch fence duplicated')
    check(sql(f"select public.finish_razorpay_compensation('pay_worker_expiry','{old}',null)") == 'f', 'stale compensation lease changed queue')
    sql("update public.payment_compensations set lease_until=now()-interval '1 second' where payment_id='pay_worker_expiry'")
    newer = json.loads(sql("select public.claim_razorpay_compensation(now()-interval '1 day')"))['worker_lease_id']
    check(sql(f"select public.prepare_razorpay_compensation('pay_worker_expiry','{newer}',true)") == '', 'lease replacement reset durable dispatch fence')
    check(sql(f"select public.finish_razorpay_compensation('pay_worker_expiry','{newer}',null)") == 't', 'current lease retry failed')
    check(sql("select refund_dispatched_at is not null and next_attempt_at>now() from public.payment_compensations where payment_id='pay_worker_expiry'") == 't', 'retry lost fence or backoff')
    check(sql("select count(*) from public.purchases where order_id='order_synthetic_unknown'") == '0', 'compensation granted access')
    sql("update public.payment_compensations set status='processing',attempts=12,lease_until=now()-interval '1 second' where payment_id='pay_worker_expiry'")
    check(sql("select public.claim_razorpay_compensation(now()-interval '1 day')") == '', 'exhausted compensation reclaimed')
    check(sql("select status='parked' and refund_dispatched_at is not null from public.payment_compensations where payment_id='pay_worker_expiry'") == 't', 'exhausted compensation lost visibility or fence')


try:
    sql('create database ' + database + ' template ' + template, 'postgres')
    scenario('payment job parallel claims, lease fencing, crash limit and metrics', payment_jobs)
    scenario('catalog parallel claims, candidate retention, crash limit and failure log', catalog_jobs)
    scenario('void cursor parallel claims, expiry, retry and no advancement', void_cursor)
    scenario('compensation parallel claims, lease expiry and durable single-dispatch fence', compensation)
finally:
    sql('drop database if exists ' + database + ' with (force)', 'postgres')
print(json.dumps({'checks_executed': checks, 'scenario_failures': failures, 'sessions_per_race': 8}))
raise SystemExit(bool(failures))
