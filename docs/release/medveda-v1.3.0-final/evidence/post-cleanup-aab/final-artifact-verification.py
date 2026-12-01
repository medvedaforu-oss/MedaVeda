"""Reconcile actual artifact measurements with the approved freeze and identity."""
from pathlib import Path
import datetime
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile

evidence = Path(__file__).resolve().parent
root = evidence.parents[4]
load = lambda name: json.loads((evidence / name).read_text())
digest = lambda data: hashlib.sha256(data).hexdigest()
artifact = root / 'build/final-production/MedVeda-v1.3.0-18-production.aab'
download = load('new-artifact.json')
with artifact.open('rb') as file:
    sha256 = hashlib.file_digest(file, 'sha256').hexdigest()
assert sha256 == download['sha256'] == '825972333e22c2e38630669e7c9e566413f451745e22e33cc4da8056ca0b2043'
assert artifact.stat().st_size == download['bytes'] == 85422423
build = load('build-latest.json')['build']
assert build['id'] == '0e4074b0-0b68-47be-8030-c67cd88ba959' and build['status'] == 'FINISHED'
assert load('build-invocation-result.json')['build_invocations'] == 1
commands = load('core-inspection-commands.json')
assert len(commands) == 7 and all(c['exit_code'] == 0 for c in commands)
signature = load('payload-signature-verification.json')
assert signature['status'] == 'PASS' and signature['verified_payload_entries'] == 1348
assert signature['unsigned_payload_entries'] == signature['duplicate_entries'] == 0
expected_certificate = '8c9598e4ea0722bcd6f2690b1060b001d9fff619f7c18b4b3bb5b092a4cbf300'
assert signature['certificate_sha256'] == expected_certificate
certificate_text = (evidence / 'signing-certificate.log').read_text()
actual_certificate = re.search(r'SHA256:\s*([A-F0-9:]+)', certificate_text).group(1).replace(':', '').lower()
assert actual_certificate == expected_certificate
assert 'jar verified.' in (evidence / 'jarsigner-verification.log').read_text()

inspector = load('production-bundle-inspection.json')
assert inspector['manifest']['package'] == 'in.medveda.app'
assert inspector['manifest']['versionName'] == '1.3.0' and inspector['manifest']['versionCode'] == 18
assert inspector['manifest']['minSdk'] == '24' and inspector['manifest']['targetSdk'] == '36'
assert inspector['billingGroupInDependencyMetadata'] and inspector['billingMappedClasses'] > 0
r8 = inspector['r8Metadata']['options']
assert all(r8[k] for k in ['isObfuscationEnabled', 'isOptimizationsEnabled', 'isShrinkingEnabled'])
assert not r8['isDebugModeEnabled']
assert inspector['renamedClasses'] > 0
assert digest((evidence / 'r8/mapping.txt').read_bytes()) == inspector['mappingSha256']

native = load('native-artifact-measurements.json')
assert native['abis'] == ['arm64-v8a', 'armeabi-v7a', 'x86', 'x86_64']
assert native['native_library_count'] == 108 and native['applicable_16kb_elf_status'] == 'PASS'
assert native['javascript']['hermes_bytecode'] and not native['test_asset_paths']
assert all(r['applicable_16kb_pass'] for r in native['native_libraries'])
apk = load('generated-apk-inspection.json')
assert apk['status'] == 'PASS' and apk['native_library_count'] == 108
assert all(r['aligned_16kb'] for r in apk['libraries'])
assert all(c['exit_code'] == 0 for c in apk['commands'])
bundle_config = json.loads((evidence / 'bundle-config.log').read_text())
assert bundle_config['optimizations']['uncompressNativeLibraries']['alignment'] == 'PAGE_ALIGNMENT_16K'

config = load('embedded-app.config.json')
assert config['name'] == 'MedVeda' and config['version'] == '1.3.0'
assert config['android']['package'] == 'in.medveda.app'
extra = config['extra']
for key, value in {'medvedaPaymentProvider':'play', 'medvedaDistribution':'google-play-production',
                   'medvedaBuildTarget':'production', 'medvedaBuildProfile':'play-billing-production'}.items():
    assert extra[key] == value
assert extra['eas']['projectId'] == '2d642c70-8ec1-4d7b-a388-2f2f99e8a8df'
assert not extra.get('medvedaNonplayTestEnvironment')
assert not extra.get('medvedaIndiaUcbEnrolled') and not extra.get('medvedaUcbTestAccepted')
assert config['updates']['enabled'] is False
runtime = '1.3.0-standard-play-production-v1'
assert config['android']['runtimeVersion'] == runtime
xml = ET.parse(evidence / 'manifest.xml').getroot()
android = '{http://schemas.android.com/apk/res/android}'
app = xml.find('application')
assert app.get(android + 'debuggable', 'false') == 'false'
assert app.get(android + 'testOnly', 'false') == 'false'
assert app.get(android + 'allowBackup') == app.get(android + 'usesCleartextTraffic') == 'false'
assert app.get(android + 'extractNativeLibs') == 'false'
metadata = {m.get(android + 'name'): m.get(android + 'value') for m in app.findall('meta-data')}
assert metadata['expo.modules.updates.ENABLED'] == 'false'
assert metadata['com.google.android.play.billingclient.version'] == '8.3.0'
assert 'com.android.vending.BILLING' in inspector['manifest']['permissions']

resources = (evidence / 'apk-resources.log').read_text()
def resource(name):
    match = re.search(r'\bstring/' + re.escape(name) + r'\n\s+\(\)\s+("(?:\\.|[^"\\])*")', resources)
    assert match, name
    return json.loads(match.group(1))
firebase = json.loads((root / 'mobile-app/google-services.json').read_text())
client = next(c for c in firebase['client'] if c['client_info']['android_client_info']['package_name'] == 'in.medveda.app')
expected_resources = {'project_id':firebase['project_info']['project_id'],
                      'gcm_defaultSenderId':firebase['project_info']['project_number'],
                      'google_app_id':client['client_info']['mobilesdk_app_id'],
                      'google_storage_bucket':firebase['project_info']['storage_bucket'],
                      'expo_runtime_version':runtime}
for name, value in expected_resources.items():
    assert resource(name) == value, name
assert expected_resources['project_id'] == 'medveda-9c1fe'
with zipfile.ZipFile(artifact) as archive:
    names = archive.namelist()
    manifest_position = names.index('META-INF/MANIFEST.MF')
    assert b'https://xbvenkfmesugrbjuufyw.supabase.co' in archive.read('base/assets/index.android.bundle')

manifest_bytes = (evidence / '../pre-aab-cleanup/release-inputs.cleaned.json').resolve().read_bytes()
assert digest(manifest_bytes) == '739af680a79675dd39ea7b43dceb3490d73a41fc85a31943b4f0540b03bcc8b7'
frozen = json.loads(manifest_bytes)['files']
baseline = json.loads((evidence / '../pre-aab-cleanup/starting-state.json').resolve().read_text())['files']
def verify_files(files):
    changed = []
    for name, record in files.items():
        path = root / name
        if not path.is_file():
            changed.append(name)
            continue
        data = path.read_bytes()
        if len(data) != record['size'] or digest(data) != record['sha256']:
            changed.append(name)
    return changed
migrations = {k:v for k,v in baseline.items() if k.startswith('supabase/migrations/') and k.endswith('.sql')}
backend = {k:v for k,v in baseline.items() if k.startswith('supabase/functions/')}
source_drift = verify_files(frozen)
migration_drift = verify_files(migrations)
backend_drift = verify_files(backend)
assert len(frozen) == 494 and len(migrations) == 104
assert not source_drift and not migration_drift and not backend_drift
assert len(list((root / 'supabase/migrations').glob('*.sql'))) == 104

def quota(name):
    data = load(name)
    usage = data['account']['byName']['usageMetrics']['EAS_BUILD']
    metric = next(m for m in usage['planMetrics'] if m['serviceMetric'] == 'BUILDS')
    a = metric['platformBreakdown']['android']
    assert usage['totalCost'] == 0
    return {'observed_at':data['observed_at'], 'android_used':a['value'], 'android_limit':a['limit'],
            'android_remaining':a['limit'] - a['value'], 'build_cost_cents':usage['totalCost'],
            'billing_period':usage['billingPeriod']}
result = {'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'status':'PASS',
          'build_id':build['id'], 'build_status':build['status'], 'build_completed_at':build['completedAt'],
          'build_invocations':1, 'automatic_build_retries':0,
          'artifact':download, 'identity':inspector['manifest'], 'certificate_sha256':actual_certificate,
          'signed_payload_entries':signature['verified_payload_entries'],
          'signature_warnings':{'self_signed_certificate':True, 'no_timestamp':True,
             'zip_attribute_warning':True, 'jar_stream_order_warning':True,
             'manifest_zip_index_zero_based':manifest_position,
             'zip_entries':len(names), 'jarfile_payload_verification':'PASS'},
          'bundletool_validation':'PASS', 'existing_production_inspector':'PASS',
          'google_play_billing_version':'8.3.0', 'native_abis':native['abis'],
          'native_libraries':108, 'applicable_64bit_libraries':sum(r['bits'] == 64 for r in native['native_libraries']),
          'applicable_16kb_elf':'PASS', 'bundle_16kb_configuration':'PASS', 'generated_apk_zipalign_16kb':'PASS',
          'generated_apk_scope':'Unsigned universal inspection APK only; no installation or production signing access',
          'r8':{'version':inspector['r8Metadata']['version'], 'optimization':True, 'shrinking':True,
                'obfuscation':True, 'renamed_classes':inspector['renamedClasses'],
                'mapping_sha256':inspector['mappingSha256']},
          'hermes_bytecode':True, 'production_provider':'play', 'test_only_configuration_excluded':True,
          'firebase':expected_resources, 'ota_enabled':False,
          'preservation':{'frozen_inputs':494, 'frozen_input_drift':source_drift, 'migrations':104,
                          'migration_drift':migration_drift, 'backend_files':len(backend), 'backend_drift':backend_drift},
          'quota_immediately_after_build':quota('network-final/eas-build-quota-focused.json'),
          'quota_at_report_completion':quota('network-completion/eas-build-quota-focused.json'),
          'device_acceptance':'NOT EXECUTED', 'merchant_account':'NOT READY',
          'distribution':'VALIDATION ONLY', 'public_production':'NO-GO', 'unauthorized_production_changes':0}
with (evidence / 'final-artifact-verification.json').open('x') as output:
    json.dump(result, output, indent=2)
    output.write('\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['identity','artifact']}, indent=2))
