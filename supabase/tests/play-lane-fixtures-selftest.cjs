// Static contract guard only. Does NOT execute SQL or certify PostgreSQL behavior.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const dir = __dirname;
let calls = 0;
for (const name of fs.readdirSync(dir).filter(n => n.endsWith('.sql'))) {
  if (name === 'play_order_lane_checks.sql') continue; // intentional old-signature attacks
  const source = fs.readFileSync(path.join(dir, name), 'utf8');
  for (const match of source.matchAll(/public\.(create_play_order|settle_play_purchase)\(/g)) {
    if (source[match.index - 1] === "'") continue; // regprocedure ACL literal
    let depth = 1, quoted = false, count = 1, i = match.index + match[0].length;
    for (; i < source.length && depth; i++) {
      const c = source[i];
      if (c === "'") {
        if (quoted && source[i + 1] === "'") { i++; continue; }
        quoted = !quoted;
      }
      if (!quoted) {
        if (c === '(') depth++;
        if (c === ')') depth--;
        if (c === ',' && depth === 1) count++;
      }
    }
    assert.equal(depth, 0, `${name}: unbalanced call`);
    assert.equal(count, match[1] === 'create_play_order' ? 3 : 7, `${name}: stale ${match[1]} fixture`);
    calls++;
  }
}
const runner = fs.readFileSync(path.join(dir, 'run-all.sh'), 'utf8');
assert.match(runner, /python3 "\$here\/run-play-lane-checks.py"/);
for (const name of ['play-worker-concurrency-local.py','razorpay_compensation_consumer_checks','final_product_permissions_checks']) assert.ok(runner.includes(name), `missing suite ${name}`);
const prepared = fs.readFileSync(path.join(dir, 'run-play-lane-checks.py'), 'utf8');
for (const suite of ['play_order_lane_checks.sql','play_test_financial_isolation_checks.sql',
  'play_duplicate_settlement_checks.sql','play_entitlement_snapshot_checks.sql',
  'play_terminal_recovery_checks.sql','play_payment_pg_checks.sql','private_purchase_history_checks.sql']) assert.ok(prepared.includes(suite));
const ci = fs.readFileSync(path.join(dir, '../../.github/workflows/ci.yml'), 'utf8');
assert.match(ci, /--volume \/tmp\/medveda-ci-pg:\/var\/run\/postgresql/);
assert.match(ci, /PGHOST=\/tmp\/medveda-ci-pg .*supabase\/tests\/run-all.sh/);
const databaseJob = ci.slice(ci.indexOf('\n  database:'),ci.indexOf('\n  secrets-scan:'));
assert.match(databaseJob, /npm ci --prefix mobile-app --ignore-scripts/);
assert.match(databaseJob, /node scripts\/check-play-release-contracts.cjs/);
assert.match(databaseJob, /name: play-sql-results/);
const concurrency = fs.readFileSync(path.join(dir, 'play-settlement-concurrency-local.py'), 'utf8');
assert.match(concurrency, /play_runner\.local_environment\(/);
assert.match(concurrency, /env=local_env/);
console.log(`PASS ${calls} explicit-lane SQL fixture calls and runner/CI socket contracts (static only; SQL NOT EXECUTED)`);
