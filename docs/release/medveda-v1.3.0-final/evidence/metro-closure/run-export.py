"""Bounded local-only Expo export; retains logs and exact profile environment."""
import datetime
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path('/home/ganeshp8545/AyurPulse')
EVIDENCE = Path(__file__).resolve().parent
label = sys.argv[1]
budget = int(sys.argv[2])
mobile = ROOT / 'mobile-app'
profile = json.loads((mobile / 'eas.json').read_text())['build']['play-billing-production']
env = dict(os.environ)
env.update(profile['env'])
env.update(EAS_BUILD_PROFILE='play-billing-production', EAS_BUILD_PLATFORM='android',
           NODE_ENV='production', CI='1', EXPO_OFFLINE='1', EXPO_NO_DOTENV='1',
           EXPO_DEBUG='1', DEBUG='Metro:*')
output = ROOT / 'build' / 'final-production' / ('js-export-' + label)
if output.exists():
    raise SystemExit('Refusing to overwrite existing export: ' + str(output))
command = ['node', 'node_modules/expo/bin/cli', 'export', '--platform', 'android',
           '--output-dir', str(output), '--max-workers', '2']
start = time.monotonic()
record = {'started_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'command': command, 'cwd': str(mobile), 'budget_seconds': budget,
          'environment': {k: env[k] for k in list(profile['env']) + [
              'EAS_BUILD_PROFILE', 'EAS_BUILD_PLATFORM', 'NODE_ENV', 'CI',
              'EXPO_OFFLINE', 'EXPO_NO_DOTENV', 'EXPO_DEBUG', 'DEBUG']},
          'cloud_build': False, 'native_compilation': False}
with (EVIDENCE / (label + '.log')).open('w') as log:
    process = subprocess.Popen(command, cwd=mobile, env=env, stdout=log,
                               stderr=subprocess.STDOUT, start_new_session=True)
    try:
        code = process.wait(timeout=budget)
        record['timed_out'] = False
    except subprocess.TimeoutExpired:
        record['timed_out'] = True
        os.killpg(process.pid, signal.SIGTERM)
        try:
            code = process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            code = process.wait()
record.update(exit_code=code, seconds=round(time.monotonic()-start, 2),
              output_directory=str(output), output_exists=output.exists())
(EVIDENCE / (label + '.json')).write_text(json.dumps(record, indent=2)+'\n')
print(json.dumps(record, indent=2))
