// Repository-only source/schema contract and reproducible review manifest.
// Does not connect to PostgreSQL, bundle, build, deploy, or certify SQL execution.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const ts = require('../mobile-app/node_modules/typescript');
const root = path.resolve(__dirname, '..');
const destination = 'docs/audit/play-production-readiness-final/day-2-evidence/play-remediation-manifest.json';
const endpoints = ['create-play-order','create-standalone-play-order','verify-play-purchase',
  'verify-standalone-play-purchase','play-payment-worker','sync-play-catalog','razorpay-compensation-worker','question-paper-access'];
const hash = text => crypto.createHash('sha256').update(text).digest('hex');
function balanced(text, start) {
  let depth = 1, quoted = false;
  for (let i = start; i < text.length; i++) {
    if (!quoted && text.slice(i,i+2) === '--') { i = text.indexOf('\n',i); if (i < 0) break; continue; }
    if (!quoted && text.slice(i,i+2) === '/*') { i = text.indexOf('*/',i+2); if (i < 0) break; i++; continue; }
    if (text[i] === "'") {
      if (quoted && text[i+1] === "'") { i++; continue; }
      quoted = !quoted;
    }
    if (!quoted) {
      if (text[i] === '(') depth++;
      if (text[i] === ')' && --depth === 0) return i;
    }
  }
  throw Error('Unbalanced SQL function signature');
}
function sqlDefinitions(read, names) {
  const definitions = new Map();
  for (const file of names.filter(n => /^\d{8,14}_.*\.sql$/.test(n)).sort()) {
    const filename = 'supabase/migrations/' + file, source = read(filename);
    const changes = [...source.matchAll(/create\s+(?:or\s+replace\s+)?function\s+public\.([a-z_0-9]+)\s*\(/gi)]
      .map(m => ({ offset: m.index, match: m, kind: 'create' }));
    for (const m of source.matchAll(/alter\s+function\s+public\.([a-z_0-9]+)\s*\(([^)]*)\)\s+rename\s+to\s+([a-z_0-9]+)/gi))
      changes.push({ offset: m.index, match: m, kind: 'rename' });
    for (const change of changes.sort((a,b) => a.offset-b.offset)) {
      const m = change.match;
      if (change.kind === 'rename') {
        const key = `${m[1]}(${m[2].replace(/\s/g,'').toLowerCase()})`, old = definitions.get(key);
        if (!old) throw Error(`Missing rename predecessor: ${key}`);
        definitions.delete(key);
        const renamed = { ...old, name: m[3], signature: `${m[3]}(${old.types.join(',')})`, renamed_by: filename };
        definitions.set(renamed.signature, renamed); continue;
      }
      let end; try { end = balanced(source, m.index+m[0].length); } catch { throw Error('Unbalanced SQL signature in '+filename+':'+m[1]); }
      const args = source.slice(m.index+m[0].length, end).replace(/--[^\n]*/g,'').split(',').map(v => v.trim()).filter(Boolean);
      // Play RPC declarations use simple named scalar/array inputs. Reject opaque
      // arguments in callers below rather than guessing PostgREST overloads.
      const parsed = args.map(arg => {
        const parts = arg.match(/^(?:(?:in|inout|out)\s+)?(\w+)\s+([\w.]+(?:\[\])?)(.*)$/i);
        return parts ? { name: parts[1], type: parts[2].toLowerCase(), optional: /\bdefault\b|=/.test(parts[3]) } : null;
      });
      if (parsed.some(p => !p)) continue;
      const header = source.slice(end+1), bodyMarker = /\bas\s+(\$[a-z_0-9]*\$)/i.exec(header);
      if (!bodyMarker) continue;
      const bodyStart = end+1+bodyMarker.index+bodyMarker[0].length;
      const bodyEnd = source.indexOf(bodyMarker[1], bodyStart);
      if (bodyEnd < 0) throw Error(`Unclosed function body: ${filename}`);
      const body = source.slice(bodyStart,bodyEnd);
      const name = m[1].toLowerCase(), types = parsed.map(p => p.type);
      const definition = { name, signature: `${name}(${types.join(',')})`, types,
        parameters: parsed, migration: filename, body_sha256: hash(body),
        security_definer: /security\s+definer/i.test(source.slice(end+1,bodyStart)),
      };
      definitions.set(definition.signature, definition);
    }
  }
  return definitions;
}
// Resolve only unambiguous const object spreads, such as the compensation
// worker's payment/lease identity. Dynamic or shadowed inputs remain denied.
function rpcArgumentKeys(input, ast, seen = new Set()) {
  if (!ts.isObjectLiteralExpression(input)) throw Error('Opaque RPC arguments');
  return input.properties.flatMap(property => {
    if (!ts.isSpreadAssignment(property)) {
      if (!property.name || !ts.isIdentifier(property.name) && !ts.isStringLiteral(property.name))
        throw Error('Opaque RPC argument name');
      return [property.name.text];
    }
    const expression = property.expression;
    if (!ts.isIdentifier(expression) || seen.has(expression.text)) throw Error('Opaque RPC argument spread');
    const bindings = [];
    function find(node) {
      if (ts.isIdentifier(node) && node.text === expression.text &&
          (ts.isVariableDeclaration(node.parent) && node.parent.name === node ||
           ts.isParameter(node.parent) && node.parent.name === node)) bindings.push(node.parent);
      ts.forEachChild(node, find);
    }
    find(ast);
    const binding = bindings[0];
    if (bindings.length !== 1 || !ts.isVariableDeclaration(binding) ||
        !ts.isVariableDeclarationList(binding.parent) || !(binding.parent.flags & ts.NodeFlags.Const) ||
        !binding.initializer) throw Error('Opaque RPC argument spread');
    return rpcArgumentKeys(binding.initializer, ast, new Set([...seen, expression.text]));
  });
}
function buildManifest(base = root, override = {}) {
  const read = name => override[name] ?? fs.readFileSync(path.join(base,name),'utf8');
  const migrationNames = fs.readdirSync(path.join(base,'supabase/migrations'));
  const definitions = sqlDefinitions(read,migrationNames), allSources = {}, functions = {};
  const config = read('supabase/config.toml');
  const policy = [];
  for (const name of endpoints) {
    const sources = {}, calls = [], tableColumns = {};
    function fromTable(node) {
      if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === 'from' && ts.isStringLiteral(node.arguments[0])) return node.arguments[0].text;
      if (ts.isCallExpression(node)) return fromTable(node.expression);
      if (ts.isPropertyAccessExpression(node)) return fromTable(node.expression);
      return null;
    }
    function visit(filename) {
      if (filename in sources) return;
      const text = read(filename); sources[filename] = hash(text); allSources[filename] = hash(text);
      const ast = ts.createSourceFile(filename,text,ts.ScriptTarget.Latest,true);
      function walk(node) {
        if ((ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) && node.moduleSpecifier &&
            ts.isStringLiteral(node.moduleSpecifier) && node.moduleSpecifier.text.startsWith('.')) {
          const rel = path.posix.normalize(path.posix.join(path.posix.dirname(filename),node.moduleSpecifier.text));
          if (!rel.startsWith('supabase/functions/')) throw Error('Import escapes function tree');
          visit(rel);
        }
        if (ts.isCallExpression(node) && node.arguments.length && ts.isStringLiteral(node.arguments[0]) &&
            ((ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === 'rpc') ||
             (ts.isIdentifier(node.expression) && node.expression.text === 'rpc'))) {
          const rpc = node.arguments[0].text, input = node.arguments[1];
          if (input && !ts.isObjectLiteralExpression(input)) throw Error(`Opaque RPC arguments: ${filename}:${rpc}`);
          const keys = input ? [...new Set(rpcArgumentKeys(input, ast))].sort() : [];
          const matches = [...definitions.values()].filter(d => d.name === rpc &&
            keys.every(k => d.parameters.some(p => p.name === k)) &&
            d.parameters.filter(p => !p.optional).every(p => keys.includes(p.name)));
          if (matches.length !== 1) throw Error(`RPC contract mismatch ${filename}:${rpc}(${keys.join(',')})`);
          if (['create_play_order','settle_play_purchase'].includes(rpc) && !keys.includes('p_order_lane'))
            throw Error(`Lane-less RPC call in ${filename}`);
          calls.push({ source: filename, rpc, arguments: keys, definition: matches[0] });
        }
        if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression)) {
          const table = fromTable(node.expression.expression), operation = node.expression.name.text;
          if (table && operation === 'select' && node.arguments[0] && ts.isStringLiteral(node.arguments[0])) {
            const columns = node.arguments[0].text.split(',');
            if (!columns.every(c => /^[a-z_][a-z_0-9]*$/.test(c))) throw Error('Opaque projection in '+filename);
            tableColumns[table] ??= new Set(); columns.forEach(c => tableColumns[table].add(c));
          }
          if (table && operation === 'update' && node.arguments[0] && ts.isObjectLiteralExpression(node.arguments[0])) {
            tableColumns[table] ??= new Set();
            node.arguments[0].properties.forEach(p => { if (!p.name) throw Error('Opaque update'); tableColumns[table].add(p.name.text); });
          }
        }
        ts.forEachChild(node,walk);
      }
      walk(ast);
    }
    visit(`supabase/functions/${name}/index.ts`);
    const stanza = new RegExp(`\\[functions\\.${name}\\]([\\s\\S]*?)(?=\\n\\[|$)`).exec(config);
    if (!stanza || !/verify_jwt\s*=\s*(true|false)/.test(stanza[1])) throw Error(`Unpinned JWT policy: ${name}`);
    const jwt = /verify_jwt\s*=\s*(true|false)/.exec(stanza[1])[1] === 'true';
    if (jwt !== !['play-payment-worker','sync-play-catalog','razorpay-compensation-worker'].includes(name)) throw Error(`Unexpected JWT policy: ${name}`);
    calls.sort((a,b) => JSON.stringify(a).localeCompare(JSON.stringify(b)));
    const ordered = Object.fromEntries(Object.entries(sources).sort(([a],[b]) => a.localeCompare(b)));
    functions[name] = { verify_jwt: jwt, source_sha256: ordered, bundle_sha256: hash(JSON.stringify(ordered)), rpc_calls: calls, table_columns: Object.fromEntries(Object.entries(tableColumns).sort().map(([t,c]) => [t,[...c].sort()])) };
    if (name.includes('standalone')) {
      const source = read(`supabase/functions/${name}/index.ts`);
      if (!/const STANDALONE_ISOLATION_HOLD = true;/.test(source)) throw Error('Standalone hard hold removed');
      policy.push({ function: name, standalone_shared_settlement: 'blocked_in_source' });
    }
  }
  const clients = [];
  for (const filename of ['mobile-app/src/repositories/purchasesRepository.ts','mobile-app/src/services/playBillingCore.ts','mobile-app/src/services/purchaseNavigation.ts']) {
    const source = read(filename), calls = [], edgeEndpoints = new Set();
    const ast = ts.createSourceFile(filename,source,ts.ScriptTarget.Latest,true);
    function walk(node) {
      if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === 'rpc' &&
          ts.isStringLiteral(node.arguments[0])) {
        const rpc = node.arguments[0].text, input = node.arguments[1];
        if (!input || !ts.isObjectLiteralExpression(input) || input.properties.some(p => !p.name)) throw Error('Opaque client RPC');
        const keys = input.properties.map(p => p.name.text).sort();
        const matches = [...definitions.values()].filter(d => d.name === rpc &&
          keys.every(k => d.parameters.some(p => p.name === k)) && d.parameters.filter(p => !p.optional).every(p => keys.includes(p.name)));
        if (matches.length !== 1) throw Error('Client RPC contract mismatch: '+rpc);
        calls.push({rpc,arguments:keys,definition:matches[0]});
      }
      if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 'authenticatedPost') {
        const selected = node.arguments[0];
        const alternatives = ts.isConditionalExpression(selected) ? [selected.whenTrue,selected.whenFalse] : [selected];
        for (const endpoint of alternatives) {
          if (!ts.isStringLiteral(endpoint) || !endpoints.includes(endpoint.text)) throw Error('Unknown client Play endpoint');
          edgeEndpoints.add(endpoint.text);
        }
      }
      ts.forEachChild(node,walk);
    }
    walk(ast); clients.push({source:filename,sha256:hash(source),rpc_calls:calls,edge_endpoints:[...edgeEndpoints].sort()});
  }
  const critical = ['create_play_order(uuid,text)', 'create_play_order(uuid,text,text)',
    'settle_play_purchase(uuid,text,text,text,text,timestamptz)',
    'settle_play_purchase(uuid,text,text,text,text,timestamptz,text)',
    'settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)', 'orders_play_lane_guard()'];
  const database_contracts = critical.map(sig => {
    const value = definitions.get(sig); if (!value) throw Error('Missing SQL dependency '+sig); return value;
  });
  const inputFiles = ['scripts/check-play-release-contracts.cjs','supabase/config.toml','supabase/deno.json','supabase/deno.lock',
    'supabase/play_catalog_cron_setup.sql','supabase/play_payment_cron_setup.sql',
    'supabase/operations/razorpay-compensation-scheduler.sql',
    '.github/workflows/ci.yml','supabase/tests/run-all.sh','supabase/tests/run-play-lane-checks.py',
    'supabase/tests/disposable-db-env.sh','supabase/tests/payment-concurrency.sh',
    'supabase/tests/play-settlement-concurrency-local.py','supabase/tests/play-worker-concurrency-local.py',
    ...['play_order_lane_checks.sql','play_test_financial_isolation_checks.sql',
      'play_duplicate_settlement_checks.sql','play_entitlement_snapshot_checks.sql',
      'play_terminal_recovery_checks.sql','play_payment_pg_checks.sql','private_purchase_history_checks.sql']
      .map(n=>'supabase/tests/'+n),
    'mobile-app/src/config/paymentProvider.ts','mobile-app/app.config.js','mobile-app/eas.json','mobile-app/scripts/play-build-config.cjs',
    'mobile-app/scripts/inspect-android-bundle.py','mobile-app/scripts/android-bundle-validator-selftest.py','mobile-app/scripts/payment-provider-selftest.cjs',
    'mobile-app/src/repositories/purchasesRepository.ts','mobile-app/src/services/playBillingCore.ts','mobile-app/src/services/purchaseNavigation.ts',
    'mobile-app/src/repositories/ordersRepository.ts','mobile-app/src/services/ports.ts','mobile-app/src/services/playBillingService.ts',
    'mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx',
    'mobile-app/scripts/play-recovery-pagination-selftest.cjs','mobile-app/scripts/web-notes-document-selftest.cjs', ...migrationNames.filter(n => /^\d{8,14}_.*\.sql$/.test(n)).map(n=>'supabase/migrations/'+n)];
  return { format: 1, status: 'LOCAL_REVIEW_ONLY', hosted_deployment_performed: false,
    sql_execution_verified: false, functions, clients, standalone_policy: policy, database_contracts,
    input_sha256: Object.fromEntries(inputFiles.sort().map(p => [p,hash(read(p))])) };
}
function checkManifest(manifest, base = root, override = {}) {
  const current = buildManifest(base, override);
  if (JSON.stringify(manifest) !== JSON.stringify(current)) throw Error('Play review manifest is stale; regenerate and review changed inputs');
  return current;
}
if (require.main === module) {
  try {
    if (process.argv.includes('--write')) {
      fs.writeFileSync(path.join(root,destination),JSON.stringify(buildManifest(),null,2)+'\n');
      console.log('WROTE local review manifest; SQL/runtime/hosted status stays unverified');
    } else {
      const manifest = checkManifest(JSON.parse(fs.readFileSync(path.join(root,destination),'utf8')));
      console.log(`PASS ${Object.keys(manifest.functions).length} dependency bundles/JWT policies and ${Object.values(manifest.functions).reduce((n,f)=>n+f.rpc_calls.length,0)} exact named RPC call contracts; SQL NOT EXECUTED`);
    }
  } catch { console.error('FAIL local Play manifest/schema contract; no hosted operation performed'); process.exitCode=1; }
}
module.exports = { buildManifest,checkManifest,destination };
