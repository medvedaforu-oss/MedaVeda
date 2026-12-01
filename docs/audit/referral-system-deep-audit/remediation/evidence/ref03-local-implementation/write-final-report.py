"""Write a report only after all fresh automated acceptance results reconcile."""
import hashlib
import json
from pathlib import Path

ROOT = Path('/home/ganeshp8545/AyurPulse')
OUT = Path(__file__).resolve().parent
REPORT = OUT.parents[1] / 'REF-03-FINAL-LOCAL-IMPLEMENTATION-REPORT.md'
summary = json.loads((OUT / 'summary.json').read_text())
runtime = json.loads((OUT / 'runtime-verification.json').read_text())
meta = json.loads((OUT / 'instance.json').read_text())
source = json.loads((OUT / 'source-preservation.json').read_text())
assert summary['original_custom_pass'] == 52 and summary['sql_concurrency_groups_pass'] == 27
assert summary['candidate_concurrency_probes'] == 150 and summary['financial_differences'] == 0
assert meta['stopped'] and runtime['server_deadlock_errors'] == 12

REPORT.write_text(f"""# REF-03 final local implementation and verification

29 November 2026 UTC. The approved two-function correction is implemented in one new local migration and verified only in a newly created disposable PostgreSQL cluster. The owner's existing local database and all hosted databases remain untouched. **Unauthorized production changes: ZERO.**

**Automated implementation acceptance: PASS. Local Referral release sign-off: NO-GO pending the requested independent reviewer. Production Referral: NO-GO.** A separately authored catalog/security verifier passed, but it was executed and assessed by the primary agent. No second agent or human reviewer ran in this session. The asynchronous request to authorize one read-only review agent remains unanswered; session instructions prohibit spawning agents without an explicit delegation request. This report does not present same-agent verification as a separate reviewer.

## REF status and remaining defects

| Item | Fresh local disposition |
|---|---|
| REF-01 | Existing local fix preserved; original retry cases, targeted recovery/ownership cases and registration lifecycle pass |
| REF-02 | Existing local fix preserved; provider-aware offer, share and terms cases pass |
| REF-03 | Implemented locally; all four original failure mechanisms resolved in fresh candidate execution; 150 candidate concurrency groups pass |
| Confirmed unresolved local Referral P0 / P1 | 0 / 0 in the tested REF-01–03 scope; independent reviewer sign-off is still outstanding |
| Production REF-03 | Closure unverified; no deployment or hosted inspection performed |
| Broader Play/release gates | Unchanged: hosted parity/configuration, retained standalone/cutover/catalog holds, provider/native acceptance and release-owner gates are not cleared by this narrow change |

The prior NO-GO reports and experimental plan remain historical evidence. This report supersedes their unchanged-source REF-03 disposition only for this local migration candidate. It does not certify production or overall Play release readiness.

## Exact changed files and SQL

The only new application migration is [`supabase/migrations/20261129210503_ref03_transaction_coordination.sql`](../../../../supabase/migrations/20261129210503_ref03_transaction_coordination.sql). SHA256:

```text
2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878
```

The entire file is byte-identical to the candidate tested in the original 150 probes. Its retained proposal-only header preserves that identity; it is now a prepared local migration, with production deployment still unapproved. Before implementation, verified the proposal hash, matched both effective current definitions to the experiment's originals, and checked there was no later overriding definition. [Preimplementation verification](evidence/ref03-local-implementation/preimplementation-verification.json), [exact SQL diff](evidence/ref03-local-implementation/proposal.diff).

- `apply_referral_code(text)`: acquire the buyer's `referral-eligibility:<uuid>` transaction advisory guard after existing auth/rate/program checks and before eligibility reads.
- `wallet_lock_order_parties(text)`: discover the buyer, acquire the identical guard, then execute unchanged participant discovery and UUID-sorted Wallet locks.

No historical migration was modified. Across {source['files_checked']} existing implementation/test/configuration files, none changed or disappeared. The prepared Play review manifest at `docs/audit/play-production-readiness-final/day-2-evidence/play-remediation-manifest.json` received exactly one derived inventory entry: the new migration's hash. Every previous manifest input and contract is unchanged. The initial stale-manifest rejection and exact delta are retained. No test assertion or product configuration was edited. [Source preservation](evidence/ref03-local-implementation/source-preservation.json), [manifest delta](evidence/ref03-local-implementation/play-manifest-delta.json).

Other additions are this report, [deployment preparation](REF-03-LOCAL-DEPLOYMENT-PREPARATION.md), and the new `evidence/ref03-local-implementation/` directory containing runners, results, logs, metadata checks and hashes. [Exact artifact inventory](evidence/ref03-local-implementation/changed-files.json).

## Fresh verification

| Required execution | Final result |
|---|---|
| Candidate concurrency probes | 150/150 PASS; zero candidate deadlocks |
| Original custom scenarios | 52/52 PASS, including the original four REF-03 IDs |
| Four original REF-03 reproductions | Unmodified negative controls reproduced the defect; corrected attribution-first and settlement-first schedules pass; no original case removed |
| Financial calculation scenarios | 21/21 PASS; fresh baseline = candidate = retained baseline = original expected values; zero differences |
| Targeted client scenarios | 47/47 PASS |
| Original Node commands | 31/31 PASS |
| Original SQL/concurrency groups | 27/27 PASS; 414 named assertions PASS |
| Original Deno commands | 5/5 PASS; cached-only, no network permission |
| Supplementary client commands | 8/8 PASS, including registration lifecycle |
| TypeScript | Mobile `tsc --noEmit` PASS |
| Security/boundary groups | 10/10 PASS |
| Remaining prepared-migration compatibility | 6/6 additional SQL suites PASS |
| Separate catalog/source/ACL verifier | PASS; 177 public functions, 65 unchanged public fixture tables, seven direct helper callers |
| Prepared deployment metadata checks | Preflight and postflight PASS on disposable catalogs, ten function contracts each |
| Independent reviewer | PENDING explicit delegation authorization; no separate reviewer claim |

Counts overlap: the 21 calculations and 11 original client cases belong to the original 52; the four corrected races are mapped to candidate probes; the 160 simultaneous duplicate callbacks are within 20 concurrency groups. The complete [52-ID reconciliation](evidence/ref03-local-implementation/original-52-results.json), [probe results](evidence/ref03-local-implementation/probe-results.json), [30 supplementary groups](evidence/ref03-local-implementation/supplementary-results.json), [SQL results](evidence/ref03-local-implementation/sql/results.json), [test summary](evidence/ref03-local-implementation/summary.json) and individual command logs preserve the evidence.

A fresh private PostgreSQL 17.12 cluster replayed all 103 earlier migrations plus repository synthetic seed; the actual new migration was then installed in disposable candidate databases. No inherited credentials or connection targets were used. The server had no TCP listener, host authentication rejection, and a private canonical `/tmp` Unix socket. Synthetic tables/roles stand in for Supabase services; no real Auth gateway, PostgREST, provider or device acceptance is implied. The cluster is stopped. [Instance and stop state](evidence/ref03-local-implementation/instance.json).

Initial environment/harness failures are retained and excluded from successful counts: sandbox socket denial; CLI telemetry directory write denial, resolved using a private temporary CLI home; a two-query lock-observation race during an original negative control; TypeScript/outer runner deadlines; and the expected Play manifest invalidation after adding a migration. Ordinary harness observation deadlines were extended and its lock observation made atomic; explicit 100ms guard timeouts and two-second unrelated-user limits remained unchanged. Two original concurrency scripts hit their own subprocess deadlines under host memory pressure, including disposable cleanup; they were rerun alone with original internal deadlines and assertions unchanged. Final results include only completed passing executions. No SQL correction or financial assertion was changed in response to these failures.

## Razorpay, Wallet and financial preservation

The disposable function catalogs compare all 177 public definitions: exactly the two approved functions differ. Owners, execution ACLs, volatility, security mode and configured search paths are unchanged. Separate verification removes exactly the inserted guards/declaration and obtains byte-identical original function bodies. Relations, constraints, triggers, policies, relation privileges and all 65 public fixture tables match before/after. [Function comparison](evidence/ref03-local-implementation/function-preservation.json), [separate verifier](evidence/ref03-local-implementation/separate-review-results.json).

Razorpay checkout, verification, webhook, compensation worker, preparation/completion, capture handling and settlement/reversal function source is preserved. Its execution is affected through the approved shared helper: same-buyer transactions can wait on the new guard. Existing compensation dispatch fencing, rollback, retry and duplicate settlement scenarios pass. No live Razorpay call occurred.

Wallet credit/debit, reservation, redemption, balance, reward hold/maturity/expiry, recovery and reversal formulas are unchanged. Pending, released, partly spent and fully spent refund states and repeated reversals pass for both providers. No historical record or customer balance was read or changed. The only Wallet source difference is the explicitly approved coordination guard in `wallet_lock_order_parties`.

Price, discount, payable, Wallet amount, fixed reward, pending and available fields are exactly equal across all 21 fresh baseline/candidate calculations and retained expectations. Existing orders created before attribution retain their original zero-discount snapshot; no retroactive repricing or reward repair occurs. Synthetic settings are test inputs, not claimed production values. [Exact financial comparison](evidence/ref03-local-implementation/financial-parity.json).

## Concurrency and security conclusion

Both providers, both serialization outcomes, mixed-provider first purchases, duplicate attribution, eight simultaneous identical callbacks, distinct same-buyer orders, reciprocal Wallet parties, rollback, explicit guard timeout and unrelated-user independence pass. Candidate settlement waiters were observed holding zero granted advisory locks before guard acquisition.

The full server log has exactly 12 deadlock errors, all deliberately induced by the original, buyer-only and sorted-attribution negative controls (four each). All 150 corrected-candidate groups and subsequent financial/security suites completed without an additional deadlock. These negative controls are disclosed rather than counted as candidate success. [Runtime reconciliation](evidence/ref03-local-implementation/runtime-verification.json).

The separate verifier discovered all seven effective direct helper callers and confirmed the helper precedes their row/advisory locks. Nested calls use the same buyer and re-enter the transaction lock. Anonymous attribution, missing authenticated identity, direct helper access by anon/authenticated/service-role, and direct client settlement access were denied as expected. Existing RLS, ownership, uniqueness and tampering checks remain passing. No new grant or API surface was introduced.

The safety argument depends on READ COMMITTED snapshots and the reviewed call contract. Same-buyer contention, actual callback timeout/retry delivery, unreviewed privileged callers, incompatible multi-buyer transactions, and mixed old/new rollout require hosted preflight. The executed probes do not establish universal absence of every possible deadlock or production load capacity. A separate reviewer has not independently signed off these conclusions.

## Readiness and next approval

**Local automated candidate: PASS. Local Referral GO/NO-GO: NO-GO until the mandatory independent reviewer completes security and lock-order review. Production Referral GO/NO-GO: NO-GO**, also pending separately authorized hosted preflight, dependency/isolation/caller parity, coordinated drain, deployment and acceptance. There is no remaining demonstrated REF-03 failure in completed local automated testing.

The exact production deployment approval request, dependency order, hosted compatibility requirements, lock risks, read-only preflight/postflight and coordinated rollback conditions are in [deployment preparation](REF-03-LOCAL-DEPLOYMENT-PREPARATION.md). That request is for a later named target and does not authorize execution now. Missing preceding migrations must receive their own approvals; no broad migration push is approved.

No production/owner-local database changes, Edge deployment, settings changes, live payments/refunds, financial repair, backup work or final APK/AAB build occurred. Work stops with the local migration, automated evidence and deployment preparation; the read-only review-agent authorization question remains pending.
""")
artifacts = [REPORT, REPORT.with_name('REF-03-LOCAL-DEPLOYMENT-PREPARATION.md'),
             ROOT / 'supabase/migrations/20261129210503_ref03_transaction_coordination.sql',
             ROOT / 'docs/audit/play-production-readiness-final/day-2-evidence/play-remediation-manifest.json']
artifacts += sorted(p for p in OUT.rglob('*') if p.is_file() and p.name not in ['artifact-sha256.json', 'changed-files.json'])
rows = [dict(path=str(p.relative_to(ROOT)), sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
             disposition='updated derived inventory' if p.name == 'play-remediation-manifest.json' else 'new file') for p in artifacts]
(OUT / 'changed-files.json').write_text(json.dumps(rows, indent=2) + '\n')
(OUT / 'artifact-sha256.json').write_text(json.dumps({r['path']: r['sha256'] for r in rows}, indent=2) + '\n')
print('WROTE', REPORT)
