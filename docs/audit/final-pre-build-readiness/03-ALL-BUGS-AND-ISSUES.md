# Consolidated issue register

The authoritative detailed register is [ISSUE-REGISTER.json](ISSUE-REGISTER.json). Each entry records classification, evidence, source lines, root cause, expected/actual behavior, user/security/financial/provider/build/submission impacts, minimum correction, effort, dependencies, approval, priority and disposition. Other reports reference these IDs instead of duplicating findings.

| ID | Severity and type | Evidence-based disposition |
|---|---|---|
| PB-01 | P2 confirmed local verification defect | SQL runner reads old manifest; reproduced before any DB connection. Canonical in-memory control accepts. Not fixed. |
| PB-02 | P1 existing saved integration blocker | Two Play migrations/four Edges remain pending; transition/lock/acceptance gates open. No new hosted check. |
| PB-03 | P1 existing saved catalog/configuration blocker | Zero eligible production products/tiers; exact predicate and Google authority unknown. INR5 is supported locally, not a proven price defect. |
| PB-04 | P2 confirmed documentation drift | Dated routing/testing instructions and paid-offline comment contradict current code. No runtime policy bypass demonstrated. |
| G01–G12 | P2 mandatory unverified acceptance | Twelve full gates open; evidence gaps are not twelve confirmed application defects. |

New application P0/P1: none established. Two operational P1 release blockers retained from the latest saved checkpoint. The previous FA-01 missing-RPC defect is **resolved at installation/contract metadata level**; its outstanding prescribed behavioral acceptance is tracked under G05, not counted again as a missing-backend bug. Zero newly implemented fixes, zero newly built artifacts, zero demonstrated exploit.

PB-01 reproduction:

```python
import runpy
module = runpy.run_path('supabase/tests/run-play-lane-checks.py')
module['checked_manifest']()
# ValueError: Stale local review manifest; no SQL executed
```

`run-play-lane-checks.py:16` points at the old root manifest. The current checker destination is `scripts/check-play-release-contracts.cjs:8`, under `day-2-evidence`. Four old hashes differ: `playBillingCore.ts`, `playBillingService.ts`, `check-play-release-contracts.cjs`, and `create-play-order/index.ts`. Changing only the manifest variable in an isolated interpreter, without changing code or the guard, accepts the canonical manifest. `run-all.sh:35` invokes this runner after building/seeding its local database; the runner then cannot reach its lane assertion suites and propagates a failure flag. Full CI was not executed. Do not say no fixture creation occurs in the whole parent runner.
