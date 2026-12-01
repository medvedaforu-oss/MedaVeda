"""Check an unsigned generated inspection APK; never sign, install or modify it."""
from pathlib import Path
import datetime
import hashlib
import json
import shutil
import struct
import subprocess
import zipfile

evidence = Path(__file__).resolve().parent
tools = json.loads((evidence / 'inspection-tools.json').read_text())
directory = Path('/tmp/medveda-code18-aab-inspection-tools')
target = directory / 'code18-universal.apk'
with zipfile.ZipFile(directory / 'code18-universal.apks') as archive:
    assert 'universal.apk' in archive.namelist()
    with archive.open('universal.apk') as source, target.open('xb') as output:
        shutil.copyfileobj(source, output)
results = []
for label, command in [
    ('zipalign-16kb', [tools['build_tools']['zipalign'], '-c', '-P', '16', '-v', '4', str(target)]),
    ('apk-resources', [tools['build_tools']['aapt2'], 'dump', 'resources', str(target)]),
    ('apk-badging', [tools['build_tools']['aapt2'], 'dump', 'badging', str(target)])
]:
    with (evidence / (label + '.log')).open('xb') as output, (evidence / (label + '.stderr')).open('xb') as error:
        result = subprocess.run(command, stdout=output, stderr=error, timeout=180)
    results.append({'label': label, 'command': command, 'exit_code': result.returncode})
    print(json.dumps({'label': label, 'exit_code': result.returncode}), flush=True)
    assert result.returncode == 0
libraries = []
with zipfile.ZipFile(target) as archive, target.open('rb') as file:
    for entry in archive.infolist():
        if not entry.filename.endswith('.so'):
            continue
        file.seek(entry.header_offset)
        header = file.read(30)
        filename_size, extra_size = struct.unpack_from('<HH', header, 26)
        offset = entry.header_offset + 30 + filename_size + extra_size
        compatible = entry.compress_type != zipfile.ZIP_STORED or offset % 16384 == 0
        libraries.append({'path': entry.filename, 'compression': entry.compress_type,
                          'data_offset': offset, 'aligned_16kb': compatible})
assert libraries and all(x['aligned_16kb'] for x in libraries)
with target.open('rb') as file:
    digest = hashlib.file_digest(file, 'sha256').hexdigest()
result = {'observed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'PASS', 'apk': str(target), 'unsigned_inspection_only': True,
          'installed': False, 'production_credentials_used': False,
          'bytes': target.stat().st_size, 'sha256': digest, 'commands': results,
          'native_library_count': len(libraries), 'libraries': libraries}
(evidence / 'generated-apk-inspection.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k:v for k,v in result.items() if k != 'libraries'}, indent=2))
