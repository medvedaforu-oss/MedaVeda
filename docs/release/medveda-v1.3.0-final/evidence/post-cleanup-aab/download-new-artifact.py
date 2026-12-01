"""Download only the successful newly approved build; never overwrite an AAB."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import urllib.request
import zipfile

evidence = Path(__file__).resolve().parent
root = evidence.parents[4]
state = json.loads((evidence / 'build-latest.json').read_text())
build = state['build']
assert build['id'] == '0e4074b0-0b68-47be-8030-c67cd88ba959'
assert build['status'] == 'FINISHED'
assert build['appVersion'] == '1.3.0' and build['appBuildVersion'] == '18'
assert build['buildProfile'] == 'play-billing-production'
url = build['artifacts']['applicationArchiveUrl'] or build['artifacts']['buildUrl']
assert url.startswith('https://')
target = root / 'build/final-production/MedVeda-v1.3.0-18-production.aab'
assert not target.exists(), 'Never overwrite an existing artifact'
target.parent.mkdir(parents=True, exist_ok=True)
temporary = target.with_suffix('.aab.download')
digest = hashlib.sha256()
size = 0
request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(request, timeout=60) as response, temporary.open('xb') as output:
    assert response.headers.get('Content-Encoding') in (None, 'identity')
    expected_size = response.headers.get('Content-Length')
    while chunk := response.read(1024 * 1024):
        output.write(chunk)
        digest.update(chunk)
        size += len(chunk)
if expected_size:
    assert size == int(expected_size)
with zipfile.ZipFile(temporary) as archive:
    assert 'base/manifest/AndroidManifest.xml' in archive.namelist()
    assert archive.testzip() is None
os.link(temporary, target)  # Atomic exclusive creation; cannot replace a historical artifact.
temporary.unlink()
result = {'observed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'build_id': build['id'], 'download_url': url, 'local_path': str(target),
          'bytes': size, 'sha256': digest.hexdigest(), 'zip_integrity': 'PASS',
          'historical_artifacts_reused_or_overwritten': False, 'validation_only': True}
with (evidence / 'new-artifact.json').open('x') as output:
    json.dump(result, output, indent=2)
    output.write('\n')
print(json.dumps(result, indent=2))
