// Resolve only the existing local production profile; no network or app execution.
const fs = require('node:fs');
const path = require('node:path');
const root = '/home/ganeshp8545/AyurPulse/mobile-app';
const profile = require(root+'/eas.json').build['play-billing-production'];
Object.assign(process.env, profile.env, {EAS_BUILD_PROFILE:'play-billing-production',
 EAS_BUILD_PLATFORM:'android', NODE_ENV:'production', CI:'1',
 EXPO_OFFLINE:'1', EXPO_NO_DOTENV:'1'});
const { getConfig } = require(root+'/node_modules/@expo/config');
const { exp } = getConfig(root);
const firebase = require(root+'/scripts/firebase-config.cjs').validateFirebaseConfig(root+'/google-services.json',exp.android.package);
const output = {observed_at:new Date().toISOString(),profile:'play-billing-production',
 profile_environment:profile.environment, channel:profile.channel,
 android_build:profile.android,autoIncrement:profile.autoIncrement,
 environment:profile.env,config:exp,firebase,
 versions:Object.fromEntries(['expo','react-native','metro','@expo/metro','@expo/metro-config',
  '@expo/metro-file-map','expo-iap'].map(name=>[
   name,require(root+'/node_modules/'+name+'/package.json').version])),
 node:process.version};
fs.writeFileSync(path.join(__dirname,'effective-production-config.json'),JSON.stringify(output,null,2)+'\n');
const metro = require(root+'/metro.config.js');
output.metro = {projectRoot:metro.projectRoot,watchFolders:metro.watchFolders,
 useWatchman:metro.resolver.useWatchman, maxWorkers:metro.maxWorkers,
 sourceExts:metro.resolver.sourceExts,assetExts:metro.resolver.assetExts,
 blockList:String(metro.resolver.blockList),
 fileMapCacheDirectory:metro.fileMapCacheDirectory,
 onDemandFilesystem:metro.resolver.unstable_onDemandFilesystem};
fs.writeFileSync(path.join(__dirname,'effective-production-config.json'),JSON.stringify(output,null,2)+'\n');
console.log(JSON.stringify({name:exp.name,package:exp.android.package,version:exp.version,
 runtime:exp.android.runtimeVersion,ota_enabled:exp.updates.enabled,metro:output.metro},null,2));
