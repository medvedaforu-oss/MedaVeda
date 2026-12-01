"""REF-03 envelope-only tests. Creates its own socket-only PostgreSQL 17 instance.

No inherited libpq configuration, hosted connection, migration replay, or financial
RPC. The envelope is fixed; the pinned ledger manifest is an explicit input.
Historical hosted SQL was not exported, so local historical payloads are synthetic.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[5]
PG = Path('/usr/lib/postgresql/17/bin')
HASH = '2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878'
VERSION = '20261129210503'
NAME = 'ref03_transaction_coordination'
EXCLUDED = ['20261126190100', '20261126190200', '20261127090000',
            '20261127120000', '20261127121000', '20261127131000', '20261127132000']
BASE = OUT.parent / 'minimum-production-resolution'
retained = json.loads((OUT.parent / 'ref03-final-gate-closure/production-verification.json').read_text())
old = [f for f in json.loads((BASE / 'baseline-functions.json').read_text())
       if f['signature'] in ['apply_referral_code(text)', 'wallet_lock_order_parties(text)']]
new_hash = {'apply_referral_code(text)': 'b3b52263186eb6f8edec7fe67cf8f0f1e5739a1dc4b65987986e4d45e50121a7',
            'wallet_lock_order_parties(text)': '782e1249449a6cd6d5ea2f34a5c09b08fbaff0312cb3ecae746bc9e80b7f024c'}
payload = (ROOT / 'supabase/migrations' / (VERSION + '_' + NAME + '.sql')).read_bytes()
assert hashlib.sha256(payload).hexdigest() == HASH
source = payload.decode('utf-8')
match = re.fullmatch(r'(--[^\n]*\n--[^\n]*\n)BEGIN;\n(.*)COMMIT;\n', source, re.S)
assert match
body = match[2]
assert body.count('create or replace function public.') == 2
assert not re.search(r'(?im)^\s*(begin|commit|rollback)\s*;', body)
assert all(v not in body for v in EXCLUDED)

def lit(s):
    return "'" + s.replace("'", "''") + "'"

def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + '\n')

FUNCTIONS = """select jsonb_agg(jsonb_build_object(
 'signature', p.oid::regprocedure::text,
 'sha256', encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex'),
 'owner',pg_get_userbyid(p.proowner),'acl',p.proacl::text,
 'volatility',p.provolatile,'definer',p.prosecdef,'settings',p.proconfig)
 order by p.oid::regprocedure::text) from pg_proc p
 where p.oid in ('public.apply_referral_code(text)'::regprocedure,
                'public.wallet_lock_order_parties(text)'::regprocedure)"""
LEDGER = """select jsonb_agg(jsonb_build_object('version',version,'name',name,
 'statement_count',cardinality(statements),
 'statements_sha256',encode(sha256(convert_to(array_to_string(statements,E'\\n'),'UTF8')),'hex'))
 order by version) from supabase_migrations.schema_migrations"""
expected_old = [{k: v for k, v in f.items() if k != 'definition'} for f in old]
expected_new = [{**f, 'sha256': new_hash[f['signature']]} for f in expected_old]
baseline_versions = [{'version': r['version'], 'name': r['name']} for r in retained['ledger']]
envelope = f"""-- REF-03 REVIEW ARTIFACT. Production execution is NOT authorized.
-- psql -X -v ON_ERROR_STOP=1; caller pins the ledger-manifest bytes and SHA256.
-- ref03_ledger_baseline is JSON from that reviewed manifest, never a live auto-baseline.
\\set ON_ERROR_STOP on
BEGIN;
SET LOCAL lock_timeout='2s';
SET LOCAL statement_timeout='30s';
SET LOCAL idle_in_transaction_session_timeout='30s';
SET LOCAL transaction_timeout='90s';
LOCK TABLE supabase_migrations.schema_migrations IN EXCLUSIVE MODE;
CREATE TEMP TABLE ref03_expected_ledger(value jsonb) ON COMMIT DROP;
INSERT INTO ref03_expected_ledger VALUES (:'ref03_ledger_baseline'::jsonb);
DO $ref03_preflight$
BEGIN
 IF (SELECT jsonb_agg(jsonb_build_object('version',r->>'version','name',r->>'name') ORDER BY r->>'version')
     FROM ref03_expected_ledger CROSS JOIN LATERAL jsonb_array_elements(value) r)
    IS DISTINCT FROM {lit(json.dumps(baseline_versions))}::jsonb THEN
   RAISE EXCEPTION 'STOP: manifest version/name inventory';
 END IF;
 IF ({LEDGER}) IS DISTINCT FROM (SELECT value FROM ref03_expected_ledger) THEN
   RAISE EXCEPTION 'STOP: ledger baseline or already installed version';
 END IF;
 IF ({FUNCTIONS}) IS DISTINCT FROM {lit(json.dumps(expected_old))}::jsonb THEN
   RAISE EXCEPTION 'STOP: function baseline';
 END IF;
END $ref03_preflight$;
CREATE TEMP TABLE ref03_ledger_before ON COMMIT DROP AS
 SELECT * FROM supabase_migrations.schema_migrations;
-- BEGIN EXACT VERIFIED FUNCTION BYTES
{body}-- END EXACT VERIFIED FUNCTION BYTES
INSERT INTO supabase_migrations.schema_migrations(version,name,statements)
VALUES ('{VERSION}','{NAME}',ARRAY[$ref03_payload${source}$ref03_payload$]);
DO $ref03_postflight$
BEGIN
 IF ({FUNCTIONS}) IS DISTINCT FROM {lit(json.dumps(expected_new))}::jsonb THEN
   RAISE EXCEPTION 'STOP: replacement hashes or permissions';
 END IF;
 IF (SELECT count(*) FROM supabase_migrations.schema_migrations) <> 97
    OR EXISTS ((SELECT * FROM ref03_ledger_before EXCEPT
                SELECT * FROM supabase_migrations.schema_migrations WHERE version<>'{VERSION}')
               UNION ALL
               (SELECT * FROM supabase_migrations.schema_migrations WHERE version<>'{VERSION}'
                EXCEPT SELECT * FROM ref03_ledger_before)) THEN
   RAISE EXCEPTION 'STOP: historical ledger changed';
 END IF;
 IF NOT EXISTS (SELECT 1 FROM supabase_migrations.schema_migrations
    WHERE version='{VERSION}' AND name='{NAME}' AND cardinality(statements)=1
    AND encode(sha256(convert_to(statements[1],'UTF8')),'hex')='{HASH}') THEN
   RAISE EXCEPTION 'STOP: original payload ledger evidence';
 END IF;
END $ref03_postflight$;
COMMIT;
"""
(OUT / 'atomic-envelope.sql').write_text(envelope)
save('production-ledger-input.json', retained['ledger'])
work = Path(tempfile.mkdtemp(prefix='medveda-ref03-envelope-'))
(work / 'socket').mkdir(mode=0o700)
env = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'TZ': 'UTC',
       'PGHOST': str(work / 'socket'), 'PGPORT': '55491', 'PGUSER': 'postgres',
       'PGDATABASE': 'ref03_envelope_disposable', 'PGCONNECT_TIMEOUT': '30',
       'PGAPPNAME': 'ref03-envelope-disposable'}
PSQL = [str(PG / 'psql'), '-XqAtw', '-v', 'ON_ERROR_STOP=1', '-v', 'VERBOSITY=verbose']
records = []
results = {'hosted_accesses': 0, 'production_changes': 0, 'financial_rpc_calls': 0,
           'migration_replays': 0, 'excluded_preceding_migrations': EXCLUDED,
           'fixture_limit': 'Historical ledger payloads and ledger schema are explicit stand-ins; only two exact retained function definitions and rowtype columns loaded.',
           'work': str(work), 'pass_all': False, 'stopped': False}

def run(label, args, sql=None, expected=0, timeout=120):
    start = time.monotonic()
    try:
        r = subprocess.run([str(x) for x in args], input=sql, text=True,
                           env=env, capture_output=True, timeout=timeout)
        out = r.stdout + r.stderr
        code = r.returncode
    except subprocess.TimeoutExpired as e:
        code = 'watchdog'
        out = str(e.stdout or '') + str(e.stderr or '')
    (OUT / (label + '.log')).write_text(out)
    records.append({'name': label, 'exit': code, 'elapsed_seconds': round(time.monotonic()-start, 3)})
    save('commands.json', records)
    assert code == expected, (label, code, out[-1800:])
    return out.strip()

def sql(label, q, expected=0):
    return run(label, PSQL, q, expected)

def state(label):
    return json.loads(sql(label, f"select jsonb_build_object('functions',({FUNCTIONS}),'ledger',({LEDGER}));"))

def reset(label):
    sql(label, f"delete from supabase_migrations.schema_migrations where version='{VERSION}';\n"
        + '\n'.join(f['definition'] + ';' for f in old))
    assert state(label+'-state') == initial

def invoke(label, text=envelope, expected=0):
    return run(label, PSQL + ['-v', 'ref03_ledger_baseline=' + json.dumps(fixture_ledger)], text, expected)

def fault(label, injected, expected_message, expected_exit=3):
    out = invoke(label, injected, expected_exit)
    assert expected_message in out, (label, out[-2000:])
    assert state(label+'-rollback-state') == initial
    print('PASS ' + label, flush=True)

started = False
try:
    run('initdb', [PG/'initdb', '-D', work/'data', '-U', 'postgres',
                  '--auth-local=trust', '--auth-host=reject', '--no-instructions'])
    with (work/'data/postgresql.conf').open('a') as f:
        f.write("\nlisten_addresses=''\nunix_socket_permissions=0700\nunix_socket_directories='"
                + str(work/'socket') + "'\nport=55491\n")
    run('start', [PG/'pg_ctl', '-D', work/'data', '-l', work/'server.log', '-w', 'start'])
    started = True
    run('create-db', PSQL + ['-d', 'postgres'], 'create database ref03_envelope_disposable;')
    identity = json.loads(sql('identity', "select jsonb_build_object('data',current_setting('data_directory'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr(),'version',version());"))
    assert identity['data'] == str(work/'data') and identity['listen'] == '' and identity['addr'] is None
    results['identity'] = identity
    ddl = ['create role anon;', 'create role authenticated;', 'create role service_role;',
           'create schema supabase_migrations;',
           'create table supabase_migrations.schema_migrations(version text primary key, name text, statements text[]);']
    for table in ['profiles', 'referral_settings', 'orders', 'referrals', 'wallet_ledger']:
        columns = [r for r in retained['columns'] if r['relation'] == table]
        ddl.append('create table public.' + table + '(' + ','.join('"'+c['column']+'" '+c['type'] for c in columns) + ');')
    for f in old:
        ddl.extend([f['definition']+';', 'revoke all on function public.'+f['signature']+' from public;'])
        if f['signature'] == 'apply_referral_code(text)':
            ddl.append('grant execute on function public.apply_referral_code(text) to authenticated,service_role;')
    for r in retained['ledger']:
        # Deliberately synthetic; original production ledger SQL is unavailable.
        ddl.append('insert into supabase_migrations.schema_migrations values ('+lit(r['version'])+','+lit(r['name'])+',array['+lit('LOCAL ENVELOPE FIXTURE '+r['version'])+']);')
    sql('fixture', '\n'.join(ddl))
    initial = state('initial-state')
    assert initial['functions'] == expected_old
    fixture_ledger = initial['ledger']
    save('fixture-ledger-input.json', fixture_ledger)
    assert len(fixture_ledger) == 96 and all(r['version'] not in EXCLUDED for r in fixture_ledger)

    # Exact envelope, trusted test manifest; atomic success and repeat denial.
    invoke('exact-success')
    final = state('success-state')
    assert final['functions'] == expected_new and len(final['ledger']) == 97
    assert [r for r in final['ledger'] if r['version'] != VERSION] == fixture_ledger
    fault_after_success = invoke('repeat-rejected', expected=3)
    assert 'STOP: ledger baseline' in fault_after_success
    assert state('repeat-preservation') == final
    results['success_repeat_permissions_payload'] = 'PASS'
    reset('reset-after-success')

    # The actual retained production manifest must fail on synthetic payloads.
    out = run('production-manifest-rejected-on-fixture', PSQL + ['-v', 'ref03_ledger_baseline='+json.dumps(retained['ledger'])], envelope, 3)
    assert 'STOP: ledger baseline' in out and state('production-manifest-rejection-state') == initial

    insert_marker = 'INSERT INTO supabase_migrations.schema_migrations(version,name,statements)'
    second_marker = 'create or replace function public.wallet_lock_order_parties'
    fault('second-replacement-failure', envelope.replace(second_marker, 'select 1/0;\n'+second_marker, 1), '22012')
    sql('inject-ledger-failure', "alter table supabase_migrations.schema_migrations add constraint reject_ref03 check(version<>'"+VERSION+"');")
    fault('ledger-write-failure', envelope, '23514')
    sql('remove-ledger-failure', 'alter table supabase_migrations.schema_migrations drop constraint reject_ref03;')
    fault('payload-tamper-rejected', envelope.replace('COMMIT;\n', '-- tampered payload\nCOMMIT;\n', 1), 'STOP: original payload ledger evidence')
    commit_at = envelope.rfind('COMMIT;')
    fault('postcondition-failure', envelope[:commit_at] + "DO $x$ BEGIN RAISE EXCEPTION 'injected postcondition'; END $x$;\n" + envelope[commit_at:], 'injected postcondition')

    # Observe separate sessions between the two DDL statements, and before commit.
    proc = subprocess.Popen(PSQL + ['-v', 'ref03_ledger_baseline='+json.dumps(fixture_ledger)],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, env=env)
    def feed(chunk, marker):
        proc.stdin.write(chunk+'\n\\echo '+marker+'\n'); proc.stdin.flush()
        while True:
            line = proc.stdout.readline()
            assert line, proc.stderr.read()
            if line.strip() == marker: break
    try:
        cut = envelope.index(second_marker)
        feed(envelope[:cut], 'FIRST_REPLACED')
        assert state('observer-after-first') == initial
        feed(envelope[cut:envelope.rfind('COMMIT;')], 'BOTH_AND_LEDGER_UNCOMMITTED')
        assert state('observer-before-commit') == initial
        feed('COMMIT;', 'COMMITTED')
        assert state('observer-after-commit') == final
        proc.stdin.close(); assert proc.wait(timeout=5) == 0
    finally:
        if proc.poll() is None: proc.kill(); proc.wait()
    results['atomic_external_visibility'] = 'PASS; old pair+96 before COMMIT, new pair+97 after'
    reset('reset-after-visibility')

    # Actual proposed 2-second lock budget, no function changes admitted.
    holder = subprocess.Popen(PSQL, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, env=env)
    holder.stdin.write('BEGIN; LOCK TABLE supabase_migrations.schema_migrations IN EXCLUSIVE MODE;\n\\echo LOCKED\n'); holder.stdin.flush()
    assert holder.stdout.readline().strip() == 'LOCKED'
    try:
        fault('exact-lock-timeout-2s', envelope, '55P03')
    finally:
        holder.stdin.write('ROLLBACK;\n'); holder.stdin.close(); holder.wait(timeout=5)

    # Actual 30-second statement budget after both replacements.
    fault('exact-statement-timeout-30s', envelope.replace(insert_marker, 'select pg_sleep(35);\n'+insert_marker, 1), '57014')
    print('Starting exact 90-second transaction bound; each sleep stays below 30s.', flush=True)
    fault('exact-transaction-timeout-90s', envelope.replace(insert_marker, ('select pg_sleep(20);\n'*5)+insert_marker, 1), 'transaction timeout', 2)

    # Actual 30-second idle bound after first replacement.
    proc = subprocess.Popen(PSQL + ['-v', 'ref03_ledger_baseline='+json.dumps(fixture_ledger)],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, env=env)
    proc.stdin.write(envelope[:envelope.index(second_marker)]+'\n\\echo IDLE_POINT\n'); proc.stdin.flush()
    assert proc.stdout.readline().strip() == 'IDLE_POINT'
    time.sleep(32)
    try:
        proc.stdin.write('select 1;\n'); proc.stdin.close()
    except BrokenPipeError:
        pass
    assert proc.wait(timeout=5) != 0
    idle_error = proc.stderr.read(); (OUT/'exact-idle-timeout-30s.log').write_text(idle_error)
    assert 'idle-in-transaction timeout' in idle_error
    assert state('idle-timeout-rollback-state') == initial
    results['exact_timeout_bounds'] = 'PASS: lock 2s, statement 30s, idle 30s, transaction 90s'
    results['runner_watchdog_seconds'] = 120
    results['watchdog_semantics'] = 'subprocess.run timeout kills and waits for dedicated psql; unknown commit requires read-only reconciliation, never automatic retry'
    results['pass_all'] = True
    print('PASS all REF-03 envelope-only checks', flush=True)
finally:
    if started:
        run('stop', [PG/'pg_ctl', '-D', work/'data', '-m', 'fast', '-w', 'stop'], timeout=30)
        results['stopped'] = True
    results['candidate_sha256'] = hashlib.sha256((ROOT/'supabase/migrations'/(VERSION+'_'+NAME+'.sql')).read_bytes()).hexdigest()
    results['envelope_sha256'] = hashlib.sha256((OUT/'atomic-envelope.sql').read_bytes()).hexdigest()
    results['ledger_input_sha256'] = {n: hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in ['production-ledger-input.json','fixture-ledger-input.json'] if (OUT/n).exists()}
    save('result.json', results)
