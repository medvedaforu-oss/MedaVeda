# REF-03 final deployment gate closure

30 November 2026 UTC. **Current production parity: PASS. Runtime compatibility: BLOCKED. Single-migration deployment readiness: BLOCKED. Unauthorized production changes: ZERO.**

The completed [minimum production deployment resolution](MINIMUM-PRODUCTION-DEPLOYMENT-RESOLUTION.md), verified reduced compatibility result, and owner's existing local independent reviewer sign-off are accepted. No completed audit, financial probe, concurrency test or regression suite was repeated. This report closes the current database parity and ledger-disposition questions. It cannot close the runtime gate from the available evidence. Production access has stopped; deployment and operational interruption remain unauthorized.

## 1. Authorization, target and verification boundary

Before database access, Supabase management `get_project(id="xbvenkfmesugrbjuufyw")` returned MedVeda, project/reference `xbvenkfmesugrbjuufyw`, organization/slug `wkqgfqmqukvhyyrlarzg`, region `ap-northeast-2`, status `ACTIVE_HEALTHY`, database host `db.xbvenkfmesugrbjuufyw.supabase.co`, management version `17.6.1.147`, PostgreSQL engine 17. **Target identity: PASS.** No other project was accessed.

Exactly **one production database request** followed identity verification. The [executed SQL](evidence/ref03-final-gate-closure/production-verification.sql) used `BEGIN READ ONLY`, transaction-local statement timeout **10s**, lock timeout **2s**, idle-in-transaction timeout **15s**, and `COMMIT`. The [returned metadata/configuration evidence](evidence/ref03-final-gate-closure/production-verification.json) records `transaction_read_only=on`, database/user `postgres`, PostgreSQL 17.6 and observation time **2026-11-30 12:47:42.823168 UTC**. These session limits describe this inspection only.

The request read catalog metadata, function definition hashes, migration metadata/digests, narrowly selected role settings and the singleton financial-policy projection. It retrieved no customer, identity, order, payment, balance or event payload rows and invoked no financial RPC. Stored migration SQL was not exported. No follow-up production query, Edge-source fetch, log query, provider request or operational action occurred. Local evidence comparisons and documentation preparation are the only subsequent work.

## 2. Gate 1 — current production parity: PASS

The [reproducible local comparison](evidence/ref03-final-gate-closure/compare-parity.py) compares the one production response with the successfully tested reduced baseline. [Normalized results](evidence/ref03-final-gate-closure/parity-comparison-normalized.json):

| Contract compared | Current result |
|---|---|
| Public function signatures and complete definition SHA256 | **171/171 match**, no missing or extra functions |
| Function owners, execution ACLs, volatility, definer mode and function settings | **171/171 match** |
| Relevant public relations, owner/ACL/RLS/options | **14/14 match** |
| Relevant columns, types, defaults and column privileges | **180/180 match** |
| Relevant constraints and validation state | **92/92 match** |
| Relevant indexes and valid/ready/unique state | **63/63 match** |
| Relevant triggers and enablement | **29/29 match** |
| Relevant RLS policies | **12/12 match** |
| Migration version/name/count/stored-statement SHA256 | **96/96 match** |
| Projected financial configuration | **Exact match**, one settings row |

Dependency metadata covers `profiles`, `orders`, `payments`, `purchases`, `referrals`, `referral_settings`, `wallet_ledger`, `wallet_credit_policy`, `wallet_credit_consumption`, `wallet_order_reservations`, `first_discount_reservations`, `first_purchase_identities`, `payment_captures` and `payment_compensations`. This is the relevant dependency comparison, not a new whole-project schema audit.

The [raw comparison](evidence/ref03-final-gate-closure/parity-comparison.json) records three representational function ACL differences: PUBLIC and owner entries appear in a different array order for `am_i_admin()`, `normalize_phone(text)` and `user_owns_chapter(text)`. Sorting the complete ACL entries establishes identical grants; none was omitted. The comparison also allows the previously documented qualification of the same `extensions.digest` index expression and excludes physical relation sizes. No definition, permission or constraint mismatch was waived.

### Exact reduced function contract

Hashes are SHA256 of UTF-8 `pg_get_functiondef`, separate from the migration-file hash.

| Function | Current and reduced-baseline SHA256 |
|---|---|
| `apply_referral_code(text)` | `59c80fa05438f5f7db799a17e876262ff9103d759b0c9799d79154426b920fe4` |
| `wallet_lock_order_parties(text)` | `3e671f9e73d369bbfee4a02e5a9b4d528120505d1459239937e279a520613e84` |
| `settle_play_purchase(uuid,text,text,text,text,timestamptz)` | `e71bc80013b88b151072c8fef6641be3479cdf2d7eb8a10f029b088a32ebf72f` |
| `finish_razorpay_compensation(text,uuid,text)` | `dbfd30f1a29df6f1218e4fea3d3aeb200996c6b5c67e437b7250138aabdd7181` |
| `prepare_razorpay_compensation(text,uuid,boolean)` | `baa28239537a7ad75e83207d1caf4699995b27fdb9800af280d7054990b9b659` |
| `settle_razorpay_payment(text,text,text,bigint,timestamptz)` | `3c66a0917216b543d76ca398c5c8682b88d79d104142602233fed3056faf1e1c` |
| `reverse_payment(text,text,boolean)` | `7b39e3392899b5edcf7ff9829b7910ceaa7abc4828f05e4ce77748f9c5895f9a` |
| `reverse_play_payment(text)` | `d66bf99d3b13abdd97fc5d8693ebf30807c81cd78f3f705c1a0bdd30c35dda30` |
| `reverse_refunded_capture(text)` | `0f209fd6689c4665076c12dd27961a9aeddce5bd64d87a94814e769dc96e897a` |

All nine functions retain owner `postgres`, VOLATILE, SECURITY DEFINER and their baseline search paths. The six direct helper callers remain preparation, the three reversal functions, Razorpay settlement and the original six-argument Play settlement. Hash equality links their complete retained definitions to today's hosted definitions without executing them. The broader textual scan also returns the existing purchase-ownership trigger function because its body explicitly mentions isolation; it is not a seventh direct helper caller. A textual scan does not enumerate external privileged transactions or dynamic callers.

Effective privileges were checked read-only, beyond explicit ACL comparison:

| Role | Attribution | Shared helper | Six-argument Play settlement | Compensation completion |
|---|---|---|---|---|
| anon | denied | denied | denied | denied |
| authenticated | allowed | denied | denied | denied |
| service_role | allowed | denied | allowed | allowed |

The existing compensation definition is accepted unchanged under the reduced contract. Its previously demonstrated expired-but-unreplaced null-refund retry behavior remains a separately classified recovery issue, not a new REF-03 dependency or an authorization to correct it.

### Dependencies and financial configuration

Installed attribution/anti-farming, Razorpay snapshot settlement, Fix 5 Wallet/provider wrappers, compensation fencing and both shared history/destination migrations match the retained ledger and current function hashes. REF-03 is absent, as expected. The seven preceding missing migrations remain absent and **excluded**: private payment tokens, Play token digest indexes, Play order lane isolation, worker crash retry fences, explicit test analytics isolation, financial retention review and admin policy fail-closed. The accepted reduced investigation demonstrated no intrinsic dependency on them; this verification found no new dependency.

Current policy remains: enabled; friend discount **15%, capped at INR 50**; referrer reward **INR 50 fixed**; **one-day hold**; **30-day expiry policy duration** under the existing availability-anchor implementation; Wallet maximum **70%**, eligible types `notes,notes_bundle`; application window **two days**; verified phone optional; maximum **five referrals per referrer**. Play checkout discount and Wallet redemption remain zero in the unchanged accepted settlement definitions. Product prices were not queried or changed. No default policy replaced production values.

## 3. Migration ledger discrepancy disposition — resolved for REF-03 selection

Today's direct equality check returns:

| Version | Hosted name | Stored statements |
|---|---|---|
| `20260801` | `razorpay_webhook_atomic_grant` | 12 |
| `20260801150000` | `razorpay_webhook_atomic_grant` | 12 |

`a.statements IS NOT DISTINCT FROM b.statements` is **true**. Both stored-statement SHA256 values are:

```text
fc164623a2cb2e087f37b8df7179f064fc1a29f6ef3a3d87edc7cdbded0d469d
```

All 96 ledger entries also match the [retained ledger baseline](../../medveda-master-production-release/PRODUCTION-MIGRATION-LEDGER-BASELINE.json) by version, name, statement count and digest. Version `20260801` therefore identifies the retained atomic-grant payload for this deployment's dependency selection. It does **not** identify local `20260801_auth_verified_identities.sql` as installed. Required profile schema and the tested functions already match without replaying that identity file.

Disposition: **accept the discrepancy as documented historical metadata; no repair and no replay required for REF-03**. Its historical origin and any independent identity backfill chronology remain unknown and outside this decision. Do not execute the identity file, profile backfills or either historical atomic migration; do not align the ledger to local filenames or use a broad migration push. An exact single-file runner must ignore filename-based historical reconciliation.

## 4. Gate 2 — runtime compatibility: BLOCKED

The accepted reduced READ COMMITTED tests remain PASS. They are not repeated here. In particular, their REPEATABLE READ negative control demonstrated late attribution despite the buyer guard; actual invocation isolation is a required condition, not an optional assurance.

| Runtime requirement | Evidence available | Precise missing evidence / disposition |
|---|---|---|
| Actual READ COMMITTED application invocation | Current metadata session/default are READ COMMITTED; no database/role isolation overrides returned; all 171 function settings match. Existing purchase-ownership trigger rejects non-READ-COMMITTED grants. | **BLOCKED:** no retained application-path observation proving isolation for authenticated attribution and service settlement/reversal/compensation, including paths that do not insert a successful purchase. Metadata isolation and the trigger alone do not prove this. |
| Transaction wrappers and role overrides | Current allowlisted role/database settings inspected; retained local callers use separate `.rpc(...)` requests; current stored helper callers match reviewed definitions. | **BLOCKED:** effective deployed PostgREST transaction/pre-request configuration, request-level overrides, current Edge/caller identity, direct privileged transaction entry points and multi-buyer ordering are not established. No returned SQL `pgrst` override is not proof that no environment-level hook exists. |
| Same-buyer waiting | Accepted reduced tests establish buyer guard before fresh eligibility/party reads, existing UUID-sorted Wallet locks, re-entry, rollback/timeout and unrelated-user behavior under READ COMMITTED. | **BLOCKED operationally:** no evidence bounds present production same-buyer wait plus processing within the actual request/lease budgets. No live contention or financial probe was authorized or attempted. |
| Effective request, statement and lock deadlines | Current role metadata: authenticated statement **8s**; anon **3s**; authenticator statement **8s**, lock **8s**; supabase_admin statement **0**. No service_role timeout override returned. Local attribution aborts at **15s**; shared Edge Supabase client sets no explicit RPC deadline. | **BLOCKED:** inherited/effective service-role request and statement/lock limits, gateway/Edge/client cancellation behavior and the complete processing budget are not proven. No service_role setting row does not mean unlimited time; metadata inspection's 10s/2s limits are unrelated. |
| Worker lease and retry compatibility | Current matching definitions give Play jobs and compensation **three-minute leases**. Existing completion uses lease identities and retry/park states, with an attempt-12 boundary and retry formula `least(3600,60*2^least(attempts-1,6))` seconds. Existing compensation dispatch fencing remains intact. | **BLOCKED:** current deployed worker revision/source, scheduling, worst-case processing time after added waiting, lease replacement/interrupted execution and retry capacity are not established. Lease length alone cannot establish compatibility. |
| Durable incoming event delivery | Retained Razorpay webhook source records authenticated event identifiers/hash before settlement, returns 503 on inbox failure and 500 on unresolved captured settlement; successful/durably disposed cases acknowledge. Current corresponding database definitions match. | **BLOCKED:** current ingress deployment and configured provider redelivery/retention horizon, all affected event types, replay ownership/capacity, and durable receipt/replay across a proposed drain are not proven. A database inbox definition and source comments do not prove end-to-end delivery or independent replay. |
| Timeout/interruption safety | Accepted local rollback/guard-timeout and compensation-fence tests pass; local attribution preserves pending code on transport failure. Worker source checks completion and uses retry/park paths. | **BLOCKED end to end:** no evidence establishes current deployed behavior through HTTP abort, lost response/ambiguous commit, process death and lease expiry. A client abort is not proof of server rollback; unknown completion requires reconciliation and idempotent retry. |

Additional current role metadata shows `supabase_auth_admin` idle-in-transaction timeout 60000ms; it supplies no proof about financial request deadlines. No role/global timeout was changed.

### Retained evidence used and its limits

- [Retained PostgREST configuration](../../play-production-readiness-final/phase-8-evidence/postgrest-config.json) projects exposed schemas, search path, row limit and pool. It does not establish actual request isolation, hooks, HTTP deadlines or every transaction wrapper.
- [Retained caller/source hashes](../../play-production-readiness-final/phase-9a-evidence/fresh-edge-source-hashes-normalized.json) link Razorpay webhook revision 56 and verification revision 74 to the local webhook/settlement source reviewed here. Webhook source SHA256 `1e061e4ec05891f665b29cb7cee9652b2f0828b3a78fbc147bea016481fefe0d` and shared settlement SHA256 `825c31653eb83abd62003ef0b0c43e78123c576ad13a7bf340d6439f5910f903` still match those retained source bytes. These are retained observations, not a current deployment bracket.
- The same retained record identifies compensation-worker revision 3 source SHA256 `a54ddcd9752b8339cc8552405624cd18c68a955d82f5c6076d5555540152fb01`; current local source is `07ce0b3bbcc55e5481d70f1558a79fa43bc1f1c20bbb6b79709c915e39740b3c`. The [retained Edge comparison](../../play-production-readiness-final/phase-8-evidence/edge-function-parity-matrix.json) also records Play-worker and compensation-worker drift. Therefore current local workers cannot substitute for deployed-worker evidence. This is not a request to deploy those workers or the missing crash-fence migration.
- [Retained schedule metadata](../../play-production-readiness-final/phase-8-evidence/hosted-jobs-corrected.json) showed minute compensation scheduling, disabled Play recovery schedules and 15-minute Wallet maturity. [Retained HTTP outcomes](../../play-production-readiness-final/phase-8-evidence/existing-http-outcome-projection.json) showed successful empty compensation sweeps (`processed=0`). Neither is proof of current activity or successful financial recovery under contention.
- Local [attribution transport](../../../../mobile-app/src/repositories/referralsRepository.ts), [pending-code retry handling](../../../../mobile-app/src/services/referralsService.ts), [webhook ingress](../../../../supabase/functions/razorpay-webhook/index.ts), [shared settlement](../../../../supabase/functions/_shared/settle.ts) and [compensation worker](../../../../supabase/functions/razorpay-compensation-worker/index.ts) explain intended handling. No live call was made to test them.

**Stop decision:** the available source and retained operational evidence cannot close these requirements. No further production verification or implementation change is attempted. No claim of universal deadlock freedom, sufficient throughput or safe operational interruption is made.

## 5. Gate 3 — exact single-migration preparation: BLOCKED

Only selected migration:

```text
supabase/migrations/20261129210503_ref03_transaction_coordination.sql
SHA256 2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878
```

The current file hash matches. Its bytes remain unchanged, including its historical proposal header. It replaces exactly attribution and the shared Wallet party helper within an explicit `BEGIN`/`COMMIT`; it includes no grants, settings writes, schema expansion, backfills or financial formula change. The reduced six-argument Play contract and existing compensation definition remain the approval baseline.

The following is a concrete **conditional envelope specification**, not a released executable runner. Gate 2 is blocked, so final execution-envelope validation and operational approval stop here. No disposable database was started and no deployment-envelope test is claimed. The earlier [atomic function/ledger workflow evidence](../../medveda-master-production-release/ledger-evidence-final/result.json) demonstrates the existing approach for other files; it does not validate a new REF-03 envelope.

### Atomic execution envelope and deadlines

1. After runtime closure and separate approval, identify one dedicated authenticated deployment connection to the verified project, operator, maintenance window and runner artifact. Read and hash the original candidate once; require the SHA256 above. Generate a reviewable envelope from that verified buffer; preserve the original file and both function statements exactly. No migration-directory discovery or broad push.
2. Use one transaction for preconditions, both replacements, the single new ledger entry and postconditions. Because the original file has its own transaction boundaries, **do not nest `BEGIN`, include its terminal `COMMIT` before the ledger INSERT, or assume a runner's outer transaction overrides it**. Deterministically extract only the verified outer transaction delimiters, retain all enclosed function bytes, and put them in the one envelope transaction. Record and review the generated envelope hash before execution.
3. Inside `BEGIN`, use transaction-local `lock_timeout='2s'`, `statement_timeout='30s'`, `idle_in_transaction_session_timeout='30s'`, and a PostgreSQL-17 transaction-wide `transaction_timeout='90s'`. Give the dedicated runner a 120s overall execution watchdog; expiry or connection loss means unknown outcome until read-only reconciliation. These are proposed deployment-session ceilings, not application timeout changes or a measured production budget. No global/role setting changes.
4. Acquire a bounded exclusive lock on `supabase_migrations.schema_migrations` to serialize competing ledger writers. Recheck current ledger schema/permissions for the chosen runner; require all **96** exact baseline version/name/statement-count/digest records and absence of `20261129210503`. Require the current pre-REF-03 function hashes/owners/ACLs/settings, relevant dependency metadata and financial-policy projection above. Stop on any drift, including another approved migration racing this one. Do not repair the baseline or adjust counts automatically.
5. Execute the two unchanged `CREATE OR REPLACE FUNCTION` statements. Write exactly one new ledger row: version `20261129210503`, name `ref03_transaction_coordination`, `statements` a one-element `text[]` containing the **entire original verified migration text**, including its original comments and transaction delimiters. That text is stored as evidence, not recursively executed. Its UTF-8 SHA256 must equal the approved file SHA256. Existing 96 ledger records stay byte-for-byte unchanged. Do not use conflict-ignore or update-on-conflict.
6. Before the sole `COMMIT`, assert both expected new definition hashes, preserved function attributes/privileges, all other function fingerprints unchanged, unchanged dependencies/settings, and the exact **97-row** ledger with only that addition. An assertion, ledger insertion or DDL error must abort everything. Use a runner that stops on the first SQL error and closes/rolls back the connection; no per-function commits or success after a timeout.
7. Required release evidence for the eventual runner is a local envelope-only verification of exact generation, success, repeat rejection, injected ledger-write failure rolling back **both** functions and ledger, and bounded failure. This is a small runner verification, not a repeat of the completed financial/regression suites. It has not been performed in this stopped gate-closure task.

The 30s statement timeout is per statement; the proposed 90s transaction timeout bounds the whole transaction. Transport loss around commit must never trigger an immediate second deployment. A committed migration plus ledger must first be reconciled using the postflight below. These proposed limits and runner semantics require the eventual concrete review, not inference from this document.

### Incoming events and transaction drain procedure

1. Name the operations owner, release operator, observer, approved window, maximum drain duration and escalation owner. Supply the missing current runtime/caller/deadline/delivery evidence before scheduling execution.
2. Document the existing durable authenticated receipt and replay path for captures, refunds, disputes, Play settlement/reversal and compensation, including delivery retention horizon, queue capacity, attempt/lease state, replay cursor and recovery owner. Acknowledge only durably retained or durably disposed events. Preserve identifiers, leases, dispatch fences and cursors; never mark unfinished work done. Hash-only receipt metadata must not be treated as a complete replay payload.
3. Specify an existing **separately authorized** mechanism that prevents new affected database execution while preserving incoming events and the protected purchase flow. No such mechanism is evidenced or approved here. If the window requires purchase disablement, worker pause, ingress loss or transaction termination, this request's scope cannot supply it; do not improvise an interruption.
4. Cover authenticated attribution; both provider settlement paths; payment/refunded-capture/Play reversals; compensation prepare/finish and all privileged/direct callers able to enter or prelock the same graph. Preserve unrelated Wallet processing and prove no omitted caller can cross the transition.
5. Wait for admitted work and its database transactions to commit or roll back naturally. Use the inventoried execution boundary and a deployment-time cutoff to verify no affected transaction admitted before that cutoff remains, no new affected work enters, and no affected advisory waiter remains. An aggregate zero-transaction snapshot alone cannot identify the covered request set or prove admission is closed. If precise attribution is unavailable, remain blocked; do not kill sessions.
6. Revalidate target, candidate hash and parity after drain and immediately before the atomic envelope. Abort the window on a missed deadline or drift. If no migration committed, return through the separately approved operations procedure after reconciling old definitions and retained events. If commit is uncertain, preserve events and reconcile first.

### Read-only postflight and resumption conditions

Postflight must use the same bounded read-only inspection pattern before any approved resumption and must require:

| Check | Required state |
|---|---|
| Attribution definition SHA256 | `b3b52263186eb6f8edec7fe67cf8f0f1e5739a1dc4b65987986e4d45e50121a7` |
| Helper definition SHA256 | `782e1249449a6cd6d5ea2f34a5c09b08fbaff0312cb3ecae746bc9e80b7f024c` |
| Both signatures, owners, ACLs, VOLATILE/SECURITY DEFINER/search paths | Preserved from current baseline |
| Other public functions | Remaining **169** complete hashes and attributes unchanged, including original six-argument Play and compensation hashes |
| Relevant dependencies and financial configuration | Exact equality with this verification |
| Ledger | Original 96 entries untouched; exactly one new entry, correct name/version/payload hash; total **97** |
| Split or ambiguous state | No resumption; retain evidence/events and reconcile, without automatic replay/repair |

Both old hashes with the original 96-entry ledger establish no committed REF-03 change. Both new hashes plus the exact 97-entry ledger establish the intended metadata outcome. Any mixed or other state requires investigation, never an automatic retry. No live financial RPC is part of postflight.

Resumption requires passing runtime evidence, a validated/approved exact envelope, proven drain, both-function/ledger postflight PASS and explicit authority for the actual resumption mechanism. First preserve/reconcile ambiguous in-flight outcomes and dispatch fences, then release retained execution through the established idempotent retry path. Do not reset attempts, extend leases, resend provider refunds or advance cursors to manufacture success.

Before approval, record numeric observation thresholds against a retained operational baseline: same-buyer wait/processing budget, timeout/error and deadlock deltas, retry age/throughput/capacity, lease replacement and parked-work escalation. Observe continuously through at least one full three-minute lease/reclaim cycle plus the configured retry interval applicable to retained work; confirm backlog decreases and every ambiguous outcome has an assigned reconciliation owner. This task has no measured baseline from which to invent safe thresholds or a sufficient total observation duration. Unexplained new timeouts, deadlocks, parked work, lost receipts or increasing retry age prevent further release under the approved procedure. No automatic rollback, ledger repair or financial DML is authorized.

REF-03 first would change the separately frozen Play path's expected counts from 96/97/98 to 97/98/99. Its old count guards must reject that state. Do not edit, bypass or execute those envelopes here; new Play envelopes and the separate analytics disposition require their own review. Google Play deployment remains outside this request.

## 6. Razorpay, Wallet and Referral preservation

| Protected system | Result for this task |
|---|---|
| Razorpay | **Preserved.** No provider access, configuration/source change, payment/refund request, webhook change or worker action. Accepted reduced database compatibility remains PASS. Additional waiting in the shared helper still needs the blocked runtime evidence. |
| Wallet | **Preserved.** No policy/formula, balance, ledger, reservation, maturity/expiry or price mutation. The future candidate adds only the reviewed buyer coordination before existing party locking. |
| Referral | **Preserved.** Local resolution/reviewer sign-off accepted; current financial settings match. No attribution/reward/backfill/history repair or production GO inferred. |
| Google Play Billing and pricing | **Preserved.** Original six-argument hosted contract accepted unchanged; no lane migration, endpoint/worker deployment, catalog/price change, standalone-test activation or purchase disablement. |

The [source preservation check](evidence/ref03-final-gate-closure/source-preservation.json) compares the task's 1,339-file protected implementation/configuration snapshot. Pre-existing working-tree changes remain intact. New repository artifacts are this report and its evidence directory only. No backup or APK/AAB work occurred.

## 7. Exact deployment approval request — conditional, not actionable now

> **After Gate 2 is closed and the exact envelope and operating procedure described here are concretely validated and reviewed**, approve installation of only `supabase/migrations/20261129210503_ref03_transaction_coordination.sql`, SHA256 `2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878`, on MedVeda project `xbvenkfmesugrbjuufyw`, organization `wkqgfqmqukvhyyrlarzg`. Use the reverified reduced 96-entry baseline, original six-argument Play definition SHA256 `e71bc80013b88b151072c8fef6641be3479cdf2d7eb8a10f029b088a32ebf72f` and unchanged compensation definition SHA256 `dbfd30f1a29df6f1218e4fea3d3aeb200996c6b5c67e437b7250138aabdd7181`. Approve the specifically identified operating window, durable event-preservation/admission/drain/resumption mechanism and observation thresholds only after those artifacts exist. Atomically install both function replacements and exactly one new migration-ledger record with the reviewed single-file envelope, 2s lock / 30s statement / 30s idle / 90s transaction bounds and 120s runner watchdog; require bounded read-only postflight before approved resumption. Accept the shared Razorpay/Wallet coordination effect and no financial-rule change. Stop on drift, timeout, SQL error, incomplete drain or ambiguous commit. This request excludes all seven preceding missing migrations, historical replay, ledger repair, identity backfill, Edge deployment, compensation correction, purchases disablement, worker pause/activation, provider requests/payments/refunds, settings/prices/catalog changes, financial DML/repair, backups, builds, session termination and rollback. Any operational mechanism needing an excluded action requires its own explicit authorization.

This is a recorded future approval request, not a request to approve deployment while evidence is missing. No deployment command or operational action was run.

## 8. Remaining blockers and stop record

1. **Actual invocation isolation and boundaries:** current authenticated/service application-path READ COMMITTED evidence; deployed gateway hooks/transaction settings; request overrides; complete relevant privileged/direct/multi-buyer caller ordering. The metadata session, current role settings and retained source are insufficient, as detailed in Gate 2.
2. **Deadline and recovery budget:** current deployed worker/source identity and effective HTTP/Edge/PostgREST/RPC/lock deadlines; bounded added-wait budget within the three-minute lease; cancellation, ambiguous-result, lease-reclaim and retry/park handling under the actual deployment. Retained worker drift prevents assuming local behavior.
3. **Delivery and safe transition:** verified existing incoming event durability/redelivery/retention and replay capacity; an identified permissible admission/drain/resumption mechanism, covered transaction inventory, operators/window and numeric observation thresholds. Empty historical sweeps and inbox schema are insufficient.
4. **Exact execution artifact:** after those operational facts are supplied, generate/review the specified REF-03-only atomic envelope and record its small local runner/ledger-rollback validation. Earlier other-migration envelopes do not prove this one, and the candidate's inner `COMMIT` must not precede ledger insertion. This preparation stops at the conditional specification because the runtime gate cannot close.

There is **no demonstrated missing preceding schema migration, ledger repair requirement or new implementation fix** for reduced REF-03. The blockers are the specific missing runtime/operational and final envelope evidence above. Work stops with Gate 1 PASS, Gate 2 BLOCKED and Gate 3 BLOCKED. Production writes, deployments, financial RPC invocations and operational interruptions: **ZERO. Unauthorized production changes: ZERO.**
