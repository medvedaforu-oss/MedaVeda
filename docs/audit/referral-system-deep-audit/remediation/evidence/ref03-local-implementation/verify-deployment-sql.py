"""Separate catalog/security verifier; only the recorded disposable fixture is allowed."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path('/home/ganeshp8545/AyurPulse')
OUT = Path(__file__).resolve().parent
META = json.loads((OUT / 'instance.json').read_text())
ENV = META['environment']
assert META['prepared'] and META['identity']['listen'] == ''
assert Path(ENV['PGHOST']).resolve() == Path(META['work']) / 'socket'
assert ENV['PGHOST'].startswith('/tmp/medveda-ref03-final-')
P = ['/usr/lib/postgresql/17/bin/psql', '-XqAtw', '-v', 'ON_ERROR_STOP=1']
TRANSCRIPT = []


def sql(query, database, deny=False):
    run = subprocess.run(P + ['-d', database], input=query, env=ENV,
                         text=True, capture_output=True, timeout=120)
    TRANSCRIPT.append(dict(database=database, query=query, exit=run.returncode,
                           stdout=run.stdout, stderr=run.stderr))
    if deny:
        assert run.returncode != 0 and 'permission denied for function' in run.stderr
    else:
        assert run.returncode == 0, run.stderr
    return run.stdout.strip()


for label,db in [('preflight','ap_ci_ref03_baseline'),('postflight','ap_ci_ref03_candidate')]:
 result=sql((OUT/(label+'.sql')).read_text(),db)
 rows=[r for r in result.splitlines() if '(' in r and '|t|t|t|t|' in r]
 assert len(rows)==10,(label,result)
 (OUT/(label+'-disposable-validation.log')).write_text(result+'\n')
print('PASS both prepared read-only deployment checks match all ten function contracts in disposable catalogs')
