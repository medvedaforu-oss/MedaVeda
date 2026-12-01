"""Resume only failed fixture check in this task's stopped /tmp instance.
No migration replay, network listener, external credentials or hosted database.
"""
from pathlib import Path
import json
import os
import subprocess

out = Path(__file__).resolve().parent
state = json.loads((out/'local-instance.json').read_text())
work = Path(state['work'])
assert work.parent == Path('/tmp') and work.name.startswith('medveda-day3-subset-')
assert state['stopped'] and not state['network_listener'] and not state['hosted_access']
env = {k: os.environ[k] for k in ['PATH', 'LANG'] if k in os.environ}
env.update(PGHOST=str(work/'socket'), PGPORT='55473', PGUSER='postgres',
           PGPASSFILE='/dev/null', PGCONNECT_TIMEOUT='2',
           PGOPTIONS='-c search_path=public,extensions -c statement_timeout=30000 -c lock_timeout=1000')
pg = Path('/usr/lib/postgresql/17/bin')
records = []

def run(label, args):
    r = subprocess.run([str(x) for x in args], env=env, text=True, capture_output=True, timeout=45)
    (out/(label+'.log')).write_text(r.stdout+r.stderr)
    records.append(dict(label=label, exit=r.returncode))
    assert r.returncode == 0, label+': '+r.stderr[-1800:]

run('resume-start', [pg/'pg_ctl', '-D', work/'data', '-l', work/'server.log', '-w', 'start'])
try:
    run('digest-history-contracts-final', [pg/'psql', '-XqAtw', '-v', 'ON_ERROR_STOP=1',
        '-d', 'ap_ci_day3_clean', '-f', out/'digest-history-contracts.sql'])
    state['pass_all'] = True
finally:
    run('resume-stop', [pg/'pg_ctl', '-D', work/'data', '-m', 'fast', '-w', 'stop'])
    (out/'local-instance.json').write_text(json.dumps(state, indent=2)+'\n')
    (out/'fixture-rerun.json').write_text(json.dumps(records, indent=2)+'\n')
print('PASS corrected synthetic long-token fixture; predecessor and migrations not replayed')
