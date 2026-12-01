"""Download logs only for the recorded approved build. Never starts a build."""
from pathlib import Path
import datetime
import hashlib
import json
import re
import sys
import urllib.request

evidence = Path(__file__).resolve().parent
state = json.loads((evidence / 'build-latest.json').read_text())
build = state['build']
assert build['id'] == '0e4074b0-0b68-47be-8030-c67cd88ba959'
assert build['app']['id'] == '2d642c70-8ec1-4d7b-a388-2f2f99e8a8df'
progress = '--progress' in sys.argv
label = next((arg.split('=', 1)[1] for arg in sys.argv if arg.startswith('--label=')), 'progress')
assert re.fullmatch(r'[a-z0-9-]+', label)
directory = evidence / (label + '-logs' if progress else 'cloud-logs')
directory.mkdir(exist_ok=True)
records = []
for index, url in enumerate(build['logFiles']):
    assert url.startswith('https://')
    target = directory / f'{index:03d}.log'
    with urllib.request.urlopen(url, timeout=60) as response:
        encoding = response.headers.get('Content-Encoding')
        content_type = response.headers.get('Content-Type')
        data = response.read()
    with target.open('xb') as output:
        output.write(data)
    records.append({'index': index, 'path': str(target.relative_to(evidence)),
                    'content_encoding': encoding, 'content_type': content_type,
                    'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
result = {'observed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'build_id': build['id'], 'status': build['status'], 'logs': records}
with (evidence / (label + '-log-manifest.json' if progress else 'cloud-log-manifest.json')).open('x') as output:
    json.dump(result, output, indent=2)
    output.write('\n')
print(json.dumps(result, indent=2))
