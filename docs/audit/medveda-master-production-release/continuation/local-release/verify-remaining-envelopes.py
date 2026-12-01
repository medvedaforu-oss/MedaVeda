"""Verify NEW remaining deployment/ledger envelopes on the retained local clone only."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[5]
BASE = ROOT / 'docs/audit/medveda-master-production-release'
OUT = Path(__file__).parent / ('remaining-envelope-verification' + ('-' + sys.argv[1] if len(sys.argv)>1 else ''))
OUT.mkdir(exist_ok=False)
work = Path(tempfile.mkdtemp(prefix='medveda-remaining-envelope-'))
os.chmod(work, 0o700)
(work / 'socket').mkdir(mode=0o700)
PG = Path('/usr/lib/postgresql/17/bin')
env = {k: os.environ[k] for k in ('PATH', 'LANG') if k in os.environ}
env.update(PGHOST=str(work / 'socket'), PGPORT='55479', PGUSER='postgres', PGPASSFILE='/dev/null', PGCONNECT_TIMEOUT='2')
psql = [str(PG / 'psql'), '-XqAtw', '-v', 'ON_ERROR_STOP=1']
commands = []

def run(label, args, sql=None, expected=0):
    started = time.monotonic()
    r = subprocess.run([str(x) for x in args], input=sql, env=env, cwd=ROOT, capture_output=True, text=True, timeout=45)
    log = OUT / (label + '.log')
    log.write_text(r.stdout + r.stderr)
    commands.append({'name': label, 'exit': r.returncode, 'expected_exit': expected,
                     'elapsed_seconds': round(time.monotonic()-started, 3),
                     'log': str(log.relative_to(ROOT)), 'sha256': hashlib.sha256(log.read_bytes()).hexdigest()})
    (OUT / 'commands.json').write_text(json.dumps(commands, indent=2) + '\n')
    assert r.returncode == expected, (label, r.stderr[-1500:])
    return r.stdout

def sql(label, query, db='ap_ci_master_remaining'):
    return run(label, psql + ['-d', db], query)

def literal(value):
    return "'" + value.replace("'", "''") + "'"

fingerprint = """select jsonb_build_object(
 'functions',(select md5(string_agg(pg_get_functiondef(p.oid)||coalesce(p.proacl::text,''),'|' order by p.oid::regprocedure::text)) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.prokind='f'),
 'indexes',(select md5(string_agg(indexdef,'|' order by indexname)) from pg_indexes where schemaname='public'),
 'columns',(select md5(string_agg(table_name||column_name||data_type||is_generated,'|' order by table_name,ordinal_position)) from information_schema.columns where table_schema='public'));
"""
success = False
started = False
try:
    run('initdb', [PG/'initdb', '-D', work/'data', '-U', 'postgres', '--auth-local=trust', '--auth-host=reject', '--no-instructions'])
    with (work/'data/postgresql.conf').open('a') as config:
        config.write("\nlisten_addresses=''\nunix_socket_directories='" + str(work/'socket') + "'\nunix_socket_permissions=0700\nport=55479\n")
    run('start', [PG/'pg_ctl', '-D', work/'data', '-l', work/'server.log', '-w', 'start'])
    started = True
    identity = json.loads(sql('identity', "select json_build_object('data',current_setting('data_directory'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr());", 'postgres'))
    assert identity == {'data': str(work/'data'), 'listen': '', 'addr': None}
    sql('create-local-db', 'create database ap_ci_master_remaining;', 'postgres')
    run('platform-stub', psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/'supabase/tests/support/supabase_stub.sql'])
    predecessors = [p for p in sorted((ROOT/'supabase/migrations').glob('*.sql')) if p.name<'20261126190000']
    assert len(predecessors)==94
    for migration in predecessors:
        run('fixture-'+migration.stem, psql + ['-d', 'ap_ci_master_remaining', '-f', migration])
    run('seed', psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/'supabase/tests/support/seed.sql'])
    sql('create-ledger-standin', 'create schema supabase_migrations;create table supabase_migrations.schema_migrations(version text primary key,statements text[],name text);')
    rows = json.loads((BASE/'continuation/b-shared/ledger-before.json').read_text())
    values = ','.join('(' + literal(r['version']) + ',' + literal(r['name']) + ')' for r in rows)
    sql('ledger-standin-94', 'insert into supabase_migrations.schema_migrations(version,name) values ' + values + ';')
    shared = json.loads((BASE/'shared-rpc-deployment/manifest.json').read_text())
    for record in shared['records']:
        run('shared-prerequisite-'+record['version'], psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/record['wrapper']])
    manifest = json.loads((OUT.parent/'remaining-play-deployment/manifest.json').read_text())
    first, second = manifest['records']
    for r in (first, second):
        assert hashlib.sha256((ROOT/r['envelope']).read_bytes()).hexdigest() == r['envelope_sha256']
    run('digest-envelope', psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/first['envelope']])
    run('digest-repeat-stop', psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/first['envelope']], expected=3)
    assert 'STOP: version already installed' in (OUT/'digest-repeat-stop.log').read_text()
    before = json.loads(sql('before-forced-lane-failure', fingerprint))
    sql('inject-local-ledger-failure', "alter table supabase_migrations.schema_migrations add constraint reject_lane_for_test check(version<>'20261127090000');")
    run('expected-lane-ledger-failure', psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/second['envelope']], expected=3)
    assert 'reject_lane_for_test' in (OUT/'expected-lane-ledger-failure.log').read_text()
    assert before == json.loads(sql('atomic-schema-rollback-proof', fingerprint))
    sql('remove-local-failure-injection', 'alter table supabase_migrations.schema_migrations drop constraint reject_lane_for_test;')
    run('lane-envelope', psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/second['envelope']])
    run('lane-repeat-stop', psql + ['-d', 'ap_ci_master_remaining', '-f', ROOT/second['envelope']], expected=3)
    checks = sql('postflight', """select jsonb_build_object(
      'ledger_count',(select count(*) from supabase_migrations.schema_migrations),
      'ledger_hashes',(select jsonb_object_agg(version,encode(sha256(convert_to(statements[1],'UTF8')),'hex')) from supabase_migrations.schema_migrations where version in ('20261126190200','20261127090000')),
      'all_six_indexes_ready',(select count(*)=6 and bool_and(indisvalid and indisready) from pg_index where indexrelid in ('public.orders_play_purchase_token_unique'::regclass,'public.payments_play_purchase_token_unique'::regclass,'public.play_void_tokens_pkey'::regclass,'public.orders_play_token_lookup'::regclass,'public.payments_play_token_lookup'::regclass,'public.play_void_token_lookup'::regclass)),
      'lane_exists',exists(select 1 from information_schema.columns where table_schema='public' and table_name='orders' and column_name='play_order_lane'),
      'creator_exists',to_regprocedure('public.create_play_order(uuid,text,text)') is not null,
      'settler_exists',to_regprocedure('public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)') is not null);
    """)
    observed = json.loads(checks)
    assert observed['ledger_count'] == 98
    assert all(observed[k] for k in ('all_six_indexes_ready','lane_exists','creator_exists','settler_exists'))
    for r in (first, second):
        assert observed['ledger_hashes'][r['version']] == r['migration_sha256']
    success = True
    print('PASS new exact remaining envelopes: ledger atomicity, forced lane-failure rollback, repeat denial, indexes and new contracts. Local only.')
finally:
    if started:
        run('stop', [PG/'pg_ctl', '-D', work/'data', '-m', 'fast', '-w', 'stop'])
    (OUT/'result.json').write_text(json.dumps({'pass_all': success, 'hosted_operations': 0,
        'ledger_predecessor_names_only_standin': True, 'real_94_predecessor_schema': True,
        'original_functional_suites_reused_not_rerun': True, 'local_postgres_stopped': started,
        'task_owned_local_work': str(work)}, indent=2)+'\n')
