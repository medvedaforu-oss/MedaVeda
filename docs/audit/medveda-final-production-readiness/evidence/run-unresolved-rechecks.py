"""Selected offline release regressions. No hosted access, financial operations or builds."""
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / 'rechecks'
OUT.mkdir(exist_ok=True)
ENV = {k: os.environ[k] for k in ('PATH', 'HOME', 'LANG', 'DENO_DIR', 'TMPDIR') if k in os.environ}
ENV.update(CI='1', EXPO_NO_DOTENV='1', EXPO_OFFLINE='1')
jobs = [
    ('mobile-types', ['node', 'node_modules/typescript/bin/tsc', '--noEmit'], 'mobile-app', {}),
    ('lint', ['node', 'tooling/node_modules/eslint/bin/eslint.js', 'mobile-app/App.tsx', 'mobile-app/src', 'admin-panel/src'], '.', {}),
    ('admin-regressions', ['npm', 'test'], 'admin-panel', {}),
    ('manifest-selection', ['python3', 'supabase/tests/play_manifest_selection_test.py'], '.', {}),
    ('prepared-runner-guards', ['python3', 'supabase/tests/play_prepared_runner_test.py'], '.', {}),
    ('canonical-contracts', ['node', 'scripts/check-play-release-contracts.cjs'], '.', {}),
    ('contract-negative-matrix', ['node', 'supabase/tests/play-release-contracts-selftest.cjs'], '.', {}),
    ('build-inputs', ['node', 'mobile-app/scripts/play-billing-tests/build-inputs.cjs'], '.', {}),
]
for name in [
    'auth-state-race', 'auth-recovery', 'login-network', 'login-submit', 'password-recovery.test',
    'profile-save', 'startup-availability', 'route-validation', 'deep-link', 'load-resource',
    'search-owner', 'search-pagination', 'notes-entitlement', 'notes-open', 'pdf-lifecycle',
    'pdf-remote-retry', 'final-offline-note', 'offline-owner', 'question-papers-lifecycle',
    'question-papers-download', 'question-papers-sessions', 'question-papers-web-preview',
    'sync-concurrency', 'notification-inflight', 'notification-routing', 'quiz-timer', 'quiz-input',
    'purchase-history', 'medium-purchase-navigation', 'wallet-terms', 'master-payment-disclosures',
    'play-recovery-pagination', 'web-notes-document',
]:
    filename = name + ('.cjs' if name.endswith('.test') else '-selftest.cjs')
    jobs.append((name, ['node', 'mobile-app/scripts/' + filename], '.', {}))
for name in ['routing.cjs', 'verification.cjs', 'summary.cjs', 'restore-summary.cjs', 'backend.cjs']:
    jobs.append(('play-' + name, ['node', 'mobile-app/scripts/play-billing-tests/' + name], '.', {}))
jobs.append(('play-production-lifecycle', ['node', '--test', 'mobile-app/scripts/play-billing-tests/lifecycle.test.cjs'], '.', {'MEDVEDA_PLAY_TEST_ROUTE': 'production'}))
for name in ['razorpay-security', 'razorpay-routing', 'play-production-creation', 'play-verification',
             'play-payment-worker', 'play-consumption-guards', 'play-test-boundary', 'medium-upload-auth',
             'delete-account-rate-limit']:
    jobs.append((name, ['node', 'supabase/tests/' + name + '-selftest.cjs'], '.', {}))
jobs.extend([
    ('android-artifact-validator-fixtures', ['python3', 'mobile-app/scripts/android-bundle-validator-selftest.py'], '.', {}),
    ('website-links', ['node', 'website/scripts/check-links.mjs'], '.', {}),
    ('website-account', ['node', 'website/scripts/account-verified-selftest.cjs'], '.', {}),
    ('website-paper-catalog', ['node', '--experimental-strip-types', 'website/scripts/question-paper-catalog-selftest.mjs'], '.', {}),
    ('deno-content-security', ['deno', 'test', '--cached-only', '--config', 'supabase/deno.json', '--allow-read', '--allow-env',
        'supabase/tests/question-paper-access-test.ts', 'supabase/tests/question-paper-structure-test.ts',
        'supabase/tests/pdf-validation-test.ts', 'supabase/tests/upload-body-test.ts',
        'supabase/tests/note-pdf-hash-test.ts', 'supabase/tests/upload-note-pdf-test.ts'], '.', {}),
])


def run(job):
    name, command, cwd, extra = job
    started = time.monotonic()
    log = OUT / (name + '.log')
    try:
        with log.open('w') as output:
            result = subprocess.run(command, cwd=ROOT / cwd, env=dict(ENV, **extra),
                                    stdout=output, stderr=subprocess.STDOUT, timeout=600)
        record = dict(id=name, command=command, cwd=cwd, extra_env=extra, exit_code=result.returncode)
    except subprocess.TimeoutExpired:
        record = dict(id=name, command=command, cwd=cwd, extra_env=extra, exit_code=None, timeout=True)
    record.update(seconds=round(time.monotonic()-started, 2), log=str(log.relative_to(ROOT)))
    print(json.dumps(record), flush=True)
    return record


jobs = [j for j in jobs if j[0] in ('mobile-types', 'prepared-runner-guards', 'contract-negative-matrix', 'android-artifact-validator-fixtures')]
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
    results = list(pool.map(run, jobs))
(OUT / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
raise SystemExit(int(any(r['exit_code'] != 0 for r in results)))
