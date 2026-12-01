// Read-only installed EAS upload-rule enumeration; does not stage, upload or build.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '../../../../..');
const mobile = path.join(root, 'mobile-app');
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const record = filename => {const bytes = fs.readFileSync(filename); return {sha256: hash(bytes), size: bytes.length};};
(async () => {
  const {Ignore} = require('/usr/local/lib/node_modules/eas-cli/build/vcs/local');
  const ignore = await Ignore.createForCopyingAsync(mobile);
  const paths = [];
  function walk(directory, prefix = '') {
    for (const item of fs.readdirSync(directory, {withFileTypes: true})) {
      const rel = prefix + item.name;
      if (ignore.ignores(rel)) continue;
      if (item.isDirectory()) walk(path.join(directory, item.name), rel + '/');
      else {
        assert(item.isFile(), `Review non-regular upload input ${rel}`);
        paths.push('mobile-app/' + rel);
      }
    }
  }
  walk(mobile);
  const files = Object.fromEntries(paths.sort().map(file => [file, record(path.join(root, file))]));
  const originalFile = path.join(__dirname, '../release-inputs.json');
  const original = JSON.parse(fs.readFileSync(originalFile));
  const added = Object.keys(files).filter(p => !original.files[p]);
  const removed = Object.keys(original.files).filter(p => !files[p]);
  const modified = Object.keys(files).filter(p => original.files[p] && files[p].sha256 !== original.files[p].sha256);
  const proof = require('./import-removal-proof.json');
  assert.deepEqual(added, []); assert.deepEqual(removed, []);
  assert.deepEqual(modified.slice().sort(), proof.results.map(r => r.file).sort());
  for (const r of proof.results) assert.equal(files[r.file].sha256, r.after_sha256);
  const profile = require(path.join(mobile, 'eas.json')).build['play-billing-production'];
  Object.assign(process.env, profile.env, {EAS_BUILD_PROFILE: 'play-billing-production',
    EAS_BUILD_PLATFORM: 'android', NODE_ENV: 'production', CI: '1', EXPO_OFFLINE: '1', EXPO_NO_DOTENV: '1'});
  const {exp} = require(path.join(mobile, 'node_modules/@expo/config')).getConfig(mobile);
  assert.equal(exp.version, '1.3.0'); assert.equal(exp.android.package, 'in.medveda.app');
  assert.equal(exp.android.versionCode, undefined); assert.equal(profile.autoIncrement, false);
  assert.equal(exp.extra.medvedaPaymentProvider, 'play'); assert.equal(exp.updates.enabled, false);
  const configBytes = JSON.stringify(exp, null, 2) + '\n';
  fs.writeFileSync(path.join(__dirname, 'resolved-production-config.json'), configBytes);
  const previousConfig = fs.readFileSync(path.join(__dirname, '../resolved-production-config.json'));
  // Compare the same JSON representation on both sides: Expo's in-memory
  // object also contains undefined fields, which JSON cannot represent.
  assert.deepEqual(JSON.parse(configBytes), JSON.parse(previousConfig));
  assert.equal(hash(configBytes), hash(previousConfig), 'Resolved configuration bytes must match accepted evidence');
  const canonical = Object.entries(files).map(([p, r]) => `${p}\0${r.sha256}\0${r.size}\n`).join('');
  const manifest = {observed_at: new Date().toISOString(), status: 'CLEANED_LOCAL_INPUTS_FROZEN_BUILD_NOT_AUTHORIZED',
    profile: 'play-billing-production', version_name: '1.3.0', package: 'in.medveda.app',
    remote_version_source: true, remote_version_code_retained: 18,
    version_code_evidence: 'Owner-supplied verified remote versionCode 18; no remote read or write in cleanup',
    cloud_build_authorized: false, artifact: null, runtime_version: exp.android.runtimeVersion,
    ota_enabled: exp.updates.enabled, input_count: paths.length,
    source_tree_sha256: hash(canonical),
    aggregate_algorithm: 'SHA256(UTF8(concat sorted path + NUL + lowercase file SHA256 + NUL + decimal byte size + LF))',
    resolved_production_config_sha256: hash(configBytes),
    previous_manifest_sha256: hash(fs.readFileSync(originalFile)),
    previous_source_tree_sha256: original.source_tree_sha256,
    previous_aggregate_note: 'Original aggregate retained as published; new explicit canonical algorithm is independently documented. Per-file hash comparison is authoritative.',
    files};
  fs.writeFileSync(path.join(__dirname, 'release-inputs.cleaned.json'), JSON.stringify(manifest, null, 2) + '\n');
  const comparison = {before_count: Object.keys(original.files).length, after_count: paths.length,
    before_bytes: Object.values(original.files).reduce((n, r) => n + r.size, 0),
    after_bytes: Object.values(files).reduce((n, r) => n + r.size, 0), added, removed,
    modified: modified.map(p => ({file: p, before: original.files[p], after: files[p],
      reason: 'Only unused React default import removed; retained named import/module edge; 6 installed Expo/Babel comparisons per component'})),
    resolved_config_semantically_identical: true, resolved_config_sha256: hash(configBytes),
    previous_resolved_config_file_sha256: hash(previousConfig),
    manifest_file_sha256: hash(fs.readFileSync(path.join(__dirname, 'release-inputs.cleaned.json')))};
  fs.writeFileSync(path.join(__dirname, 'manifest-comparison.json'), JSON.stringify(comparison, null, 2) + '\n');
  console.log(JSON.stringify({input_count: paths.length, aggregate_sha256: manifest.source_tree_sha256,
    config_sha256: hash(configBytes), added: added.length, removed: removed.length, modified: modified.length}));
})().catch(e => {console.error(e); process.exitCode = 1;});
