const deny=()=>{throw new Error('REFERRAL_AUDIT_NETWORK_DENIED')};
for(const n of ['net','tls','http','https','http2','dgram']){const m=require(n);for(const k of ['connect','createConnection','request','get','createSocket'])if(typeof m[k]==='function')m[k]=deny;}
global.fetch=deny;global.WebSocket=class{constructor(){deny()}};
