const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const {createRequire}=require('node:module');
const root='/home/ganeshp8545/AyurPulse',mobile=path.join(root,'mobile-app');
const original=JSON.parse(fs.readFileSync('/tmp/medveda-day2/before/mobile-app/eas.json'));
const current=require(path.join(mobile,'eas.json')),app=require(path.join(mobile,'app.json')).expo;
const moduleObject={exports:{}};
vm.runInNewContext(fs.readFileSync('/tmp/medveda-day2/before/mobile-app/app.config.js','utf8'),{
 module:moduleObject,require:createRequire(path.join(mobile,'app.config.js')),process,__dirname:mobile});
const previous={...process.env},results=[];
try {
 for(const [name,profile] of Object.entries(original.build)) {
  assert.deepEqual(current.build[name],profile,name+' profile changed');
  process.env={...profile.env,EAS_BUILD_PROFILE:name,EAS_BUILD_PLATFORM:'android'};
  let oldConfig,newConfig,oldError,newError;
  try{oldConfig=moduleObject.exports({config:app})}catch(e){oldError=e.message}
  try{newConfig=require(path.join(mobile,'app.config.js'))({config:app})}catch(e){newError=e.message}
  assert.equal(newError,oldError,name+' error changed');
  assert.deepEqual(JSON.parse(JSON.stringify(newConfig??null)),JSON.parse(JSON.stringify(oldConfig??null)),name+' resolved config changed');
  results.push({profile:name,profile_identical:true,resolved_config_identical:true,expected_configuration_rejection:!!oldError});
 }
 assert.deepEqual(current.submit,original.submit);assert.deepEqual(current.cli,original.cli);
 fs.writeFileSync(path.join(root,'docs/audit/play-production-readiness-final/day-2-evidence/profile-preservation.json'),JSON.stringify({existing_profiles:results,submit_identical:true,cli_identical:true,new_profiles:Object.keys(current.build).filter(k=>!(k in original.build))},null,2)+'\n');
 console.log('PASS all '+results.length+' existing EAS profile values and resolved config/error outcomes equal baseline; submit/CLI unchanged');
} finally {process.env=previous}
