"""Fetch portable official Android inspection tools into /tmp, outside app inputs."""
from pathlib import Path
import hashlib
import json
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

directory = Path('/tmp/medveda-code18-aab-inspection-tools')
directory.mkdir(exist_ok=True)

def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'MedVeda-validation-inspection'})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()

metadata_url = 'https://api.github.com/repos/google/bundletool/releases/tags/1.18.3'
release = json.loads(fetch(metadata_url))
asset = next(a for a in release['assets'] if a['name'] == 'bundletool-all-1.18.3.jar')
jar = fetch(asset['browser_download_url'])
digest = hashlib.sha256(jar).hexdigest()
if asset.get('digest'):
    assert asset['digest'] == 'sha256:' + digest
jar_path = directory / asset['name']
with jar_path.open('xb') as output:
    output.write(jar)

repository_url = 'https://dl.google.com/android/repository/repository2-1.xml'
repository = ET.fromstring(fetch(repository_url))
package = next(e for e in repository if e.tag.endswith('remotePackage') and e.get('path') == 'build-tools;35.0.0')
archive = next(a for a in package.find('archives') if a.findtext('host-os') == 'linux')
complete = archive.find('complete')
url = 'https://dl.google.com/android/repository/' + complete.findtext('url')
data = fetch(url)
assert len(data) == int(complete.findtext('size'))
assert hashlib.sha1(data).hexdigest() == complete.findtext('checksum')
archive_path = directory / 'android-build-tools-35-linux.zip'
with archive_path.open('xb') as output:
    output.write(data)
with zipfile.ZipFile(archive_path) as archive_file:
    assert archive_file.testzip() is None
    for item in archive_file.infolist():
        assert not Path(item.filename).is_absolute() and '..' not in Path(item.filename).parts
    archive_file.extractall(directory / 'android-build-tools-35')
tools = directory / 'android-build-tools-35'
for name in ['zipalign', 'aapt2', 'apksigner']:
    for target in tools.rglob(name):
        target.chmod(target.stat().st_mode | 0o111)
result = {'bundletool': {'path': str(jar_path), 'version': '1.18.3',
                         'source': asset['browser_download_url'], 'sha256': digest,
                         'github_digest_verified': bool(asset.get('digest'))},
          'build_tools': {'version': '35.0.0', 'source': url,
                          'official_archive_size_and_sha1_verified': True,
                          'sha256': hashlib.sha256(data).hexdigest(),
                          'zipalign': str(next(tools.rglob('zipalign'))),
                          'aapt2': str(next(tools.rglob('aapt2')))},
          'application_inputs_modified': False}
evidence = Path(__file__).resolve().parent
with (evidence / 'inspection-tools.json').open('x') as output:
    json.dump(result, output, indent=2)
    output.write('\n')
print(json.dumps(result, indent=2))
