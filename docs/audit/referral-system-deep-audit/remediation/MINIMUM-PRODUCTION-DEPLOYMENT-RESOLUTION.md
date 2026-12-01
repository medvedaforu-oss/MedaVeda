# Minimum production deployment resolution — REF-03

30 November 2026 UTC. **Deployment readiness: BLOCKED. Unauthorized production changes: ZERO.**

**Independent deployment is feasible against the reconstructed retained database contract.** The exact approved REF-03 migration installs and passes execution tests without any of the seven missing preceding migrations. No additional schema prerequisite was demonstrated for REF-03. This removes the proposed broad dependency deployment as a requirement; it does not clear the outstanding production invocation, delivery, timeout and maintenance evidence or authorize deployment.

The owner's completed local remediation and independent review are accepted. This is a minimum backend compatibility investigation, not another application or Referral audit. All execution used a new disposable local PostgreSQL cluster. No production connection or connected-account database tool was used.

## 1. Candidate and unchanged financial configuration

Only candidate: `supabase/migrations/20261129210503_ref03_transaction_coordination.sql`.

```text
SHA256 2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878
```

Its approved bytes were not changed. It atomically replaces `apply_referral_code(text)` and `wallet_lock_order_parties(text)`, adding the shared buyer transaction guard before eligibility reads and party discovery. It contains no settings writes, grants, schema/backfill work or financial formula changes.

| Rule | Retained production value, preserved |
|---|---|
| Referrer reward | INR 50 fixed |
| Friend discount | 15%, maximum INR 50 |
| Reward hold | One day |
| Reward expiry policy duration | 30 days; existing implementation anchors expiry to actual first availability |
| Wallet redemption | 70% for eligible Notes, subject to existing balance/reservation/payable rules |
| Google Play checkout discount | Zero |
| Google Play Wallet redemption | Zero |

Also preserved: program enabled, eligible Wallet types `notes,notes_bundle`, two-day application window, optional phone verification disabled, and maximum five referrals per referrer. Existing rounding, minimum payable, pricing snapshots, identity retention, first-purchase qualification and refund/recovery formulas remain unchanged. Source defaults were not substituted for production values.

## 2. Exact reduced baseline and evidence provenance

Read the four requested REF-03 reports: [production preflight](REF-03-FINAL-PRODUCTION-PREFLIGHT.md), [deployment preparation](REF-03-LOCAL-DEPLOYMENT-PREPARATION.md), [local implementation report](REF-03-FINAL-LOCAL-IMPLEMENTATION-REPORT.md) and [resolution plan](REF-03-FINAL-RESOLUTION-PLAN.md). Reused the existing Google Play manifests and reconciled master-release deployment request.

The recent Referral preflight alone lacks the six-argument Play body. Older retained evidence supplies it, with a later hash bracket:

- [Phase 8 hosted definitions](../../play-production-readiness-final/phase-8-evidence/hosted-functions.json): 169 complete public definitions and ACLs.
- [Phase 9a catalog](../../play-production-readiness-final/phase-9a-evidence/function-catalog-decoded.json): corroborating retained definitions.
- [B-shared postflight](../../medveda-master-production-release/continuation/b-shared/postflight.json): 96 ledger entries and 171 public function fingerprints, including the same six-argument Play and compensation hashes.
- [96-entry production ledger baseline](../../medveda-master-production-release/PRODUCTION-MIGRATION-LEDGER-BASELINE.json): version/name, statement counts and digests; both shared RPC migrations already installed.
- Phase 8 retained public relations, columns, constraints, indexes, triggers and policies; the later shared additions are functions and match the postflight fingerprints.

Reconstruction replayed the retained 96-entry order into a fresh database using the repository Supabase platform stub and synthetic seed. For ledger version `20260801`, it replayed the atomic-grant file, not the conflicting local identity file. Both retained atomic entries were reconstructed. **The identity migration was never executed.** No profile backfill was extracted or executed separately. Historical migration DML encountered during fresh replay ran only against the newly created disposable schema, before synthetic users were seeded; no owner database or existing customer profiles were involved.

None of the seven missing migrations, nor REF-03, was in the baseline. Candidate clones received only the exact REF-03 file. [Replay inventory and server identity](evidence/minimum-production-resolution/instance.json) and [preparation transcript](evidence/minimum-production-resolution/prepare-disposable-transcript.json) identify every replayed file/hash and local operation. No synthetic production migration ledger was repaired or installed to conceal differences.

The replay naturally matches **all 171 retained public function definition hashes**, including owners and the retained execution grants. No hosted body needed substitution with another local definition. In particular:

| Contract | Exact retained SHA256 of `pg_get_functiondef` |
|---|---|
| Six-argument `settle_play_purchase(uuid,text,text,text,text,timestamptz)` | `e71bc80013b88b151072c8fef6641be3479cdf2d7eb8a10f029b088a32ebf72f` |
| `finish_razorpay_compensation(text,uuid,text)` | `dbfd30f1a29df6f1218e4fea3d3aeb200996c6b5c67e437b7250138aabdd7181` |
| Original `apply_referral_code(text)` | `59c80fa05438f5f7db799a17e876262ff9103d759b0c9799d79154426b920fe4` |
| Original `wallet_lock_order_parties(text)` | `3e671f9e73d369bbfee4a02e5a9b4d528120505d1459239937e279a520613e84` |

[Function reconciliation](evidence/minimum-production-resolution/hosted-definition-reconciliation.json), [baseline catalog](evidence/minimum-production-resolution/baseline-functions.json), [candidate catalog](evidence/minimum-production-resolution/candidate-functions.json).

The applicable public schema matches retained evidence: **68 relations, including 63 tables; 568 columns; 282 constraints; 196 indexes; 53 triggers; 54 policies**. Relation ownership/RLS/ACL and column privileges match too. Two representational differences were explicitly normalized: textual versus JSON-array policy roles, and qualification of the same `extensions.digest` index expression under the fixture search path. No constraint, grant or function-body mismatch was waived. [Raw comparison](evidence/minimum-production-resolution/baseline-schema-comparison.json), [normalized comparison](evidence/minimum-production-resolution/baseline-schema-normalized-comparison.json).

After REF-03, exactly two of the 171 public definitions differ; function signatures, owners, execution ACLs, volatility, SECURITY DEFINER and search paths are preserved. Relations, columns, constraints, indexes, triggers, policies and projected configuration are identical before/after. [Function delta](evidence/minimum-production-resolution/function-delta.json), [schema/configuration preservation](evidence/minimum-production-resolution/candidate-schema-config-preservation.json).

This reconstructs the **retained public financial database contract**, not an exact running hosted Supabase installation. The platform stub is not Auth/PostgREST, deployed Edge, provider delivery or real production traffic. Local PostgreSQL is 17.12; the retained hosted version is 17.6. Current hosted parity and operational behavior remain unverified. No exact current hosted reconstruction or production compatibility clearance is claimed across that missing evidence.

## 3. Fresh targeted execution results

[Machine-readable summary](evidence/minimum-production-resolution/summary.json). Every result below is fresh against the reduced baseline, rather than a reuse of the earlier 103-predecessor test result.

| Required coverage | Fresh outcome |
|---|---|
| Four original REF-03 IDs | 4/4 resolved in both configurations; exact original ID mappings retained |
| Candidate concurrency | **150/150 PASS per configuration; 300 groups total; zero deadlock errors** |
| Original race controls | Eight pre-fix reproductions per configuration; expected stale eligibility demonstrated |
| Rollback, guard timeout, unrelated-user independence | Eight additional controls per configuration PASS |
| Financial matrix | **21/21 PASS before and after REF-03 per configuration: 84 executions, zero before/after differences** |
| Additional lifecycle groups | Six per configuration PASS: duplicate settlement, cross-provider first purchase, maturity/expiry and code generation |
| Refund/reversal | Ten per configuration PASS, including pending, released, partly spent, fully spent, repeated reversal and concurrent refund/replay/maturity |
| Existing targeted SQL suites | Six suites on baseline and candidate PASS, including Razorpay compensation, snapshot retry, settlement recovery, limits, Wallet-off and returning-customer identity checks |
| Compensation and effective role controls | **39/39 contract groups PASS**, including the suites above |
| Final schema/configuration, lock order, isolation and separate Play investigation | **37/37 expected outcomes verified**, including the deliberately failing boundary controls described below |

Counts overlap and must not be added as independent assertions. The 150 groups consist of 120 original core groups plus 20 same-provider distinct-order and ten reciprocal-Wallet groups. Eight identical callbacks inside a duplicate group remain one group. Original negative controls, rollback/timeout/independence checks and financial lifecycle groups are separate.

The original four IDs are `CONC-ATTRIBUTION-AFTER-PURCHASE-1/2` and `CONC-DEFAULT-ATTRIBUTION-1/2`. Their fresh mappings preserve both valid serialization outcomes: attribution first produces one first-order marker/reward; settlement first makes later attribution return `already_purchased`. Razorpay and the original **six-argument** Play settlement both execute throughout the reduced-contract probes. No seven-argument compatibility shim was introduced. [Test mappings](evidence/minimum-production-resolution/test/original-four-mapping.json), [production mappings](evidence/minimum-production-resolution/production/original-four-mapping.json).

The 21 scenarios retain prices INR 5, 10, 49, 99, 199, 499 and 999 across Razorpay, Razorpay plus Wallet, and Play. The existing test configuration uses 10%/INR 100 discount, INR 50 reward, seven-day hold, no expiry and 50% Wallet. The production variant uses the observed 15%/INR 50 cap, INR 50 reward, one-day hold, 30-day duration and 70% Wallet. Price, discount, Wallet amount, cash payable, reward, pending and available fields agree with independent expected calculations and the corresponding unmodified reduced baseline.

For example, production INR 49 Razorpay checkout gives INR 7.35 friend discount and INR 41.65 payable without Wallet; Play remains INR 49 with zero discount/Wallet. The high-price scenarios exercise the INR 50 discount cap. A separate exact-production control verifies INR 50 pending reward, 86,400-second hold, 2,592,000-second policy duration, initially unset first-availability/expiry facts, and the five-referral cap. Refund fixtures deliberately exercise alternative existing hold states; concurrency barriers deliberately use cap 1000 or NULL. These are disposable test configurations, not changes to production policy.

[Financial command results](evidence/minimum-production-resolution/financial-commands.json), [test financial parity](evidence/minimum-production-resolution/test/financial-parity.json), [production financial parity](evidence/minimum-production-resolution/production/financial-parity.json), [contract results](evidence/minimum-production-resolution/contract-results.json), [final checks](evidence/minimum-production-resolution/final-check-results.json). Individual queries, outputs, expected errors and logs are in the same evidence directory.

Initial harness/environment failures are retained and excluded from successful counts: sandbox Unix-socket denial; a Path import and transcript argument error; PUBLIC ACL formatting; a newer test fixture referencing the absent lane column; an invalid referrer in an isolation control; and Play analytics assertions initially run alongside unrelated revenue fixtures. Only harness/fixture handling was corrected. The recovery suite's reduced copy removes lane-column fixture inputs only; its financial assertions remain intact. The final Play acceptance comparison uses a clean clone. No application SQL or financial expectation was weakened to obtain a pass.

## 4. Isolation, permissions and lock ordering

All positive concurrency tests run at **READ COMMITTED** with separate post-lock statements and VOLATILE functions. Blocked settlements acquire zero advisory locks before the buyer guard. Existing Wallet party locks remain UUID-sorted. Six direct helper callers exist in the retained baseline: Razorpay settlement, six-argument Play settlement, both payment reversals, refunded-capture reversal and compensation preparation. Completion enters through preparation/reversal. Their helper entry precedes their financial advisory and row locks; same-buyer nested calls re-enter the transaction guard. [Final check transcript](evidence/minimum-production-resolution/runner-final-checks-transcript.json).

Runtime checks deny direct helper execution to anon, authenticated and service_role; deny client settlement; enforce Play order ownership; and preserve existing definer callers. The metadata comparisons preserve ownership, ACLs, RLS, constraints and triggers, not just compilation.

A deliberate **REPEATABLE READ negative control** establishes a stale snapshot before another transaction settles, then successfully inserts late attribution despite the new guard. This is an observed isolation incompatibility outside the approved READ COMMITTED contract, not a successful safety test or a reason to change production isolation automatically. Production's metadata-session isolation is insufficient proof of actual gateway/worker invocation isolation.

Arbitrary privileged transactions that prelock rows/Wallets, change buyers, mutate attribution directly or batch buyers in inconsistent order remain outside the tested contract. Finite probes do not prove universal deadlock freedom, production throughput or sufficient request/lease budget.

## 5. Disposition of all seven missing migrations

| Missing migration | Actual purpose and minimum disposition |
|---|---|
| `20261126190100_private_payment_tokens.sql` | Separate token privacy correction. **Deferrable from REF-03**; excluded from the frozen remaining-Play request. No direct coordination dependency. |
| `20261126190200_play_token_digest_indexes.sql` | Required for the prepared Play opaque-token/storage contract. **Deferrable from REF-03**. A 3,840-character incompressible receipt reproduces the existing raw-index failure after REF-03; this is a separate Play prerequisite. |
| `20261127090000_play_order_lane_isolation.sql` | Required for prepared Play provenance, seven-argument settlement and standalone-test hold. **Deferrable from REF-03**, whose six-argument hosted caller passes. |
| `20261127120000_worker_crash_retry_fences.sql` | Separate worker recovery correction, including the compensation lease-expiry change. **Deferrable from REF-03**; do not modify compensation or install this mixed migration automatically. |
| `20261127121000_explicit_test_analytics_isolation.sql` | Separate analytics correction, dependent on the lane column. **Deferrable from REF-03**. Required in addition to the frozen two-Play-migration path if acceptance includes the existing complete test-analytics isolation suite; exact failure and minimum correction reproduced below. |
| `20261127131000_financial_retention_review_only.sql` | Separate retention-review infrastructure. **Deferrable from REF-03 and the minimum frozen Play path**; no retention/deletion policy is approved by it. |
| `20261127132000_admin_policy_fail_closed.sql` | Separate admin security correction. **Deferrable from REF-03 and the minimum frozen Play path**; not an eligibility/locking dependency. |

**Intrinsic missing REF-03 dependencies: NONE demonstrated.** Existing installed attribution/anti-farming, Razorpay snapshot settlement, Fix 5 Wallet/provider wrappers and compensation preparation supply the tested call graph. Both shared history/destination migrations are already installed and must not be reapplied. Neither the seven missing versions nor the identity migration is required merely to reproduce the latest local baseline.

## 6. Migration ledger discrepancy

The retained 96-entry ledger records both `20260801` and `20260801150000` as `razorpay_webhook_atomic_grant`. It records **12 statements for each**, identical statement MD5 `1e319f5043f977dc3b085482565c0255`, and identical stored-statement SHA256:

```text
fc164623a2cb2e087f37b8df7179f064fc1a29f6ef3a3d87edc7cdbded0d469d
```

This establishes equal retained stored-statement identities for the two atomic entries. The local `20260801_auth_verified_identities.sql` is a different payload, including a profile backfill. Version presence cannot identify that local file as installed. The later `20260919120000_multi_course_and_referrals.sql` explicitly documents that the identity migration had not run and supplies its needed profile columns/touch function itself. The reconstructed profile columns/triggers and all retained function hashes match without replaying identity.

**Required resolution:** treat version `20260801` as the retained atomic-grant entry during dependency selection; preserve the local-name discrepancy in deployment review and use an explicitly selected single-file runner. Do not use broad push/version alignment as authority to execute identity. Needed schema objects have separate retained evidence; identity backfill installation is not established and is not needed for this reduced contract.

Unknown: why/how both historical entries arose, their complete execution chronology, and whether any separate historical identity data backfill occurred. Stored ledger metadata is not proof of every historical execution or today's state. These unknowns do not justify ledger repair, identity replay or profile inspection/backfill. Any future history cleanup requires its own evidence and owner decision; it is not part of REF-03.

A minimal future read-only equality/count check for the two stored statement arrays is prepared with the bounded parity checks below. It has **not been executed**. No ledger repair is proposed.

## 7. Hosted compensation compatibility

**Verdict: compatible with REF-03 in the tested retained READ COMMITTED call contract; retain the hosted definition unchanged.** Its hash matches the older compensation migration, not the newer worker-crash migration. The existing compensation consumer suite passes on both baseline and candidate: cutoff, active lease, lease replacement, dispatch fencing, ambiguous retry, completion, original-entitlement preservation and client denial.

A forced new-guard timeout during preparation rolls back without setting the dispatch fence. Retrying after releasing the guard succeeds, repeated dispatch is denied, completion succeeds, and the original purchase survives compensation of the additional capture.

The missing null-refund `lease_until > now()` predicate is a **demonstrated existing drift**: an expired but unreplaced processing lease can still return true and move to pending with existing exponential backoff, or parked at attempt 12, clearing the lease. The same behavior reproduces before and after REF-03. That null-refund branch does not issue a provider refund, complete a financial reversal or grant access. A replaced lease ID is rejected. Non-null refund completion still enters the existing preparation validation and reversal path.

REF-03 adds waiting and can consume request/lease time; actual deployed retry/deadline compatibility remains an operational gate. No tested compensation regression requires adding the expiry predicate as a REF-03 prerequisite. Its correction remains a separate recovery decision; no compensation source, worker or guard was modified.

## 8. Protected-system preservation verdicts

- **Razorpay: PASS for reduced database compatibility.** Existing settlement, snapshot/retry, entitlement, capture compensation, refund and reversal cases pass. Checkout, webhook, verification, compensation bodies and formulas remain unchanged. Shared coordination can add waiting; production delivery/deadline clearance remains pending.
- **Wallet: PASS for reduced database compatibility.** Credit, redemption, reservations, limits, hold/maturity/expiry, consumption and reversal behavior passes. The helper guard is the only Wallet definition change. No balance, price or policy mutation is proposed.
- **Referral: PASS for reduced database compatibility.** Four original failures, attribution, first-purchase eligibility, identity retention, fixed reward and refund behavior pass with unchanged formulas. No historical repair, repricing or retroactive attribution/reward is proposed. Production Referral acceptance remains pending deployment.

[Source preservation](evidence/minimum-production-resolution/source-preservation.json): **1,107 pre-existing protected source/test/config/manifest files unchanged**. Earlier working-tree changes are preserved. No INR 1/INR 2 testing entries, production product prices or live catalog rows were inspected or mutated in this investigation; local synthetic price/tier fixtures are not catalog deployment.

## 9. Separate Google Play deployment path

Retain the [reconciled backend manifest](../../medveda-master-production-release/BACKEND-DEPLOYMENT-MANIFEST.txt), [remaining Play manifest](../../medveda-master-production-release/continuation/local-release/remaining-play-deployment/manifest.json), and [exact existing Play approval request](../../medveda-master-production-release/continuation/REMAINING-PLAY-DEPLOYMENT-APPROVAL-REQUEST.txt). They were not edited.

The frozen path still selects only these two schema files, followed by its four frozen Edge archives:

1. `20261126190200_play_token_digest_indexes.sql` — SHA256 `0c5b045228e1cc4cb57c68aeb5667b5e16db580da459bd64fba9b9cedc3d5aa5`.
2. `20261127090000_play_order_lane_isolation.sql` — SHA256 `bb2ffdcfc206cee2ef2879d26b9378775b8da9df7c0af26173590ccc07862451`.
3. `verify-play-purchase`, `create-play-order`, `play-payment-worker`, `sync-play-catalog`, in that order, using the existing exact archive/source hashes and JWT/cron-secret contracts. Edge deployment and worker activation remain separate approvals.

**REF-03 may precede this path.** Applying those exact two schema files after REF-03 in a disposable clone preserves both REF-03 definitions and the hosted compensation body. Lane and duplicate-settlement suites pass. Legacy unknown-lane orders remain unknown and are rejected by the new production wrapper; no provenance backfill was performed. Old creator/settler signatures become denial wrappers, so the retained G09 testing-client/receipt/callback/request-drain transition is still required.

**Additional isolated finding:** on a clean clone with just REF-03 plus those two Play migrations, `play_test_financial_isolation_checks.sql` reaches and fails `explicit paid test order inflated production revenue`. Its preceding financial-state, identity, referral, ownership, queue, replay and production-reward assertions pass. Adding only `20261127121000_explicit_test_analytics_isolation.sql` makes the unchanged complete suite pass. [Clean two-migration failure](evidence/minimum-production-resolution/play_test_financial_isolation_checks.sql.log), [full-suite pass with analytics correction](evidence/minimum-production-resolution/play-isolation-with-analytics.log), [expected-outcome record](evidence/minimum-production-resolution/final-check-results.json).

Thus the two-schema/four-Edge frozen deployment path is preserved, but it does not satisfy the complete test-analytics contract. If that acceptance is required, a separately reviewed/approved third schema change is the demonstrated minimum addition; the current frozen request excludes it. Do not silently add it or claim full-suite clearance from the two-migration path. It remains deferrable for independent REF-03.

The reduced six-argument hosted contract has no lane argument and does not itself establish standalone-test provenance isolation. REF-03 preserves that behavior; it cannot certify current legacy endpoint isolation. The prepared Play path must retain the existing standalone-test creation/settlement hold and prohibit shared Wallet/Referral/first-purchase effects. Do not activate standalone tests against shared settlement, infer historical lanes or introduce a compatibility bridge. Preserve zero Play checkout discount/Wallet redemption, INR 1/INR 2 testing entries, existing prices and Razorpay checkout.

**Envelope sequencing issue:** the frozen Play envelopes assume ledger counts 96 then 97, ending 98. If REF-03 ships first, the corresponding counts become **97 then 98, ending 99**. The existing count-guarded envelopes must reject that changed baseline. Prepare and locally verify new exact envelopes/parity expectations under the later Play approval; do not edit or bypass the frozen envelopes now. If the analytics correction is separately included after those changes, the expected count becomes 100. No manifest, envelope, Edge archive, catalog, schedule or build was changed here.

## 10. Exact minimum future deployment sequence

1. **No action in production now.** Retain the passing reduced contract and exact REF-03 hash. No preceding migration is selected for REF-03.
2. Obtain separately scoped bounded read-only verification authorization for MedVeda project `xbvenkfmesugrbjuufyw`, organization `wkqgfqmqukvhyyrlarzg`. Recheck identity and current ledger/function/ACL/schema/settings parity. [Proposed read-only SQL](evidence/minimum-production-resolution/PROPOSED-READ-ONLY-VERIFICATION.sql) is prepared only and has not run. It exports no customer rows or stored migration SQL and invokes no financial function.
3. Establish actual authenticated/service invocation READ COMMITTED, current deployed caller/source parity, effective request/statement/lease deadlines, durable retry delivery and additional privileged/multi-buyer transaction ordering. Metadata-session isolation and old source snapshots cannot substitute for that evidence. If unknown or incompatible, remain BLOCKED; do not change settings to manufacture parity.
4. Review and approve the exact deployment/ledger workflow and operating window, including drain of attribution and affected settlement/reversal/compensation execution, preservation of incoming events, proof that old affected transactions have ended, resumption authority and measurable observation criteria. No checkout shutdown, session termination or worker change is authorized by this report.
5. Under that later approval only, recheck SHA256 and install **only** the exact REF-03 transaction, both replacements together, with a single consistent new ledger entry. Expected retained version count is 96 before and 97 after if no intervening approved changes occurred. Use no broad push, earlier migration replay or nested/per-function commit assumption. Validate the runner/envelope atomically in a disposable fixture before approval.
6. Proposed deployment-session bounds remain lock timeout 2s, statement timeout 30s and idle-in-transaction timeout 30s, subject to owner review; do not alter role/global defaults. Error means abort both replacements. Ambiguous commit requires read-only reconciliation before any retry.
7. Perform bounded read-only postflight before approved resumption: both new function hashes, signatures, owner/ACL/security/search paths, unchanged reviewed callers/configuration and exact ledger addition. Expected new definition hashes are `b3b52263186eb6f8edec7fe67cf8f0f1e5739a1dc4b65987986e4d45e50121a7` for attribution and `782e1249449a6cd6d5ea2f34a5c09b08fbaff0312cb3ecae746bc9e80b7f024c` for the helper. Reconcile existing postflight expectations to this reduced six-argument/old-compensation baseline; the old full-baseline preflight must not demand unrelated migrations.
8. Resume and observe contention, errors and durable retries only through the approved procedure. Any rollback requires separate authorization, another drain and atomic replacement of both prior functions. No automatic rollback, financial repair, live payment/refund or formula change.
9. Consider Play separately through its retained approval path, corrected count/parity envelopes and explicit disposition of the analytics finding. No Play deployment is required to install REF-03 under the passing retained contract.

## 11. Exact approval requests and remaining evidence

The local reduced-contract investigation is complete. These are reviewable future requests, not permission questions or actions executed in this session.

**First, bounded read-only verification request:**

> Approve only target-identity verification and the prepared `PROPOSED-READ-ONLY-VERIFICATION.sql` against MedVeda `xbvenkfmesugrbjuufyw` / organization `wkqgfqmqukvhyyrlarzg`, with its read-only transaction and bounded timeouts. Approve review of specifically identified invocation/caller/deadline/retry configuration evidence necessary to establish the reduced READ COMMITTED contract. Stop on drift. This authorizes no financial RPC invocation, customer/profile export, production write, ledger repair, identity replay or profile backfill.

**Conditional minimum deployment request, for approval only after those gates pass:**

> Approve the reviewed maintenance/drain/event-preservation/resumption procedure and installation of only `20261129210503_ref03_transaction_coordination.sql`, SHA256 `2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878`, on MedVeda `xbvenkfmesugrbjuufyw`. The accepted baseline is the retained/reverified 96-entry contract with six-argument Play settlement and compensation definition SHA256 `dbfd30f1a29df6f1218e4fea3d3aeb200996c6b5c67e437b7250138aabdd7181`; none of the seven missing migrations is a prerequisite. Use the separately reviewed single-file atomic migration/ledger runner with bounded session timeouts, read-only postflight and approved observation. Stop on mismatch, timeout, error or ambiguous commit. This includes the shared Razorpay/Wallet coordination effect. It excludes other migrations, Edge deployment, compensation correction, settings/prices/catalog changes, financial DML/repairs, ledger repair, identity replay, backfills, live payments/refunds, worker activation, backup work, builds and rollback.

Remaining evidence is **current** hosted parity, actual invocation isolation and transaction wrappers, current external privileged/multi-buyer callers, effective timeout/lease and durable delivery behavior, and the concrete approved drain/deployment/resumption/observation workflow. The pending SQL alone cannot establish all of these. A separately reviewed exact migration-ledger runner is still needed; this report does not invent a deployable envelope or approve untested transaction semantics.

The ledger's retained meaning is sufficiently established for this reconstruction; its historical origin is unresolved and no repair is required for reduced REF-03. The compensation drift is tested and separately classified. The Play analytics finding and changed envelope counts require owner disposition in the separate Play path, not an expansion of REF-03.

**Final deployment readiness: BLOCKED. Reduced retained-database REF-03 compatibility: PASS.** The blocker is missing current operational/parity evidence and separate deployment approval, not a demonstrated need to deploy the seven missing migrations. Exact current hosted-platform reconstruction is not possible from retained metadata alone, so no current production GO is inferred.

The disposable cluster is [stopped](evidence/minimum-production-resolution/stop.json). Outside the new disposable test databases: production accesses, hosted migrations, Edge deployments, implementation changes, ledger repairs, database resets, live payments/refunds, checkout disablement, worker activation, backup work, configuration changes, catalog mutations and APK/AAB builds performed in this investigation: **ZERO**. Disposable financial configurations and synthetic catalog fixtures are recorded explicitly above. New repository artifacts are this report and its evidence directory. Work stops at this minimum compatibility investigation.
