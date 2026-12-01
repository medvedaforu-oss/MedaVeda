"""Run read-only validators against the exact newly downloaded AAB, sequentially."""
from pathlib import Path
import datetime
import json
import subprocess

evidence = Path(__file__).resolve().parent
root = evidence.parents[4]
artifact = root / 'build/final-production/MedVeda-v1.3.0-18-production.aab'
tools = json.loads((evidence / 'inspection-tools.json').read_text())
bundletool = ['java', '-Xmx384m', '-jar', tools['bundletool']['path']]
commands = [
    ('bundletool-validation', bundletool + ['validate', '--bundle=' + str(artifact)]),
    ('manifest', bundletool + ['dump', 'manifest', '--bundle=' + str(artifact), '--module=base']),
    ('bundle-config', bundletool + ['dump', 'config', '--bundle=' + str(artifact)]),
    ('signing-certificate', ['keytool', '-J-Xmx256m', '-printcert', '-jarfile', str(artifact)]),
    ('jarsigner-verification', ['jarsigner', '-J-Xmx384m', '-verify', '-verbose', '-certs', str(artifact)]),
    ('production-inspector', ['python3', str(root / 'mobile-app/scripts/inspect-android-bundle.py'), str(artifact),
        '--manifest', str(evidence / 'manifest.xml'), '--release-config', str(evidence / 'resolved-production-config.json'),
        '--output', str(evidence / 'production-bundle-inspection.json'), '--mapping-dir', str(evidence / 'r8'),
        '--expect-optimized', '--min-version-code', '17', '--play-production']),
    ('bundletool-build-apks-help', bundletool + ['help', 'build-apks']),
]
results = []
for label, command in commands:
    filename = 'manifest.xml' if label == 'manifest' else label + '.log'
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with (evidence / filename).open('xb') as output, (evidence / (label + '.stderr')).open('xb') as error:
        result = subprocess.run(command, cwd=root, stdout=output, stderr=error, timeout=300)
    record = {'label': label, 'command': command, 'started_at': started,
              'completed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'exit_code': result.returncode}
    results.append(record)
    (evidence / 'core-inspection-commands.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps({'label': label, 'exit_code': result.returncode}), flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)
