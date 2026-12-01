"""Runner/guard regressions with a Unix socket and synthetic psql; NO SQL executed."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import runpy
import socket
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('runner', Path(__file__).with_name('run-play-lane-checks.py'))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class PreparedRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='medveda-runner-', dir='/tmp')
        self.directory = Path(self.temp.name)
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.bind(str(self.directory / '.s.PGSQL.5432'))
        self.env = runner.local_environment(str(self.directory), 'ap_ci_synthetic', 5432, 'postgres')
        self.manifest = json.loads(runner.MANIFEST.read_text())
        self.calls = []

    def tearDown(self):
        self.sock.close()
        self.temp.cleanup()

    def execute(self, command, **kwargs):
        self.calls.append((command, kwargs))
        if '-f' not in command:
            return subprocess.CompletedProcess(command, 0, json.dumps(dict(local_socket=True,
                superuser=True, contracts=True, same_owner=True, columns=True, lane_guard=True,
                lane_constraint=True, fixture=True)), '')
        return subprocess.CompletedProcess(command, 0, 'NOTICE: PASS synthetic runner port\n', '')

    def checks(self, **options):
        with contextlib.redirect_stdout(io.StringIO()):
            runner.run_checks(self.env, self.directory/'evidence', self.manifest,
                              execute=self.execute, **options)

    def test_hostaddr_service_password_options_cannot_redirect_psql(self):
        with patch.dict(os.environ, {'PGHOSTADDR':'203.0.113.1','PGSERVICE':'private',
                                    'PGPASSWORD':'synthetic-private-value','PGOPTIONS':'unsafe'}):
            env = runner.local_environment(str(self.directory),'ap_ci_synthetic',5432,'postgres')
        for key in ('PGHOSTADDR','PGSERVICE','PGPASSWORD'):
            self.assertNotIn(key, env)
        self.assertNotIn('unsafe', env['PGOPTIONS'])
        self.assertEqual(env['PGPASSFILE'],'/dev/null')

    def test_uri_and_nondisposable_database_rejected(self):
        for db in ('postgres','production','postgresql://example.invalid/ap_ci_x','ap_ci_a;select 1'):
            with self.assertRaises(ValueError): runner.local_environment(str(self.directory),db,5432,'postgres')

    def test_missing_socket_blocks_before_any_client(self):
        with self.assertRaises(ValueError): runner.local_environment(str(self.directory),'ap_ci_synthetic',5433,'postgres')
        self.assertEqual(self.calls,[])

    def test_ordinary_file_cannot_substitute_for_socket(self):
        (self.directory/'.s.PGSQL.5434').write_text('fixture')
        with self.assertRaises(ValueError): runner.local_environment(str(self.directory),'ap_ci_synthetic',5434,'postgres')

    def test_symlink_socket_directory_rejected(self):
        alias=self.directory/'alias';alias.symlink_to(self.directory,target_is_directory=True)
        with self.assertRaises(ValueError): runner.local_environment(str(alias),'ap_ci_synthetic',5432,'postgres')

    def test_outside_tmp_and_invalid_port_or_user_rejected(self):
        for directory, port, user in [('/var/run/postgresql',5432,'postgres'),(str(self.directory),0,'postgres'),(str(self.directory),5432,'postgres bad')]:
            with self.assertRaises(ValueError): runner.local_environment(directory,'ap_ci_synthetic',port,user)

    def test_preflight_only_is_read_only_and_executes_no_fixtures(self):
        self.checks(preflight_only=True)
        self.assertEqual(len(self.calls),1)
        query=self.calls[0][1]['input']; self.assertIn('begin read only;',query)
        self.assertIn('body_hash',query); self.assertIn('has_function_privilege',query)
        self.assertIn('search_path=pg_catalog,public,pg_temp',query)
        self.assertIn('orders_play_lane_guard',query); self.assertIn('c.convalidated',query)
        self.assertIn('proargnames',query); self.assertIn('prorettype=to_regtype(result_type)',query)
        self.assertNotIn('create database',query.lower()); self.assertNotIn('alter table',query.lower())
        self.assertNotIn('-f',self.calls[0][0])

    def test_only_seven_rollback_suites_and_no_migration_or_cron_file(self):
        self.checks()
        files=[Path(c[c.index('-f')+1]).name for c,_ in self.calls if '-f' in c]
        self.assertEqual(tuple(files),runner.SUITES)
        for command,kwargs in self.calls:
            self.assertIn('-XqAt',command); self.assertIn('-w',command)
            self.assertEqual(kwargs['env']['PGHOST'],str(self.directory))
            self.assertNotIn('migrations/',str(command));self.assertNotIn('cron_setup',str(command))
        records=json.loads((self.directory/'evidence/results.json').read_text())
        self.assertEqual(len(records),8)
        self.assertTrue(all(Path(row['log']).is_file() for row in records))

    def test_schema_mismatch_blocks_all_fixture_execution(self):
        def bad(command,**kwargs):
            self.calls.append(command)
            return subprocess.CompletedProcess(command,0,json.dumps({'contracts':False}), '')
        with self.assertRaises(ValueError):
            runner.run_checks(self.env,self.directory/'evidence',self.manifest,execute=bad)
        self.assertEqual(len(self.calls),1);self.assertNotIn('-f',self.calls[0])

    def test_preflight_command_error_is_failure_and_not_sql_pass(self):
        def bad(command,**kwargs): return subprocess.CompletedProcess(command,1,'','ERROR: 42883\n')
        with self.assertRaises(runner.SQLCheckFailure):
            runner.run_checks(self.env,self.directory/'evidence',self.manifest,execute=bad)
        self.assertEqual(json.loads((self.directory/'evidence/results.json').read_text())[0]['exit_code'],1)

    def test_assertion_failure_retained_and_not_swallowed(self):
        def bad(command,**kwargs):
            result=self.execute(command,**kwargs)
            if '-f' in command and command[-1].endswith(runner.SUITES[0]):
                return subprocess.CompletedProcess(command,1,'','ERROR: P0004\n')
            return result
        with contextlib.redirect_stdout(io.StringIO()),self.assertRaises(runner.SQLCheckFailure):
            runner.run_checks(self.env,self.directory/'evidence',self.manifest,execute=bad)
        rows=json.loads((self.directory/'evidence/results.json').read_text())
        self.assertEqual([r['exit_code'] for r in rows],[0,1,0,0,0,0,0,0])

    def test_existing_logs_never_overwritten(self):
        (self.directory/'evidence').mkdir();(self.directory/'evidence/retained').write_text('earlier')
        with self.assertRaises(FileExistsError): self.checks()
        self.assertEqual((self.directory/'evidence/retained').read_text(),'earlier')
        self.assertEqual(len(self.calls),0)

    def test_stale_manifest_blocks_without_psql(self):
        self.manifest['input_sha256']['supabase/config.toml']='0'*64
        bad=self.directory/'bad.json';bad.write_text(json.dumps(self.manifest))
        with patch.object(runner,'MANIFEST',bad),self.assertRaises(ValueError): runner.checked_manifest()
        self.assertEqual(self.calls,[])

    def test_direct_concurrency_runner_rejects_missing_socket_before_psql(self):
        for name in ('play-settlement-concurrency-local.py', 'play-worker-concurrency-local.py'):
            with patch.dict(os.environ, {'TEMPLATE_DB':'ap_ci_synthetic',
                                         'PGHOST':str(self.directory/'missing'), 'PGHOSTADDR':'203.0.113.1'}), \
                 patch('subprocess.run') as psql:
                with self.assertRaises(ValueError):
                    runpy.run_path(str(Path(__file__).with_name(name)))
                psql.assert_not_called()

    def test_direct_concurrency_runner_rejects_template_injection_before_psql(self):
        for name in ('play-settlement-concurrency-local.py', 'play-worker-concurrency-local.py'):
            with patch.dict(os.environ, {'TEMPLATE_DB':'ap_ci_x;invalid', 'PGHOST':str(self.directory)}), \
                 patch('subprocess.run') as psql:
                with self.assertRaises(AssertionError):
                    runpy.run_path(str(Path(__file__).with_name(name)))
                psql.assert_not_called()

    def test_partial_or_wrong_preflight_shape_never_starts_sql_fixtures(self):
        for i, response in enumerate(({'local_socket':True}, [True], True, {})):
            def incomplete(command, **kwargs):
                self.calls.append((command,kwargs))
                return subprocess.CompletedProcess(command,0,json.dumps(response),'')
            self.calls=[]
            with self.assertRaises(ValueError):
                runner.run_checks(self.env,self.directory/('bad-shape-'+str(i)),self.manifest,execute=incomplete)
            self.assertEqual(len(self.calls),1)

    def test_mutating_shell_runners_reject_unsafe_targets_before_psql(self):
        marker = self.directory/'unexpected-psql'
        fake = self.directory/'psql'
        fake.write_text('#!/bin/sh\ntouch "' + str(marker) + '"\nexit 99\n')
        fake.chmod(0o700)
        for script in ('run-all.sh', 'payment-concurrency.sh'):
            for target in ('127.0.0.1', 'postgresql://example.invalid', str(self.directory/'missing')):
                env = dict(os.environ, PATH=str(self.directory)+':'+os.environ['PATH'],
                           PGHOST=target, PGHOSTADDR='203.0.113.1', TEMPLATE_DB='ap_ci_synthetic')
                result = subprocess.run(['bash', str(Path(__file__).with_name(script))],
                                        env=env, text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertFalse(marker.exists(), 'unsafe runner invoked a database client')
        for name in ('production', 'ap_ci_x;select 1', 'postgresql://example.invalid/ap_ci_x'):
            env = dict(os.environ, PGHOST=str(self.directory), TEMPLATE_DB=name)
            result = subprocess.run(['bash', str(Path(__file__).with_name('payment-concurrency.sh'))],
                                    env=env, text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(marker.exists())

    def test_shell_guard_clears_all_inherited_libpq_options_without_connecting(self):
        env = dict(os.environ, PGHOST=str(self.directory), PGPORT='5432', PGUSER='postgres', PGHOSTADDR='203.0.113.1',
                   PGSERVICE='unsafe', PGOPTIONS='unsafe', PGPASSWORD='synthetic-private',
                   PGSSLMODE='disable', PGTARGETSESSIONATTRS='read-write')
        command = 'source "$1" "$2" || exit $?; python3 -c \'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("PG")}))\''
        result = subprocess.run(['bash', '-c', command, 'guard',
            str(Path(__file__).with_name('disposable-db-env.sh')), 'ap_ci_synthetic'],
            env=env, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        actual = json.loads(result.stdout)
        self.assertEqual(actual['PGHOST'], str(self.directory))
        self.assertEqual(actual['PGPASSFILE'], '/dev/null')
        self.assertEqual(actual['PGOPTIONS'], self.env['PGOPTIONS'])
        self.assertEqual(set(actual), {k for k in self.env if k.startswith('PG')})
        self.assertNotIn('synthetic-private', result.stdout)


if __name__=='__main__':
    print('Runner port tests only; subprocess/SQL execution is synthetic.',flush=True)
    unittest.main(verbosity=2)
