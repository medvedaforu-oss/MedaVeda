"""Seven affected lane suites in a NEW private cluster; no owner DB or hosted access."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / 'prepared-sql-final'
OUT.mkdir(exist_ok=True)
PG = Path('/usr/lib/postgresql/17/bin')
WORK = Path(tempfile.mkdtemp(prefix='medveda-final-lane-', dir='/tmp'))
WORK.chmod(0o700)
SOCKET = WORK / 'socket'
SOCKET.mkdir(mode=0o700)
ENV = {k: os.environ[k] for k in ('PATH', 'LANG') if k in os.environ}
ENV.update(PGHOST=str(SOCKET), PGPORT='55482', PGUSER='postgres', PGPASSFILE='/dev/null', PGCONNECT_TIMEOUT='5')
DATABASE = 'ap_ci_final_lane'
records = []
started = False


def run(label, command, timeout=90):
    with (OUT / (label + '.log')).open('w') as output:
        result = subprocess.run([str(s) for s in command], cwd=ROOT, env=ENV,
                                stdout=output, stderr=subprocess.STDOUT, timeout=timeout)
    records.append(dict(id=label, command=[str(s) for s in command], exit_code=result.returncode))
    (OUT / 'commands.json').write_text(json.dumps(records, indent=2) + '\n')
    if result.returncode:
        raise RuntimeError('Local test stage failed: ' + label)


try:
    run('init', [PG/'initdb', '-D', WORK/'data', '-U', 'postgres', '--auth-local=trust', '--auth-host=reject', '--no-instructions'])
    with (WORK/'data/postgresql.conf').open('a') as config:
        config.write("\nlisten_addresses=''\nunix_socket_directories='" + str(SOCKET) + "'\nunix_socket_permissions=0700\nport=55482\n")
    run('start', [PG/'pg_ctl', '-D', WORK/'data', '-l', WORK/'server.log', '-w', 'start'])
    started = True
    psql = [PG/'psql', '-XqAtw', '-v', 'ON_ERROR_STOP=1']
    run('identity', psql + ['-d', 'postgres', '-c', "select json_build_object('dir',current_setting('data_directory'),'socket',current_setting('unix_socket_directories'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr());"])
    # libpq may emit a warning about /dev/null before the one JSON result.
    identity_rows = [line for line in (OUT/'identity.log').read_text().splitlines() if line.startswith('{')]
    assert len(identity_rows) == 1
    identity = json.loads(identity_rows[0])
    assert identity == dict(dir=str(WORK/'data'), socket=str(SOCKET), listen='', addr=None)
    run('create', psql + ['-d', 'postgres', '-c', 'create database ' + DATABASE])
    run('platform-stub', psql + ['-d', DATABASE, '-f', 'supabase/tests/support/supabase_stub.sql'])
    migrations = [p for p in sorted((ROOT/'supabase/migrations').glob('*.sql')) if p.name.split('_')[0].isdigit()]
    (OUT/'migration-inputs.json').write_text(json.dumps({str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in migrations}, indent=2)+'\n')
    for p in migrations:
        run(p.stem, psql + ['-d', DATABASE, '-f', p])
    run('synthetic-seed', psql + ['-d', DATABASE, '-f', 'supabase/tests/support/seed.sql'])
    run('affected-runner', ['python3', 'supabase/tests/run-play-lane-checks.py', '--socket-dir', SOCKET,
        '--port', ENV['PGPORT'], '--user', 'postgres', '--database', DATABASE, '--output-dir', OUT/'lane-checks'], timeout=600)
finally:
    if started:
        run('stop', [PG/'pg_ctl', '-D', WORK/'data', '-m', 'fast', '-w', 'stop'])
    (OUT/'instance.json').write_text(json.dumps(dict(work=str(WORK), socket=str(SOCKET),
        database=DATABASE, no_tcp_listener=True, no_hosted_access=True,
        stopped=bool(records and records[-1]['id']=='stop' and records[-1]['exit_code']==0)), indent=2)+'\n')
