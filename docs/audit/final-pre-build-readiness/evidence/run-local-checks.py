"""Audit evidence only: selected offline checks; no builds or hosted access."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / 'checks'
OUT.mkdir(exist_ok=True)
ENV = {k: os.environ[k] for k in ('PATH', 'HOME', 'LANG', 'DENO_DIR', 'TMPDIR') if k in os.environ}
ENV.update(CI='1', EXPO_NO_DOTENV='1', EXPO_OFFLINE='1')
jobs = [
 ('mobile-types', ['node', 'node_modules/typescript/bin/tsc', '--noEmit'], 'mobile-app'),
 ('admin-app-types', ['node', 'node_modules/typescript/bin/tsc', '-p', 'tsconfig.app.json', '--noEmit'], 'admin-panel'),
 ('admin-node-types', ['node', 'node_modules/typescript/bin/tsc', '-p', 'tsconfig.node.json', '--noEmit'], 'admin-panel'),
 ('lint', ['node', 'tooling/node_modules/eslint/bin/eslint.js', 'mobile-app/App.tsx', 'mobile-app/src', 'admin-panel/src'], '.'),
 ('website-links', ['node', 'website/scripts/check-links.mjs'], '.'),
]
for name, file in [
 ('build-route-config', 'mobile-app/scripts/payment-provider-selftest.cjs'),
 ('production-profile-inputs', 'mobile-app/scripts/play-billing-tests/build-inputs.cjs'),
 ('current-disclosures', 'mobile-app/scripts/master-payment-disclosures-selftest.cjs'),
 ('razorpay-security', 'supabase/tests/razorpay-security-selftest.cjs'),
 ('razorpay-routing', 'supabase/tests/razorpay-routing-selftest.cjs'),
 ('wallet-terms', 'mobile-app/scripts/wallet-terms-selftest.cjs'),
 ('referral-account-isolation', 'mobile-app/scripts/final-referral-persistence-selftest.cjs'),
 ('release-contracts-negative-matrix', 'supabase/tests/play-release-contracts-selftest.cjs'),
 ('purchases-history', 'mobile-app/scripts/purchase-history-selftest.cjs'),
 ('purchases-navigation', 'mobile-app/scripts/medium-purchase-navigation-selftest.cjs'),
]:
 jobs.append((name, ['node', file], '.'))
jobs.append(('edge-typechecks-cached', ['deno', 'check', '--cached-only', '--config', 'supabase/deno.json'] +
 [str(p.relative_to(ROOT)) for p in sorted((ROOT/'supabase/functions').glob('*/index.ts'))] +
 ['supabase/workers/validate-note-pdf.ts'], '.'))

def run(job):
 name, cmd, cwd = job
 start = time.monotonic()
 log = OUT/(name+'.log')
 try:
  with log.open('w') as output:
   p = subprocess.run(cmd, cwd=ROOT/cwd, env=ENV, stdout=output, stderr=subprocess.STDOUT, timeout=180)
  result = dict(id=name, command=cmd, cwd=cwd, exit_code=p.returncode,
                seconds=round(time.monotonic()-start,2), log=str(log.relative_to(ROOT)))
 except subprocess.TimeoutExpired:
  result = dict(id=name, command=cmd, cwd=cwd, exit_code=None, timeout=True, log=str(log.relative_to(ROOT)))
 print(json.dumps(result), flush=True)
 return result

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 results = list(pool.map(run, jobs))
(OUT/'results.json').write_text(json.dumps(results, indent=2)+'\n')
raise SystemExit(1 if any(r.get('exit_code') != 0 for r in results) else 0)
