"""Measure packaged ELF segments and embedded Expo configuration in the new AAB."""
from pathlib import Path
import hashlib
import json
import struct
import zipfile

evidence = Path(__file__).resolve().parent
artifact = evidence.parents[4] / 'build/final-production/MedVeda-v1.3.0-18-production.aab'
records = []
configs = []
with zipfile.ZipFile(artifact) as archive:
    names = archive.namelist()
    for name in names:
        if name.startswith('base/lib/') and name.endswith('.so'):
            data = archive.read(name)
            assert data[:4] == b'\x7fELF'
            endian = '<' if data[5] == 1 else '>'
            bits = 64 if data[4] == 2 else 32
            if bits == 64:
                offset = struct.unpack_from(endian + 'Q', data, 32)[0]
                entry_size, count = struct.unpack_from(endian + 'HH', data, 54)
            else:
                offset = struct.unpack_from(endian + 'I', data, 28)[0]
                entry_size, count = struct.unpack_from(endian + 'HH', data, 42)
            segments = []
            for index in range(count):
                start = offset + index * entry_size
                kind = struct.unpack_from(endian + 'I', data, start)[0]
                if kind != 1:
                    continue
                if bits == 64:
                    file_offset, virtual_address = struct.unpack_from(endian + 'QQ', data, start + 8)
                    alignment = struct.unpack_from(endian + 'Q', data, start + 48)[0]
                else:
                    file_offset, virtual_address = struct.unpack_from(endian + 'II', data, start + 4)
                    alignment = struct.unpack_from(endian + 'I', data, start + 28)[0]
                segments.append({'alignment': alignment, 'file_offset': file_offset,
                                 'virtual_address': virtual_address,
                                 'compatible_16kb': alignment >= 16384 and (virtual_address - file_offset) % 16384 == 0})
            assert segments
            records.append({'path': name, 'abi': name.split('/')[2], 'bits': bits,
                            'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
                            'load_segments': segments,
                            'applicable_16kb': bits == 64,
                            'applicable_16kb_pass': bits != 64 or all(s['compatible_16kb'] for s in segments)})
        if name.startswith('base/assets/') and (name.endswith('/app.config') or name.endswith('/app.manifest')):
            data = archive.read(name)
            try:
                config = json.loads(data)
            except ValueError:
                continue
            filename = 'embedded-' + Path(name).name + '.json'
            (evidence / filename).write_text(json.dumps(config, indent=2) + '\n')
            configs.append({'entry': name, 'evidence': filename, 'sha256': hashlib.sha256(data).hexdigest()})
    js = archive.read('base/assets/index.android.bundle')
    result = {'artifact': str(artifact), 'abis': sorted({r['abi'] for r in records}),
              'native_library_count': len(records), 'native_libraries': records,
              'applicable_16kb_elf_status': 'PASS' if records and all(r['applicable_16kb_pass'] for r in records) else 'FAIL',
              'embedded_configs': configs,
              'configuration_asset_candidates': [n for n in names if n.startswith('base/assets/') and any(s in n.lower() for s in ['config', 'manifest', 'firebase'])],
              'test_asset_paths': [n for n in names if any(s in n.lower() for s in ['firebase-test/', '__tests__/', 'nonplay-test', 'isolated-test'])],
              'javascript': {'entry': 'base/assets/index.android.bundle', 'bytes': len(js),
                             'sha256': hashlib.sha256(js).hexdigest(),
                             'hermes_bytecode': js[:8] == bytes.fromhex('c61fbc03c103191f')},
              'scope': 'Static artifact compatibility measurements; real 16 KB device acceptance remains required.'}
(evidence / 'native-artifact-measurements.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k != 'native_libraries'}, indent=2))
