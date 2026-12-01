"""Synthetic REF-03 experiments. No inherited connection settings or network targets."""
import concurrent.futures as cf
import json
import os
from pathlib import Path
import subprocess
import time
import uuid

ROOT = Path('/home/ganeshp8545/AyurPulse')
OUT = Path(__file__).resolve().parent
META = json.loads((OUT / 'instance.json').read_text())
ENV = dict(META['environment'], PGOPTIONS='-c search_path=public,extensions -c statement_timeout=20000 -c lock_timeout=12000 -c deadlock_timeout=200')
assert META['prepared'] and META['identity']['listen'] == '' and META['identity']['addr'] is None
assert Path(ENV['PGHOST']).resolve() == Path(ENV['PGHOST']) and ENV['PGHOST'].startswith('/tmp/medveda-ref03-final-')
DB = 'ap_ci_ref03_probe_' + uuid.uuid4().hex[:8]
P = ['/usr/lib/postgresql/17/bin/psql', '-XqAtw', '-v', 'ON_ERROR_STOP=1']
STEPS, RESULTS, CHILDREN = [], [], []

def sql(q, db=None, app='controller', error=False):
    r = subprocess.run(P + ['-d', db or DB], input=q, env=dict(ENV, PGAPPNAME=app), text=True, capture_output=True, timeout=35)
    STEPS.append(dict(query=q, app=app, exit=r.returncode, stdout=r.stdout, stderr=r.stderr))
    if not error:
        assert r.returncode == 0, r.stderr
        return r.stdout.strip()
    return dict(exit=r.returncode, stdout=r.stdout, stderr=r.stderr)

def j(q):
    return json.loads(sql(q).splitlines()[-1])

def start(q, app, ready=False):
    p = subprocess.Popen(P + ['-d', DB], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(ENV, PGAPPNAME=app), text=True)
    CHILDREN.append(p)
    STEPS.append(dict(start=q, app=app))
    p.stdin.write(q + '\n'); p.stdin.flush()
    if ready:
        assert p.stdout.readline().strip() == 'READY', app
    else:
        p.stdin.close(); p.stdin = None
    return p

def finish(p, q=None, error=False):
    a, b = p.communicate(q, timeout=35)
    r = dict(exit=p.returncode, stdout=a, stderr=b)
    STEPS.append(dict(worker=r))
    if not error:
        assert p.returncode == 0, b
    return r

def waiting(app):
    for _ in range(150):
        row = j(f"select json_build_object('pid',pid,'event',wait_event,'blockers',pg_blocking_pids(pid)) from pg_stat_activity where datname='{DB}' and application_name='{app}' and wait_event_type='Lock';") if sql(f"select exists(select 1 from pg_stat_activity where datname='{DB}' and application_name='{app}' and wait_event_type='Lock');") == 't' else None
        if row:
            STEPS.append(dict(observed_wait=app, details=row))
            return row
        time.sleep(.02)
    raise AssertionError('Expected database lock wait: ' + app)

def hold(q, app):
    return start('begin;do $$begin ' + q + " end$$;select 'READY';", app, True)

def lock(kind, uid):
    return f"perform pg_advisory_xact_lock(hashtextextended('{kind}:{uid}',0));"

def user(uid):
    sql(f"insert into auth.users(id,email) values('{uid}','ref03-{uid}@example.invalid');update public.profiles set course_id='bams' where id='{uid}';")

def fixture(provider, buyer=None):
    ref = '10000000-0000-0000-0000-' + uuid.uuid4().hex[:12]
    buyer = buyer or 'f0000000-0000-0000-0000-' + uuid.uuid4().hex[:12]
    user(ref)
    if sql(f"select exists(select 1 from public.profiles where id='{buyer}');") == 'f': user(buyer)
    pid = 'ref03_' + uuid.uuid4().hex[:12]
    sql(f"insert into public.products(id,title,scope,price,chapter_id,course_id,active,product_type) values('{pid}','Synthetic REF03','chapter',99,'seed_c','bams',true,'notes');")
    code = sql(f"select referral_code from public.profiles where id='{ref}';")
    if provider == 'razorpay':
        o = j(f"select public.create_priced_order('{buyer}','{pid}',false);")
        assert o['ok'], o
        sql(f"update public.orders set razorpay_order_id='order_{o['order_id']}' where id='{o['order_id']}';")
        settle = f"select public.settle_razorpay_payment('evt_{o['order_id']}','order_{o['order_id']}','pay_{o['order_id']}',9900,now());"
    else:
        sql("do $$declare j record;begin loop select * into j from public.claim_play_price_sync();exit when not found;assert public.finish_play_price_sync(j.price_inr,j.lease_id,j.candidate_sku,'buy');end loop;end$$;")
        o = j(f"select public.create_play_order('{buyer}','{pid}','production');")
        assert o['ok'], o
        settle = f"select public.settle_play_purchase('{buyer}','{o['order_id']}','{pid}','{o['play_sku']}','ref03-token-{uuid.uuid4().hex}',now(),'production');"
    apply = f"begin;select set_config('request.jwt.claims','{{\"sub\":\"{buyer}\",\"role\":\"authenticated\"}}',true);select public.apply_referral_code('{code}');commit;"
    return dict(ref=ref, buyer=buyer, oid=o['order_id'], apply=apply, settle=settle, provider=provider)

def facts(f):
    return j(f"select json_build_object('purchases',(select count(*) from public.purchases where order_id='{f['oid']}' and status='success'),'payments',(select count(*) from public.payments where order_id='{f['oid']}'),'rewards',(select count(*) from public.wallet_ledger where order_id='{f['oid']}' and source='referral_reward'),'referrals',(select count(*) from public.referrals where referred_id='{f['buyer']}'),'first_order',coalesce((select first_order_id='{f['oid']}' from public.referrals where referred_id='{f['buyer']}'),false),'discount',(select referral_discount from public.orders where id='{f['oid']}'));")

def record(name, ok, **data):
    row = dict(scenario_id=name, result='PASS' if ok else 'FAIL', **data)
    RESULTS.append(row)
    (OUT / 'probe-results.json').write_text(json.dumps(RESULTS, indent=2)+'\n')
    print(row['result'], name, flush=True)
    assert ok, row

ORIGINAL = (OUT/'original-apply.sql').read_text()
HELPER = (OUT/'original-helper.sql').read_text()
PROPOSAL = (OUT/'proposal-NOT-APPROVED.sql').read_text()

def install(candidate):
    sql(ORIGINAL); sql(HELPER)
    if candidate == 'buyer_only':
        sql(ORIGINAL.replace('  select * into v_caller', "  perform pg_advisory_xact_lock(hashtextextended('wallet:' || v_uid::text, 0));\n  select * into v_caller", 1))
    elif candidate == 'sorted_attribution':
        sql(ORIGINAL.replace("  if exists (select 1 from public.referrals", "  perform pg_advisory_xact_lock(hashtextextended('wallet:' || x.uid::text, 0)) from (select v_uid uid union select v_referrer.id) x order by x.uid;\n  if exists (select 1 from public.referrals", 1))
    elif candidate == 'guard':
        sql(PROPOSAL)

def stale_parties(candidate, provider, iteration):
    sql('update public.referral_settings set max_referrals_per_user=1000 where id=true;')
    f = fixture(provider); tag = f'{candidate}_{provider}_{iteration}'
    row = hold(f"perform 1 from public.orders where id='{f['oid']}' for update;", tag+'row')
    if candidate == 'original':
        barrier = hold(lock('wallet', f['buyer']), tag+'wallet')
        s = start(f['settle'], tag+'S'); waiting(tag+'S')
        # Original attribution does not acquire any Wallet lock. It can commit
        # while settlement's participant cursor is waiting on the buyer.
        ar = sql(f['apply']); assert '"status": "success"' in ar
        finish(barrier, 'commit;\n'); waiting(tag+'S')
    else:
        cap = hold(lock('referrer', f['ref']), tag+'cap')
        a = start(f['apply'], tag+'A'); waiting(tag+'A')
        s = start(f['settle'], tag+'S'); waiting(tag+'S')
        finish(cap, 'commit;\n'); ar = finish(a)['stdout']; assert '"status": "success"' in ar
        waiting(tag+'S')
    t = start(f['settle'], tag+'T'); waiting(tag+'T')
    finish(row, 'commit;\n')
    sr, tr = finish(s, error=True), finish(t, error=True)
    deadlocks = sum('deadlock detected' in r['stderr'] for r in [sr, tr])
    actual = facts(f)
    record(f'{tag}-negative-control', deadlocks == 1 and actual['purchases'] == 1 and actual['rewards'] == 1, candidate=candidate, provider=provider, deadlocks=deadlocks, actual=actual, S=sr, T=tr)

def race(candidate, provider, barrier_kind, iteration, order='attribution_first'):
    f = fixture(provider); tag=f'{candidate}_{provider}_{barrier_kind}_{order}_{iteration}'
    if order == 'settlement_first':
        row = hold(f"perform 1 from public.orders where id='{f['oid']}' for update;", tag+'row')
        s = start(f['settle'], tag+'S'); waiting(tag+'S')
        a = start(f['apply'], tag+'A'); waiting(tag+'A')
        finish(row, 'commit;\n'); finish(s); ar = finish(a)['stdout']
        actual = facts(f)
        ok = '"status": "already_purchased"' in ar and actual['referrals'] == 0 and actual['rewards'] == 0 and actual['purchases'] == 1
    else:
        capped = barrier_kind == 'cap'
        sql('update public.referral_settings set max_referrals_per_user='+('1000' if capped else 'null')+' where id=true;')
        barrier = hold(lock('referrer', f['ref']), tag+'cap') if capped else start("begin;lock table public.referrals in share mode;select 'READY';", tag+'table', True)
        a = start(f['apply'], tag+'A'); waiting(tag+'A')
        if candidate == 'original':
            sql(f['settle'])
            finish(barrier, 'commit;\n'); ar=finish(a)['stdout']; actual=facts(f)
            ok = '"status": "success"' in ar and actual['purchases']==1 and actual['referrals']==1 and actual['rewards']==0 and not actual['first_order']
        else:
            s = start(f['settle'], tag+'S'); w=waiting(tag+'S')
            assert w['event']=='advisory', w
            # The blocked settlement must own no Wallet locks: the guard is first.
            wallet_keys=sql(f"select count(*) from pg_locks where pid={w['pid']} and locktype='advisory' and granted;")
            assert wallet_keys == '0', wallet_keys
            finish(barrier, 'commit;\n'); ar=finish(a)['stdout']; finish(s); actual=facts(f)
            ok = '"status": "success"' in ar and actual['purchases']==1 and actual['referrals']==1 and actual['rewards']==1 and actual['first_order'] and actual['discount']==0
    record(tag, ok, candidate=candidate, provider=provider, order=order, actual=actual, rpc_output=ar)

def guard_stale_prevention(provider, iteration):
    f=fixture(provider);tag=f'guard_stale_prevention_{provider}_{iteration}'
    row=hold(f"perform 1 from public.orders where id='{f['oid']}' for update;",tag+'row')
    cap=hold(lock('referrer',f['ref']),tag+'cap')
    a=start(f['apply'],tag+'A');waiting(tag+'A')
    s=start(f['settle'],tag+'S');waiting(tag+'S')
    finish(cap,'commit;\n');finish(a);waiting(tag+'S')
    t=start(f['settle'],tag+'T');waiting(tag+'T')
    finish(row,'commit;\n');sr=finish(s);tr=finish(t);actual=facts(f)
    record(tag,actual['purchases']==1 and actual['rewards']==1 and actual['first_order'],actual=actual,S=sr,T=tr,deadlocks=0)

def duplicate_and_mixed(provider, iteration):
    f=fixture(provider);sql(f['apply'])
    with cf.ThreadPoolExecutor(max_workers=8) as ex: list(ex.map(lambda _:sql(f['settle']),range(8)))
    actual=facts(f)
    record(f'guard_duplicate_{provider}_{iteration}',actual['purchases']==1 and actual['payments']==1 and actual['rewards']==1,actual=actual,callbacks=8)
    other='play' if provider=='razorpay' else 'razorpay'
    f=fixture(provider);g=fixture(other,buyer=f['buyer']);sql(f['apply'])
    with cf.ThreadPoolExecutor(max_workers=2) as ex: list(ex.map(lambda q:sql(q),[f['settle'],g['settle']]))
    actual=j(f"select json_build_object('purchases',(select count(*) from public.purchases where user_id='{f['buyer']}' and status='success'),'rewards',(select count(*) from public.wallet_ledger where referral_id=(select id from public.referrals where referred_id='{f['buyer']}') and source='referral_reward'));")
    record(f'guard_mixed_{provider}_{iteration}',actual==dict(purchases=2,rewards=1),actual=actual)

def rollback_timeout_independence(provider):
    f=fixture(provider)
    sql(f['apply'].replace('commit;','rollback;'))
    assert facts(f)['referrals']==0
    sql(f['apply'])
    sql('begin;'+f['settle']+'rollback;')
    actual=facts(f)
    record(f'guard_rollback_{provider}',actual['purchases']==0 and actual['payments']==0 and actual['rewards']==0 and not actual['first_order'],actual=actual)
    holder=hold(lock('referral-eligibility',f['buyer']),'timeout_holder')
    r=sql("begin;set local lock_timeout='100ms';"+f['settle']+'commit;',error=True)
    record(f'guard_settlement_timeout_{provider}',r['exit']!=0 and 'lock timeout' in r['stderr'] and facts(f)['purchases']==0,worker=r,actual=facts(f))
    # Disjoint buyer and referrer proceed while the first buyer's guard is held.
    g=fixture(provider)
    sql("set statement_timeout='2s';"+g['apply']);sql("set statement_timeout='2s';"+g['settle'])
    record(f'guard_unrelated_independence_{provider}',facts(g)['purchases']==1 and facts(g)['rewards']==1,actual=facts(g))
    finish(holder,'commit;\n');sql(f['settle'])
    g=fixture(provider);holder=hold(lock('referral-eligibility',g['buyer']),'apply_timeout_holder')
    r=sql(g['apply'].replace('begin;',"begin;set local lock_timeout='100ms';"),error=True)
    record(f'guard_attribution_timeout_{provider}',r['exit']!=0 and 'lock timeout' in r['stderr'] and facts(g)['referrals']==0,worker=r)
    finish(holder,'commit;\n')

try:
    sql('create database '+DB+' template '+ENV['PGDATABASE']+';',db='postgres')
    sql("update public.referral_settings set enabled=true,friend_discount_percent=10,friend_discount_max=100,referrer_credit_amount=50,credit_hold_days=7,credit_expiry_days=null,wallet_max_percent=50,require_verified_phone=false,max_referrals_per_user=1000 where id=true;")
    for provider in ['razorpay','play']:
        install('original')
        for barrier_kind in ['cap','table']:
            for i in range(1,3):race('original',provider,barrier_kind,i)
        for candidate in ['original','buyer_only','sorted_attribution']:
            install(candidate)
            for i in range(1,3):stale_parties(candidate,provider,i)
    install('guard')
    for provider in ['razorpay','play']:
        for i in range(1,11):
            for barrier_kind in ['cap','table']:race('guard',provider,barrier_kind,i)
            race('guard',provider,'row',i,'settlement_first')
            sql('update public.referral_settings set max_referrals_per_user=1000 where id=true;')
            guard_stale_prevention(provider,i)
            duplicate_and_mixed(provider,i)
        rollback_timeout_independence(provider)
    sql('create database ap_ci_ref03_candidate template '+ENV['PGDATABASE']+';',db='postgres')
    sql(PROPOSAL,db='ap_ci_ref03_candidate')
    record('guard_candidate_template_ready',True,template='ap_ci_ref03_candidate')
finally:
    for p in CHILDREN:
        if p.poll() is None: p.kill(); p.communicate()
    (OUT/'probe-transcript.json').write_text(json.dumps(STEPS,indent=2)+'\n')
    sql('drop database if exists '+DB+' with(force);',db='postgres')
