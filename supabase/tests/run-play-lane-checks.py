#!/usr/bin/env python3
"""Execute rollback-only lane tests on an ALREADY prepared disposable database.
Never creates a database, applies a migration, runs cron setup, or uses remote TCP.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / 'docs/audit/play-production-readiness-final/day-2-evidence/play-remediation-manifest.json'
SUITES = ('play_order_lane_checks.sql', 'play_test_financial_isolation_checks.sql',
          'play_duplicate_settlement_checks.sql', 'play_entitlement_snapshot_checks.sql',
          'play_terminal_recovery_checks.sql', 'play_payment_pg_checks.sql',
          'private_purchase_history_checks.sql')


class SQLCheckFailure(ValueError):
    pass


def local_environment(socket_dir, database, port, user):
    if not re.fullmatch(r'ap_(ci|play_lane)_[A-Za-z0-9_]+', database):
        raise ValueError('Explicit disposable ap_ci_*/ap_play_lane_* database required')
    if not 1 <= port <= 65535 or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]{0,62}', user):
        raise ValueError('Invalid local port/user')
    directory = Path(socket_dir)
    if not directory.is_absolute() or not directory.is_relative_to('/tmp') or directory == Path('/tmp'):
        raise ValueError('Explicit Unix socket directory below /tmp required')
    if directory.resolve() != directory:
        raise ValueError('Socket directory must not contain symlinks or path traversal')
    socket = directory / ('.s.PGSQL.' + str(port))
    if not socket.exists() or not stat.S_ISSOCK(socket.lstat().st_mode):
        raise ValueError('No prepared disposable PostgreSQL socket; no SQL executed')
    # Do not inherit PGHOSTADDR/PGSERVICE/PGOPTIONS/PGPASSFILE or provider secrets.
    env = {k: os.environ[k] for k in ('PATH', 'LANG', 'LC_ALL', 'TZ') if k in os.environ}
    env.update(PGHOST=str(directory), PGPORT=str(port), PGUSER=user, PGDATABASE=database,
               PGPASSFILE='/dev/null', PGCONNECT_TIMEOUT='2', PGAPPNAME='medveda-disposable-play-tests',
               PGOPTIONS='-c search_path=public,extensions -c statement_timeout=30000 -c lock_timeout=5000')
    return env


def checked_manifest():
    manifest = json.loads(MANIFEST.read_text())
    if manifest.get('status') != 'LOCAL_REVIEW_ONLY' or manifest.get('hosted_deployment_performed') is not False:
        raise ValueError('Invalid local review manifest')
    hashes = dict(manifest['input_sha256'])
    for entry in manifest['functions'].values():
        hashes.update(entry['source_sha256'])
    for name, digest in hashes.items():
        target = (ROOT / name).resolve()
        if not target.is_relative_to(ROOT) or hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError('Stale local review manifest; no SQL executed')
    return manifest


def preflight_sql(manifest):
    values = []
    for item in manifest['database_contracts']:
        # Only signatures/digests/booleans, never function source or credentials.
        signature = item['signature']
        if not re.fullmatch(r'[a-z_]+\([a-z,]*\)', signature) or not re.fullmatch('[0-9a-f]{64}', item['body_sha256']):
            raise ValueError('Invalid SQL contract')
        allow_service = item['name'] not in ('settle_play_purchase_lane_internal', 'orders_play_lane_guard')
        names = [p['name'] for p in item['parameters']]
        if any(not re.fullmatch('[a-z_][a-z_0-9]*', name) for name in names):
            raise ValueError('Invalid SQL argument names')
        arguments = 'array[' + ','.join("'" + name + "'" for name in names) + ']::text[]'
        result_type = 'trigger' if item['name'] == 'orders_play_lane_guard' else 'jsonb'
        values.append("('public." + signature + "','" + item['body_sha256'] + "'," +
                      str(item['security_definer']).lower() + ',' + str(allow_service).lower() + ',' +
                      arguments + ",'" + result_type + "')")
    columns = set()
    for entry in manifest['functions'].values():
        columns.update((table, column) for table, names in entry['table_columns'].items() for column in names)
    if any(not re.fullmatch('[a-z_][a-z_0-9]*', name) for pair in columns for name in pair):
        raise ValueError('Invalid column contract')
    column_values = ','.join("('" + table + "','" + column + "')" for table, column in sorted(columns))
    return """begin read only;
with expected(signature,body_hash,definer,allow_service,argument_names,result_type) as (values %s),
checks as (
 select p.oid,p.proowner,p.prosrc,p.prosecdef,p.proconfig,p.proargnames,p.prorettype,p.proretset,p.prokind,e.* from expected e
 left join pg_proc p on p.oid=to_regprocedure(e.signature)
), columns_expected(table_name,column_name) as (values %s)
select jsonb_build_object(
 'local_socket',inet_server_addr() is null,
 'superuser',(select rolsuper from pg_roles where rolname=current_user),
 'contracts',coalesce((select bool_and(oid is not null and
   encode(sha256(convert_to(prosrc,'UTF8')),'hex')=body_hash and prosecdef=definer and
   coalesce(proargnames,array[]::text[])=argument_names and
   prorettype=to_regtype(result_type) and not proretset and prokind='f' and
   exists(select 1 from unnest(proconfig) setting where
     regexp_replace(setting,'[[:space:]]','','g')='search_path=pg_catalog,public,pg_temp') and
   not has_function_privilege('anon',oid,'EXECUTE') and
   not has_function_privilege('authenticated',oid,'EXECUTE') and
   has_function_privilege('service_role',oid,'EXECUTE')=allow_service) from checks),false),
 'same_owner',(select count(distinct proowner)=1 from checks),
 'columns',not exists(select 1 from columns_expected e where not exists(
   select 1 from information_schema.columns c where c.table_schema='public'
     and c.table_name=e.table_name and c.column_name=e.column_name)),
 'lane_guard',exists(select 1 from pg_trigger t where t.tgrelid='public.orders'::regclass
   and t.tgname='orders_play_lane_guard' and t.tgenabled='O' and not t.tgisinternal
   and t.tgfoid='public.orders_play_lane_guard()'::regprocedure),
 'lane_constraint',exists(select 1 from pg_constraint c where c.conrelid='public.orders'::regclass
   and c.conname='orders_play_order_lane_check' and c.contype='c' and c.convalidated),
 'fixture',exists(select 1 from public.products where id='seed_product'));
rollback;
""" % (','.join(values), column_values)


def run_checks(env, output, manifest, preflight_only=False, execute=subprocess.run):
    output.mkdir(parents=True, exist_ok=False)
    command = ['psql', '-XqAt', '-w', '-v', 'ON_ERROR_STOP=1', '-v', 'VERBOSITY=sqlstate',
               '-v', 'SHOW_CONTEXT=never', '-d', env['PGDATABASE']]
    records = []
    def run(label, args, sql=None):
        result = execute(command + args, input=sql, env=env, cwd=ROOT, text=True,
                         capture_output=True, timeout=180)
        logfile = output / (label + '.log')
        logfile.write_text(result.stdout + result.stderr)
        records.append(dict(test=label, command=command+args, exit_code=result.returncode, log=str(logfile)))
        (output / 'results.json').write_text(json.dumps(records, indent=2))
        return result
    (output / 'preflight.sql').write_text(preflight_sql(manifest))
    result = run('preflight', [], preflight_sql(manifest))
    if result.returncode:
        raise SQLCheckFailure('Prepared database preflight command failed; fixtures NOT EXECUTED')
    checks = json.loads(result.stdout.strip())
    required = {'local_socket','superuser','contracts','same_owner','columns',
                'lane_guard','lane_constraint','fixture'}
    if not isinstance(checks, dict) or set(checks) != required or not all(value is True for value in checks.values()):
        raise ValueError('Prepared schema/ACL/column/fixture contract mismatch; fixtures NOT EXECUTED')
    if preflight_only:
        print('PASS read-only prepared database preflight; fixture SQL NOT EXECUTED')
        return
    failed = False
    for name in SUITES:
        result = run(name.removesuffix('.sql'), ['-f', str(ROOT / 'supabase/tests' / name)])
        failed |= result.returncode != 0
        print(('PASS' if result.returncode == 0 else 'FAIL') + ' PostgreSQL ' + name, flush=True)
    if failed:
        raise SQLCheckFailure('PostgreSQL assertion failure; retain output directory')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--socket-dir', required=True)
    parser.add_argument('--database', required=True)
    parser.add_argument('--port', type=int, default=5432)
    parser.add_argument('--user', default='postgres')
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--preflight-only', action='store_true')
    args = parser.parse_args()
    stage = 'disposable Unix socket unavailable; no SQL executed'
    try:
        env = local_environment(args.socket_dir, args.database, args.port, args.user)
        stage = 'review manifest unavailable/stale; no SQL executed'
        manifest = checked_manifest()
        stage = 'prepared database/schema contract unavailable; inspect retained preflight evidence'
        run_checks(env, args.output_dir, manifest, args.preflight_only)
        return 0
    except SQLCheckFailure as failure:
        print('FAIL: ' + str(failure), file=sys.stderr)
        return 1
    except (ValueError, OSError, subprocess.SubprocessError, json.JSONDecodeError):
        # No libpq connection strings, query responses or exception values printed.
        print('BLOCKED: ' + stage + '; no migrations applied', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
