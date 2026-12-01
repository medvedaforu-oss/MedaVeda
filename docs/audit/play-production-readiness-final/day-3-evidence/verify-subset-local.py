"""Day 3 only: fresh /tmp Unix socket, actual 94 predecessor migrations + four.
Platform auth/storage/cron stand-ins only; no financial function stubs, no network.
No full-chain test runner, hosted operation, or scheduler setup file is executed.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
PG = Path('/usr/lib/postgresql/17/bin')
SELECTED = ['20261126190000_private_purchase_history.sql',
            '20261127130000_purchase_content_destinations.sql',
            '20261126190200_play_token_digest_indexes.sql',
            '20261127090000_play_order_lane_isolation.sql']
work = Path(tempfile.mkdtemp(prefix='medveda-day3-subset-'))
os.chmod(work, 0o700)
(work / 'socket').mkdir(mode=0o700)
env = {k: os.environ[k] for k in ['PATH', 'LANG'] if k in os.environ}
env.update(PGHOST=str(work/'socket'), PGPORT='55473', PGUSER='postgres',
           PGPASSFILE='/dev/null', PGCONNECT_TIMEOUT='2',
           PGOPTIONS='-c search_path=public,extensions -c lock_timeout=1000 -c statement_timeout=120000')
p = [str(PG/'psql'), '-XqAtw', '-v', 'ON_ERROR_STOP=1']
records = []


def run(label, args, sql=None, expect=0):
    t = time.monotonic()
    r = subprocess.run([str(x) for x in args], input=sql, env=env, cwd=ROOT,
                       text=True, capture_output=True, timeout=180)
    (OUT/(label+'.log')).write_text(r.stdout+r.stderr)
    records.append(dict(label=label, exit=r.returncode, expected_exit=expect,
                        seconds=round(time.monotonic()-t, 3)))
    (OUT/'local-commands.json').write_text(json.dumps(records, indent=2)+'\n')
    if r.returncode != expect:
        raise RuntimeError(label+': '+r.stderr[-2000:])
    return r.stdout


def sql(label, text, db='ap_ci_day3_subset'):
    return run(label, p+['-d', db], text)


def blocked_migration(name):
    # Hold a normal writer lock; execute the unchanged file in another session.
    holder = subprocess.Popen(p+['-d', 'ap_ci_day3_subset'], env=env, cwd=ROOT,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True)
    holder.stdin.write("begin; lock public.orders in row exclusive mode; select 'held';\n")
    holder.stdin.flush()
    assert holder.stdout.readline().strip() == 'held'
    try:
        run('expected-lock-timeout-'+name, p+['-d', 'ap_ci_day3_subset', '-f',
            ROOT/'supabase/migrations'/name], expect=3)
        assert 'lock timeout' in (OUT/('expected-lock-timeout-'+name+'.log')).read_text()
    finally:
        holder.communicate('rollback;\n', timeout=10)
        assert holder.returncode == 0


started = False
success = False
try:
    run('initdb', [PG/'initdb', '-D', work/'data', '-U', 'postgres',
                  '--auth-local=trust', '--auth-host=reject', '--no-instructions'])
    with (work/'data/postgresql.conf').open('a') as f:
        f.write("\nlisten_addresses=''\nunix_socket_directories='"+str(work/'socket')+
                "'\nunix_socket_permissions=0700\nport=55473\n")
    run('start', [PG/'pg_ctl', '-D', work/'data', '-l', work/'server.log', '-w', 'start'])
    started = True
    identity = sql('identity', "select json_build_object('data',current_setting('data_directory'),"
                   "'listen',current_setting('listen_addresses'),'addr',inet_server_addr(),"
                   "'version',current_setting('server_version'));", 'postgres')
    data = json.loads(identity)
    assert data['data'] == str(work/'data') and data['listen'] == '' and data['addr'] is None
    sql('create-db', 'create database ap_ci_day3_subset;', 'postgres')
    run('platform-only-stub', p+['-d', 'ap_ci_day3_subset', '-f',
        ROOT/'supabase/tests/support/supabase_stub.sql'])
    predecessors = [f for f in sorted((ROOT/'supabase/migrations').glob('*.sql'))
                    if f.name < '20261126190000']
    assert len(predecessors) == 94
    for f in predecessors:
        run('predecessor-'+f.name, p+['-d', 'ap_ci_day3_subset', '-f', f])
    run('seed', p+['-d', 'ap_ci_day3_subset', '-f', ROOT/'supabase/tests/support/seed.sql'])
    # Preserve a clean, real predecessor for independent existing rollback suites.
    sql('clone-pristine', 'create database ap_ci_day3_clean template ap_ci_day3_subset;', 'postgres')
    sql('legacy-before', (OUT/'legacy-before.sql').read_text())
    for name in SELECTED:
        if name in SELECTED[2:]:
            blocked_migration(name)
        run('selected-'+name, p+['-d', 'ap_ci_day3_subset', '-f', ROOT/'supabase/migrations'/name])
    sql('legacy-after', (OUT/'legacy-after.sql').read_text())
    # Four exact originals on the clean predecessor, without legacy fixtures.
    for name in SELECTED:
        run('clean-selected-'+name, p+['-d', 'ap_ci_day3_clean', '-f', ROOT/'supabase/migrations'/name])
    suites = ['play_order_lane_checks', 'play_duplicate_settlement_checks',
              'play_entitlement_snapshot_checks', 'play_terminal_recovery_checks',
              'play_payment_pg_checks', 'medium_purchase_destinations_checks',
              'razorpay_snapshot_retry_checks', 'phase2_referral_wallet_checks']
    for name in suites:
        output = run('suite-'+name, p+['-d', 'ap_ci_day3_clean', '-f', ROOT/'supabase/tests'/(name+'.sql')])
        if name == 'phase2_referral_wallet_checks':
            assert '0 FAIL,' in output and 'FAIL ' not in output
    sql('digest-history-contracts', (OUT/'digest-history-contracts.sql').read_text(), 'ap_ci_day3_clean')
    success = True
    print('PASS four-migration subset on actual 94-migration predecessor; legacy, locks, eight existing suites and targeted contracts')
finally:
    if started:
        run('stop', [PG/'pg_ctl', '-D', work/'data', '-m', 'fast', '-w', 'stop'])
    (OUT/'local-instance.json').write_text(json.dumps(dict(work=str(work), started=started,
        stopped=started and records[-1]['label']=='stop' and records[-1]['exit']==0,
        pass_all=success, network_listener=False, hosted_access=False,
        predecessor_count=94, selected_migrations=SELECTED), indent=2)+'\n')
