require("/home/ganeshp8545/AyurPulse/docs/audit/referral-system-deep-audit/remediation/evidence/harness/referral-node-network-guard.cjs");
const fs=require('node:fs'),path=require('node:path');
const old="/home/ganeshp8545/AyurPulse/docs/audit/referral-system-deep-audit/remediation/evidence", dest="/home/ganeshp8545/AyurPulse/docs/audit/referral-system-deep-audit/remediation/evidence/ref03-local-implementation";
const write=fs.writeFileSync; fs.writeFileSync=function(p,...args){if(typeof p==='string' && p.startsWith(old+'/') && !p.startsWith(dest+'/')){p=dest+'/'+p.slice(old.length+1); fs.mkdirSync(path.dirname(p),{recursive:true});}return write.call(this,p,...args);};
