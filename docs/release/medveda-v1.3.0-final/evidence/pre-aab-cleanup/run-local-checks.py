"""Bounded existing local regressions only; no deployment/build/provider commands."""
import datetime
import json
import os
from pathlib import Path
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SCRIPTS = [
    'mobile-app/scripts/play-billing-tests/routing.cjs',
    'mobile-app/scripts/play-billing-tests/build-inputs.cjs',
    'mobile-app/scripts/firebase-config-selftest.cjs',
    'mobile-app/scripts/audit-firebase-profile-selftest.cjs',
    'mobile-app/scripts/android-release-selftest.cjs',
    'mobile-app/scripts/readiness-selftest.cjs',
    'mobile-app/scripts/release-payments-disabled-selftest.cjs',
    'mobile-app/scripts/razorpay-internal-test-selftest.cjs',
    'mobile-app/scripts/razorpay-live-testing-selftest.cjs',
    'mobile-app/scripts/navigation-lazy-selftest.cjs',
    'mobile-app/scripts/audit-navigation-selftest.cjs',
    'mobile-app/scripts/deep-link-selftest.cjs',
    'mobile-app/scripts/content-screens-selftest.cjs',
    'mobile-app/scripts/home-context-selftest.cjs',
    'mobile-app/scripts/medium-home-states-selftest.cjs',
    'mobile-app/scripts/medium-layout-accessibility-selftest.cjs',
    'mobile-app/scripts/quiz-input-selftest.cjs',
    'mobile-app/scripts/audit-remediation-streak-selftest.cjs',
    'mobile-app/scripts/startup-availability-selftest.cjs',
    'mobile-app/scripts/auth-state-race-selftest.cjs',
    'mobile-app/scripts/profile-save-selftest.cjs',
    'mobile-app/scripts/purchase-history-selftest.cjs',
    'mobile-app/scripts/search-owner-selftest.cjs',
    'mobile-app/scripts/final-offline-note-selftest.cjs',
    'mobile-app/scripts/push-lifecycle-selftest.cjs',
    'mobile-app/scripts/notification-routing-selftest.cjs',
    'mobile-app/scripts/sync-concurrency-selftest.cjs',
    'mobile-app/scripts/wallet-terms-selftest.cjs',
    'mobile-app/scripts/final-referral-persistence-selftest.cjs',
    'mobile-app/scripts/audit-remediation-export-selftest.cjs',
    'scripts/check-play-release-contracts.cjs',
    'scripts/p2-quality-selftest.cjs',
    'website/scripts/check-links.mjs',
    'website/scripts/content-sharing-selftest.cjs',
]
checks = []
for script in SCRIPTS:
    command = ['node', script]
    started = time.monotonic()
    log = HERE / (script.replace('/', '__') + '.log')
    timed_out = False
    with log.open('w') as output:
        process = subprocess.Popen(command, cwd=ROOT, stdout=output,
                                   stderr=subprocess.STDOUT, start_new_session=True,
                                   env={**os.environ, 'CI': '1', 'EXPO_OFFLINE': '1'})
        try:
            code = process.wait(timeout=120 if 'build-inputs' in script else 90)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGTERM)
            try:
                code = process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                code = process.wait()
    record = {'command': command, 'exit_code': code, 'timeout': timed_out,
              'seconds': round(time.monotonic() - started, 2), 'log': log.name,
              'status': 'PASS' if code == 0 and not timed_out else 'INCOMPLETE' if timed_out else 'FAIL'}
    checks.append(record)
    (HERE / 'regression-results.json').write_text(json.dumps({
        'observed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'checks': checks, 'sql_executed': False, 'live_provider_operations': 0,
        'cloud_builds': 0}, indent=2) + '\n')
    print(record['status'], script, flush=True)
