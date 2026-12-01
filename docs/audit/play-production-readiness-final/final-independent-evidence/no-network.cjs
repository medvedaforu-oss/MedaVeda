// Safety guard for audit subprocesses; synthetic VM fetch implementations remain available.
const fail = () => { throw new Error('AUDIT_NETWORK_DISABLED'); };
globalThis.fetch = fail;
for (const name of ['node:http', 'node:https']) {
  const mod = require(name); mod.request = fail; mod.get = fail;
}
const net = require('node:net'); net.connect = fail; net.createConnection = fail;
const tls = require('node:tls'); tls.connect = fail;
