"""Read-only host measurements and bounded dependency loading probe."""
import datetime
import json
from pathlib import Path
import subprocess
import time

dest = Path(__file__).resolve().parent
root = Path('/home/ganeshp8545/AyurPulse')
def sample():
    return {'time': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'pressure': {name: Path('/proc/pressure/'+name).read_text()
                         for name in ['memory', 'io', 'cpu']},
            'meminfo': Path('/proc/meminfo').read_text(),
            'disk': subprocess.run(['df', '-h', str(root), '/tmp'],
                                   text=True, capture_output=True, timeout=10).stdout}
record = {'before': sample()}
record['vmstat'] = subprocess.run(['vmstat', '1', '3'], text=True,
                                capture_output=True, timeout=15).stdout
code = '''
const { performance } = require('node:perf_hooks');
for (const name of ['@babel/generator', 'metro-config']) {
  const start = performance.now();
  console.log('loading', name, new Date().toISOString());
  require(name);
  console.log('loaded', name, Math.round(performance.now()-start), 'ms');
}
'''
command = ['timeout', '--signal=TERM', '--kill-after=5s', '45s', 'node', '-e', code]
record['command'] = command
start = time.monotonic()
with (dest/'dependency-probe.log').open('w') as log:
    p = subprocess.run(command, cwd=root/'mobile-app', stdout=log,
                       stderr=subprocess.STDOUT, timeout=55)
record.update(exit_code=p.returncode, seconds=round(time.monotonic()-start, 2),
              after=sample())
(dest/'resource-probe.json').write_text(json.dumps(record, indent=2)+'\n')
print(json.dumps({'exit_code':p.returncode, 'seconds':record['seconds']}))
