// Read-only verification of the accepted post-cleanup inputs. Never rewrites the freeze.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const root = '/home/ganeshp8545/AyurPulse';
const mobile = path.join(root, 'mobile-app');
const hash = b => crypto.createHash('sha256').update(b).digest('hex');
async function main() {
  const manifestBytes = fs.readFileSync(path.join(__dirname, '../pre-aab-cleanup/release-inputs.cleaned.json'));
  assert.equal(hash(manifestBytes), '739af680a79675dd39ea7b43dceb3490d73a41fc85a31943b4f0540b03bcc8b7');
  const manifest = JSON.parse(manifestBytes);
  const {Ignore} = require('/usr/local/lib/node_modules/eas-cli/build/vcs/local');
  const ignore = await Ignore.createForCopyingAsync(mobile);
  const paths = [];
  function walk(directory, prefix = '') {
    for (const item of fs.readdirSync(directory, {withFileTypes: true})) {
      const rel = prefix + item.name;
      if (ignore.ignores(rel)) continue;
      if (item.isDirectory()) walk(path.join(directory, item.name), rel + '/');
      else { assert(item.isFile(), rel); paths.push('mobile-app/' + rel); }
    }
  }
  walk(mobile);
  assert.equal(paths.length, 494);
  assert.deepEqual(paths.sort(), Object.keys(manifest.files).sort());
  const files = Object.fromEntries(paths.map(p => {
    const b = fs.readFileSync(path.join(root, p));
    const r = {sha256: hash(b), size: b.length};
    assert.deepEqual(r, manifest.files[p], 'Frozen input drift: ' + p);
    return [p, r];
  }));
  const aggregate = hash(Object.entries(files).map(([p,r]) => `${p}\0${r.sha256}\0${r.size}\n`).join(''));
  assert.equal(aggregate, 'd4e11bca77a4e4506071aeec22dd272ecb2c11ad4b712705234a845bbd3ac124');
  const eas = require(path.join(mobile, 'eas.json'));
  const profile = eas.build['play-billing-production'];
  assert.equal(eas.cli.appVersionSource, 'remote');
  assert.equal(profile.autoIncrement, false);
  assert.equal(profile.android.credentialsSource, 'remote');
  assert.equal(profile.android.buildType, 'app-bundle');
  assert.equal(profile.environment, 'production');
  Object.assign(process.env, profile.env, {EAS_BUILD_PROFILE:'play-billing-production',
    EAS_BUILD_PLATFORM:'android', NODE_ENV:'production', CI:'1', EXPO_OFFLINE:'1', EXPO_NO_DOTENV:'1'});
  const {exp} = require(path.join(mobile, 'node_modules/@expo/config')).getConfig(mobile);
  const configBytes = JSON.stringify(exp, null, 2) + '\n';
  assert.equal(hash(configBytes), '3b613cbdc958c4433e482a09744a561a670abf956ab66c491369bcd625356c37');
  assert.equal(exp.version, '1.3.0'); assert.equal(exp.android.package, 'in.medveda.app');
  assert.equal(exp.android.versionCode, undefined); assert.equal(exp.updates.enabled, false);
  assert.equal(exp.extra.medvedaPaymentProvider, 'play');
  assert.equal(exp.extra.medvedaDistribution, 'google-play-production');
  assert.equal(exp.extra.medvedaBuildTarget, 'production');
  assert.equal(exp.extra.medvedaBuildProfile, 'play-billing-production');
  assert.equal(exp.extra.eas.projectId, '2d642c70-8ec1-4d7b-a388-2f2f99e8a8df');
  assert.equal(require(path.join(mobile,'package.json')).version, '1.3.0');
  assert.equal(require(path.join(mobile,'package-lock.json')).version, '1.3.0');
  const firebase = require(path.join(mobile,'scripts/firebase-config.cjs')).validateFirebaseConfig(path.join(mobile,'google-services.json'),exp.android.package);
  fs.writeFileSync(path.join(__dirname,'resolved-production-config.json'), configBytes, {flag:'wx'});
  const result = {observed_at:new Date().toISOString(), status:'PASS', input_count:paths.length,
    total_bytes:Object.values(files).reduce((n,r)=>n+r.size,0), drift:0,
    manifest_sha256:hash(manifestBytes), aggregate_sha256:aggregate, config_sha256:hash(configBytes),
    profile:'play-billing-production', version_name:exp.version, package:exp.android.package,
    local_version_code_unset:true, remote_version_source:true, auto_increment:false,
    existing_remote_credentials:true, ota_enabled:false, firebase};
  fs.writeFileSync(path.join(__dirname,'local-preflight.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
  console.log(JSON.stringify(result,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
