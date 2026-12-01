"""Actual concurrent SQL settlement on a disposable synthetic database; no Google calls."""
import concurrent.futures
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import uuid

template = os.environ['TEMPLATE_DB']
assert re.fullmatch(r'ap_ci_[A-Za-z0-9_]+', template), 'disposable template name required'
# Use the same real-socket and sanitized libpq environment as the prepared-only
# runner. PGHOSTADDR/PGSERVICE must not redirect a direct concurrency invocation.
spec = importlib.util.spec_from_file_location('play_runner', Path(__file__).with_name('run-play-lane-checks.py'))
play_runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(play_runner)
local_env = play_runner.local_environment(os.environ.get('PGHOST', ''), template,
    int(os.environ.get('PGPORT', '5432')), os.environ.get('PGUSER', 'postgres'))
database = 'ap_play_race_' + uuid.uuid4().hex[:12]
owner = '5eed0000-0000-0000-0000-00000000000b'
other = '22222222-2222-4222-8222-222222222222'


def sql(query, db=database, failure=False):
    result = subprocess.run(['psql', '-XqAt', '-w', '-v', 'ON_ERROR_STOP=1',
                            '-v', 'VERBOSITY=sqlstate', '-v', 'SHOW_CONTEXT=never', '-d', db],
                            input="set statement_timeout='10s';\n" + query, text=True,
                            capture_output=True, timeout=15, env=local_env)
    if failure:
        assert result.returncode != 0, 'expected secure rejection'
        return
    # Do not print provider tokens or whole SQL/exception payloads.
    assert result.returncode == 0, 'synthetic SQL operation failed; exit ' + str(result.returncode)
    return result.stdout.strip()


def order(user=owner):
    result = json.loads(sql(f"select public.create_play_order('{user}','seed_product','production');"))
    assert result['ok'], result.get('code')
    return result['order_id'], result['play_sku']


def settle(order_id, sku, token, user=owner, failure=False, lane='production'):
    return sql(f"select public.settle_play_purchase('{user}','{order_id}','seed_product',"
               f"'{sku}','{token}',now(),'{lane}');", failure=failure)


try:
    sql('create database ' + database + ' template ' + template, 'postgres')
    sql("insert into auth.users(id,email) values('" + other + "','play-race@example.invalid');"
        "do $$ declare j record; begin select * into j from public.claim_play_price_sync();"
        "assert public.finish_play_price_sync(49,j.lease_id,j.candidate_sku,'buy');end $$;")
    first, sku = order()
    second, _ = order()
    foreign, _ = order(other)
    token = secrets.token_hex(2048)  # Synthetic opaque maximum-length receipt; never logged.
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        replies = list(executor.map(lambda _: json.loads(settle(first, sku, token)), range(8)))
    assert sum(not r['already_settled'] for r in replies) == 1
    assert all(r['ok'] and not r['duplicate'] for r in replies)
    assert sql(f"select count(*) from public.payments where order_id='{first}'") == '1'
    assert sql(f"select count(*) from public.purchases where order_id='{first}' and status='success'") == '1'
    sql(f"select public.record_play_void_tokens(array['{token}','{token}']);")
    assert sql(f"select count(*) from public.play_void_tokens where purchase_token='{token}'") == '1'
    print('PASS 4096-character opaque token settlement and void-token deduplication without btree tuple overflow')
    settle(foreign, sku, token, other, failure=True)
    assert sql(f"select count(*) from public.purchases where order_id='{foreign}'") == '0'
    duplicate_token = 'synthetic-duplicate-charge-12345'
    for _ in range(2):
        assert json.loads(settle(second, sku, duplicate_token))['duplicate'] is True
    assert sql(f"select public.play_entitlement_committed('{second}','{duplicate_token}')") == 'f'
    assert sql(f"select public.play_duplicate_recorded('{second}','{duplicate_token}')") == 't'
    print('PASS eight concurrent Play settlements: one payment/grant; retries succeed; cross-user token reuse denied; duplicate charge never proves entitlement')

    # Force a failure after payment insertion, before the entitlement is recorded.
    sql("create function public.synthetic_entitlement_failure() returns trigger language plpgsql as $$"
        "begin raise exception 'synthetic persistence failure';end $$;"
        "create trigger synthetic_entitlement_failure before insert on public.purchases "
        "for each row execute function public.synthetic_entitlement_failure();")
    retry_token = 'synthetic-entitlement-retry-12345'
    settle(foreign, sku, retry_token, other, failure=True)
    assert sql(f"select count(*) from public.payments where order_id='{foreign}'") == '0'
    assert sql(f"select status from public.orders where id='{foreign}'") == 'created'
    sql('drop trigger synthetic_entitlement_failure on public.purchases;')
    assert json.loads(settle(foreign, sku, retry_token, other))['ok']
    assert sql(f"select public.play_entitlement_committed('{foreign}','{retry_token}')") == 't'
    print('PASS entitlement persistence failure rolls back payment/order atomically; original token retry delivers exactly one durable entitlement')

    # Same order and token raced by correct and forged lanes. The locked lane
    # guard must run before the paid replay path on every independent session.
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        replies = list(executor.map(lambda lane: (lane, json.loads(
            settle(first, sku, token, lane=lane))), ['production', 'standalone_test'] * 4))
    assert all(r.get('already_settled') is True if lane == 'production'
               else r.get('code') == 'play_order_lane_mismatch' for lane, r in replies)
    assert sql(f"select count(*) from public.payments where order_id='{first}'") == '1'
    assert sql(f"select count(*) from public.purchases where order_id='{first}'") == '1'
    sql("insert into public.orders select (jsonb_populate_record(null::public.orders,"
        "to_jsonb(o)||jsonb_build_object('id','race_isolated_test','status','created',"
        "'purchase_token',null,'play_order_lane','standalone_test'))).* "
        f"from public.orders o where id='{first}';")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        replies = list(executor.map(lambda _: json.loads(settle(
            'race_isolated_test', sku, 'synthetic-isolation-race-token', lane='standalone_test')), range(8)))
    assert all(r.get('code') == 'standalone_test_isolation_hold' for r in replies)
    assert sql("select count(*) from public.payments where order_id='race_isolated_test'") == '0'
    assert sql("select count(*) from public.purchases where order_id='race_isolated_test'") == '0'
    assert sql("select count(*) from public.wallet_ledger where order_id='race_isolated_test'") == '0'
    print('PASS concurrent cross-lane paid replays deny; eight test callbacks create no payment, entitlement or wallet credit')
finally:
    sql('drop database if exists ' + database + ' with (force)', 'postgres')
