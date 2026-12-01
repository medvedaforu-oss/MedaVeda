# REF-03 final production preflight

30 November 2026 UTC. **Deployment readiness: BLOCKED. Unauthorized production changes: ZERO.**

The owner's current statement that REF-01, REF-02 and REF-03 are locally resolved and independently reviewed, with local Referral verdict GO, is accepted. Historical local reports that still describe pending review do not override that statement. This preflight does not repeat the full Referral audit, change any implementation, or establish production Referral GO. Production closure requires separately approved deployment and acceptance.

## 1. Target identity verification

Before any database access, Supabase management `get_project` returned:

| Attribute | Observed |
|---|---|
| Name | MedVeda |
| Project ID and reference | `xbvenkfmesugrbjuufyw` |
| Organization ID and slug | `wkqgfqmqukvhyyrlarzg` |
| State | `ACTIVE_HEALTHY` |
| Region | `ap-northeast-2` |
| Database host | `db.xbvenkfmesugrbjuufyw.supabase.co` |
| Management database version | `17.6.1.147`, PostgreSQL engine 17 |

**Target match: PASS.** Only that project was queried. No keys, credentials or customer records were requested.

One database request ran the prepared checks, adapted into one result object so all results were returned, plus the explicitly authorized ledger, hosted definitions/caller metadata and Referral-settings projection. It used `BEGIN READ ONLY`, transaction-local `statement_timeout='10s'`, `lock_timeout='2s'`, `idle_in_transaction_session_timeout='15s'`, and `COMMIT`. The result confirmed `transaction_read_only=on`, statement timeout 10s and lock timeout 2s. No durable setting changed.

**Stop condition:** the first snapshot exposed missing reviewed dependencies, a different Play caller signature, and a definition mismatch. Hosted inspection stopped immediately after that response. No follow-up database, log, Edge-source, provider or operational inspection was attempted. Unverified items below remain blockers rather than being inferred as passing.

## 2. Exact migration verification

Candidate: [20261129210503_ref03_transaction_coordination.sql](../../../../supabase/migrations/20261129210503_ref03_transaction_coordination.sql).

Expected and actual SHA256 are identical:

```text
2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878
```

**Hash: PASS.** All 104 files in the prepared [deployment inventory](evidence/ref03-local-implementation/deployment-inventory.json) also match their recorded local hashes. This checks local source identity; the migration ledger does not prove the contents of every installed migration.

The exact candidate contains an explicit `BEGIN`/`COMMIT` and replaces only `public.apply_referral_code(text)` and `public.wallet_lock_order_parties(text)`. It adds the shared buyer eligibility advisory transaction lock before eligibility reads and before fresh Wallet-party discovery, respectively. It contains no grants, configuration writes, financial DML, table changes or backfills. Its historical proposal header is retained in the approved bytes; no edit was made.

## 3. Current production Referral settings

Authoritative source: the singleton `public.referral_settings WHERE id=true`. Exactly one row was returned, projected only to the fields below. Monetary figures are INR under the existing implementation.

| Setting | Current production | Source default | Comparison |
|---|---|---|---|
| `enabled` | true | false | Different |
| `friend_discount_percent` | 15% | 10% | Different |
| `friend_discount_max` | ₹50 | ₹100 | Different |
| `referrer_credit_amount` | ₹50 fixed | ₹50 | Same |
| `credit_hold_days` | 1 day | 7 days | Different |
| `credit_expiry_days` | 30 days | NULL, no expiry | Different |
| `wallet_max_percent` | 70% | 50% | Different |
| `wallet_product_types` | notes, notes_bundle | notes, notes_bundle | Same |
| `apply_window_days` | 2 days | 2 days | Same |
| `require_verified_phone` | false | false | Same |
| `max_referrals_per_user` | 5 | NULL, unlimited | Different |

These are observed production settings, not proposed changes. Defaults come from `20260919120000_multi_course_and_referrals.sql`, `20260925100000_phase2_referral_config_and_product_type.sql`, `20260927120000_batch3_referral_hardening.sql` and `20260927130000_batch3b_antifarming.sql`.

The existing source policy applies the configured friend percentage to the selling price, rounds it, caps it, and preserves at least ₹1 cash payable. Wallet redemption is limited to the configured share of the eligible post-discount price, available credit and reservations. It is not a cash withdrawal. The expiry implementation records the credit policy at grant and anchors expiry to actual first availability; production currently configures a 30-day duration. Those policy descriptions come from the reviewed local implementation; individual credit policy rows and balances were not retrieved.

Provider rules from the reviewed source: Razorpay supports the configured friend discount and eligible Wallet spend; Play checkout requires zero friend discount and zero Wallet spend, while a qualifying production Play first purchase can create the fixed referrer reward. Both providers use the existing first-purchase/identity checks; phone verification is optional and currently disabled by configuration. The prepared Play lane wrapper rejects standalone-test settlement from shared financial state and requires explicit production provenance.

**Provider-specific hosted eligibility: PARTIALLY VERIFIED / NOT CLEARED.** The matching Razorpay settlement wrapper and attribution body were retrieved. The complete hosted pricing/legacy reward chain was not inspected, and the prepared Play lane wrapper is missing. The currently exposed six-argument Play caller was discovered only as metadata. Its body and current deployed Edge behavior were not fetched after the stop condition. Source rules must not be represented as complete proof of current hosted Play eligibility or test isolation.

## 4. Installed and missing dependencies; migration ledger

The ledger returned **96 entries**. Against the 104-file prepared inventory, 96 versions are present and eight absent: seven preceding prepared migrations plus REF-03 itself. No hosted-only version was found. One present version has a conflicting name, detailed below. The complete observed version/name ledger is retained in Appendix B.

Relevant installed versions include:

- `20260927130000_batch3b_antifarming`: participant definition matches.
- `20261104100000_razorpay_snapshot_discount_retry`: ledger present; retained settlement implementation is a transitive dependency, not separately re-inspected.
- `20261114090000_fix5_wallet_expiry_facts`: ledger present; helper and matching provider wrappers observed.
- `20261126084815_razorpay_compensation_consumer_fence`: ledger present; preparation matches, completion differs from the later tested baseline.
- `20261126190000_private_purchase_history`: ledger present.
- `20261127130000_purchase_content_destinations`: ledger present.

**Missing preceding prepared dependencies — none applied:**

| Version and file | Relevance to the tested preparation |
|---|---|
| `20261126190100_private_payment_tokens.sql` | Prepared payment-token privacy boundary |
| `20261126190200_play_token_digest_indexes.sql` | Prepared receipt/token constraints |
| `20261127090000_play_order_lane_isolation.sql` | Expected seven-argument Play wrapper and restricted internal settlement; both absent |
| `20261127120000_worker_crash_retry_fences.sql` | Expected compensation completion definition and worker crash recovery |
| `20261127121000_explicit_test_analytics_isolation.sql` | Prepared analytics/test isolation |
| `20261127131000_financial_retention_review_only.sql` | Prepared retention-review metadata |
| `20261127132000_admin_policy_fail_closed.sql` | Prepared admin policy boundary |

These are missing members of the reviewed/tested deployment order. They are not all direct SQL compilation dependencies of the two REF-03 functions. The existing direct participants are installed, but that does not certify a reduced-dependency deployment contract. Selecting such a contract requires separate review and authorization.

`20261129210503_ref03_transaction_coordination.sql` is also absent, as expected for the pending candidate.

**Ledger identity discrepancy:** version `20260801` is recorded as `razorpay_webhook_atomic_grant`; the prepared inventory maps it to `20260801_auth_verified_identities.sql`. The separate `20260801150000_razorpay_webhook_atomic_grant` entry also exists. Version presence therefore does not establish installation of `auth_verified_identities`. That dependency identity is **unverified**, not asserted missing or resolved. No historical schema expansion or ledger repair was attempted.

**Compatibility with remaining prepared Google Play migrations:** local inventory hashes and the recorded REF-03-only manifest delta remain consistent. Previously completed disposable compatibility evidence is preserved. Hosted parity with that prepared set fails because the seven listed versions are absent and expected Play signatures are missing. The tested source order is not authority to install pending migrations. No broad push is permissible.

## 5. Hosted function definitions, signatures, owners and ACLs

Exact catalog contract results against [prepared preflight.sql](evidence/ref03-local-implementation/preflight.sql):

| Signature | Definition | Returns | Owner | Explicit execution ACL | Function settings |
|---|---|---|---|---|---|
| `apply_referral_code(text)` | MATCH | jsonb | postgres | `{postgres=X/postgres,authenticated=X/postgres,service_role=X/postgres}` | `search_path=public` |
| `finish_razorpay_compensation(text,uuid,text)` | DIFFERS | boolean | postgres | `{postgres=X/postgres,service_role=X/postgres}` | `search_path=""` |
| `prepare_razorpay_compensation(text,uuid,boolean)` | MATCH | jsonb | postgres | `{postgres=X/postgres,service_role=X/postgres}` | `search_path=""` |
| `reverse_payment(text,text,boolean)` | MATCH | jsonb | postgres | `{postgres=X/postgres,service_role=X/postgres}` | `search_path=public` |
| `reverse_play_payment(text)` | MATCH | jsonb | postgres | `{postgres=X/postgres,service_role=X/postgres}` | `search_path=public` |
| `reverse_refunded_capture(text)` | MATCH | void | postgres | `{postgres=X/postgres,service_role=X/postgres}` | `search_path=pg_catalog, public, pg_temp` |
| `settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamp with time zone)` | MISSING | — | — | — | — |
| `settle_play_purchase(uuid,text,text,text,text,timestamp with time zone,text)` | MISSING | — | — | — | — |
| `settle_razorpay_payment(text,text,text,bigint,timestamp with time zone)` | MATCH | void | postgres | `{postgres=X/postgres,service_role=X/postgres}` | `search_path=public` |
| `wallet_lock_order_parties(text)` | MATCH | void | postgres | `{postgres=X/postgres}` | `search_path=public` |

All eight installed functions in this table are `VOLATILE`, PL/pgSQL and `SECURITY DEFINER`. Definition identity confirms the language/body for matching entries; the returned definitions of the differing completion function and both participants were inspected directly. No overload was executed.

Both REF-03 participants have exactly the expected argument names/types, return types, owners, explicit ACLs, volatility, security mode and `search_path=public`. Attribution has explicit authenticated/service-role execution grants. The helper's explicit ACL is owner-only; it has no PUBLIC, anon, authenticated or service_role execution entry. Broader role-membership/effective-privilege enumeration was not performed after the stop condition.

The differing `finish_razorpay_compensation(text,uuid,text)` retains its expected owner/ACL/security mode and empty search path. Its hosted null-refund retry UPDATE ends with `status='processing'`; the reviewed later baseline additionally requires `lease_until>now()`. This is consistent with the missing worker-crash migration. No repair or substitution was attempted.

Hosted direct helper-caller metadata contains six signatures: preparation, both payment reversals, refunded-capture reversal, Razorpay settlement, and **six-argument** `settle_play_purchase(uuid,text,text,text,text,timestamp with time zone)`. They are owned by postgres, SECURITY DEFINER, with explicit owner/service-role ACLs. No stored public function body referencing `apply_referral_code` was found by the bounded textual scan.

The prepared baseline instead expects the seven-argument lane wrapper and its restricted six-argument internal function. The currently discovered six-argument Play caller is outside that effective prepared signature set. Its detailed review stopped with the mismatch. A textual public-function scan does not exhaust dynamic SQL, external privileged SQL, hooks, triggers or indirect callers; their absence is not claimed.

## 6. Transaction isolation, boundaries and waiting compatibility

| Requirement | Finding |
|---|---|
| Metadata session isolation | READ COMMITTED, default READ COMMITTED; database `postgres`, user `postgres`, PostgreSQL 17.6 |
| Role/database isolation overrides | No matching transaction-isolation override rows returned from `pg_db_role_setting` |
| Actual authenticated/service invocation | **UNVERIFIED**; a postgres metadata session does not establish the live PostgREST/worker transaction mode |
| Function isolation overrides | None in retrieved function `proconfig`; only the recorded search paths |
| Explicit SQL wrappers | Retrieved PL/pgSQL bodies run within their caller transaction; nested functions share transaction locks. Local client/worker code uses individual `.rpc(...)` requests |
| PostgREST hooks, gateway configuration, direct privileged connections | **UNVERIFIED**; not expanded after stop |
| Hosted multi-buyer callers | **UNVERIFIED** beyond retrieved single-order bodies; no universal absence claim |
| Same-buyer waiting under current production load | **UNVERIFIED**; no financial RPC or contention probe executed |

The retrieved Razorpay settlement, reversals and compensation preparation call `wallet_lock_order_parties` before their buyer Wallet advisory locks and order/capture/referral row locks. Completion calls preparation, then refunded-capture reversal within the same transaction, re-entering the same order/buyer lock path. The current helper discovers buyer/referrer/reward-ledger parties and obtains Wallet transaction advisory locks in UUID order. It currently lacks the REF-03 buyer eligibility guard; both hosted participant definitions are the original pre-REF-03 bodies.

The candidate order is buyer eligibility guard → fresh participant discovery → existing UUID-sorted Wallet locks → existing processing. A same-buyer nested call re-enters its transaction lock. This reasoning assumes READ COMMITTED and the reviewed single-buyer call contract. Privileged transactions that prelock rows/Wallets, mutate attribution directly, change an order's buyer or process multiple buyers in inconsistent order remain outside that contract.

Local worker inspection shows concurrent Play jobs use separate RPC requests, rather than one JavaScript-managed database transaction spanning all buyers. The compensation worker processes one bounded job per invocation. Local `release_due_wallet_credits` is an existing multi-owner Wallet operation that sorts owner locks; it does not establish the behavior of arbitrary hosted multi-buyer wrappers. Hosted entry-point completeness and deployed-source parity remain unverified.

Observed configured timeout overrides:

| Role | Setting |
|---|---|
| authenticated | statement_timeout=8s |
| anon | statement_timeout=3s |
| authenticator | statement_timeout=8s; lock_timeout=8s |
| supabase_admin | statement_timeout=0 |

No explicit service_role timeout row was returned. This does not prove its effective gateway timeout is unlimited. The metadata request's 10s/2s limits were local to this preflight transaction and do not describe application limits.

Local attribution has a 15-second client abort; transport errors keep pending attribution for later retry. Local Razorpay settlement returns an error on RPC failure. Compensation uses lease/dispatch fencing, 503 recovery responses, and the hosted completion body schedules bounded exponential retry up to 12 attempts; its missing lease-expiry predicate is disclosed above. The local Play worker checks finish outcomes, reports retries/parked work and uses separate claimed-job RPCs. These observations do not certify hosted worker deployments, provider redelivery guarantees, effective request deadlines or available retry capacity.

Added same-buyer waiting consumes the same request/statement/lease budget as existing work. Lock timeout, deadlock, serialization and statement-cancellation errors must preserve rollback and durable retry rather than report success. **End-to-end compatibility with that extra wait is not established in this preflight.** Any further hosted verification needs separate bounded authorization.

Observed baseline counters: other active transactions **0**, advisory locks granted **0**, advisory waiters **0**, database deadlocks **0**, transaction rollbacks **559**. These are point-in-time observations, not a drain, workload certification or post-deployment comparison. Local tests used PostgreSQL 17.12; hosted is 17.6. The engine version difference is recorded without claiming additional hosted execution testing.

## 7. Razorpay impact

No Razorpay configuration, worker, SDK, webhook, payment or refund operation was changed or invoked. The candidate changes shared database coordination used by Razorpay settlement/reversal/compensation, so same-buyer calls can wait longer or time out. Matching settlement/preparation/reversal definitions support the reviewed lock-order reasoning for those bodies. The completion mismatch and unverified deployed retry/delivery behavior prevent production readiness clearance. No financial formula change is proposed.

## 8. Wallet impact

No balance, ledger row, reservation or individual credit was read or modified. The only proposed Wallet-related replacement is the shared party-lock helper. UUID-sorted Wallet locking and financial calculations remain as prepared; the candidate adds the buyer guard before discovery. Hold, expiry and redemption configuration was read only. Longer same-buyer waits and interaction with privileged/multi-buyer wrappers require the outstanding compatibility evidence.

## 9. Referral impact

No referral record, code, customer identity or business rule was changed. The pending candidate coordinates attribution and affected settlement/reversal transactions; both functions must be replaced together. It does not reprice existing orders, backfill rewards or repair historical records. Current settings differ from defaults as listed, and must remain unchanged by this deployment. Local GO remains the owner's supplied local verdict. **Production Referral GO is not claimed.**

## 10. Minimum safe deployment plan and risks

This is a future plan only. No maintenance, drain, worker pause, checkout restriction, setting change or deployment has started.

1. **Resolve prerequisites under separate authorization.** Review the seven missing preceding migrations, compensation mismatch, historical ledger identity and differing Play caller. Obtain an approved dependency disposition and complete actual invocation-isolation, privileged/multi-buyer caller, effective timeout and event-delivery verification. Do not install dependencies as part of REF-03 or silently adopt a smaller tested baseline.
2. **Obtain a scheduled maintenance-window approval.** Name the owner, window, affected attribution/checkout/settlement/refund/compensation entry points and resumption authority. A duration cannot be certified from this metadata snapshot. Budget drain, atomic replacement, verification and contingency time; defer if the window is insufficient.
3. **Preserve incoming events before any approved interruption.** The owner-approved operations procedure must keep durable authenticated provider receipt/retry delivery and recovery cursors/leases intact. Do not acknowledge events as processed without durable retention, drop callbacks or mark unfinished work successful. No queue capacity or live event payload inspection was performed. The plan must specify the existing retention/redelivery mechanism before executing a drain.
4. **Drain all affected old execution under that approval.** Include attribution requests, provider settlement/reversal callbacks, compensation consumers and privileged transactions that can enter the affected call graph. Prevent new affected execution using only the separately approved operational mechanism. Wait for old transactions to commit/roll back and explicitly verify the affected transaction set is empty. The observed zero count today is not proof for a later window. Do not terminate transactions, pause workers or interrupt purchases without specific owner approval.
5. **Recheck the exact candidate and baseline.** Reverify project/organization, ledger disposition, both original function definitions and permissions immediately before execution, and SHA256 `2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878`. Stop if anything differs.
6. **Use a single-migration atomic workflow.** Select only this exact file, preserving its explicit transaction. No broad remote push. The workflow must stop on the first error, preserve the caller/owner identity, install both CREATE OR REPLACE statements in one transaction and handle the single migration ledger entry consistently. Validate runner transaction semantics before approval; no nested-wrapper assumption or independent per-function commit is acceptable.
7. **Bound DDL waiting without changing production defaults.** Proposed deployment-session limits for owner review: lock timeout 2s, statement timeout 30s and idle-in-transaction timeout 30s, applied transaction-locally or to the dedicated deployment session only. These are conservative planning ceilings, not a measured production wait allowance. The candidate has no timeout statements, so the selected runner must enforce them while preserving the approved migration bytes and atomicity. A timeout means abort/rollback and return for review; do not raise global/role limits or retry repeatedly into traffic. Application timeout changes are outside this migration.
8. **Read-only postflight before resumption.** Use the prepared [postflight SQL](evidence/ref03-local-implementation/postflight.sql) with bounded read-only timeouts. Require attribution definition SHA256 `b3b52263186eb6f8edec7fe67cf8f0f1e5739a1dc4b65987986e4d45e50121a7` and helper SHA256 `782e1249449a6cd6d5ea2f34a5c09b08fbaff0312cb3ecae746bc9e80b7f024c`. Verify signatures, owners, ACLs, VOLATILE, SECURITY DEFINER, search paths, unchanged reviewed callers/configuration and correct ledger entry. Check both replacements together; no live financial verification RPCs are included.
9. **Resume and observe only under the operational approval.** Observe aggregate advisory contention, lock/statement timeouts, failures, durable retries, retry age/exhaustion, duplicate/reversal outcomes and pre/post counter deltas for an owner-agreed interval. Avoid customer payloads. Historical deadlock/rollback totals alone cannot attribute a regression. Define acceptable thresholds and escalation owner before resumption; this preflight supplies no production latency baseline.
10. **Failure handling.** Before commit, any DDL error must roll back both replacements; do not continue after error or allow partial commit. If the connection fails around commit, establish definitions and ledger state read-only before retrying. After a committed mismatch or regression, stop rollout/resumption under the approved operations plan, preserve incoming events and evidence, and return to the owner. Any rollback requires explicit authorization, a coordinated drain and atomic replacement of both reviewed prior definitions. Do not revert one participant, auto-repair data or change financial rules.

Primary deployment risks are mixed old/new execution, dependency/definition drift, unproved invocation isolation, unknown privileged/multi-buyer entry points, deadline/lease exhaustion under added waiting, and event loss during an inadequately specified interruption. This inspection does not establish universal deadlock freedom or production throughput.

## 11. Exact remaining blockers

1. Seven preceding prepared migration versions are absent; their installation or an explicitly reviewed alternate prerequisite contract needs separate approval.
2. The prepared seven-argument Play settlement wrapper and six-argument restricted internal function are absent. The hosted six-argument direct helper caller has not been reviewed under the candidate's effective call contract.
3. `finish_razorpay_compensation(text,uuid,text)` differs from the expected hash and lacks the later retry lease-expiry condition.
4. Ledger version `20260801` has a conflicting migration name; installation identity of the reviewed `auth_verified_identities` dependency is unverified.
5. Actual authenticated/service invocation READ COMMITTED, external transaction wrappers, privileged and multi-buyer callers, deployed retry/delivery behavior and effective timeout compatibility are not proven. The stop condition prevented completing those checks.
6. An owner-approved maintenance/drain/event-preservation/resumption procedure, observation thresholds and separate deployment authorization have not been provided or executed.

No additional local Referral fix is requested or introduced. Missing evidence is recorded without broadening this read-only inspection.

## 12. Deployment readiness

**BLOCKED.** Target identity, candidate hash, current configuration and both pre-REF-03 participant contracts are verified. The reviewed hosted prerequisite set and end-to-end invocation contract are not established. Production Referral acceptance remains pending deployment and separately authorized acceptance.

**Unauthorized production changes: ZERO.** No migrations applied; no remote push; no Edge deployment; no production settings, business rules, prices or balances changed; no provider requests, live payments/refunds, financial RPC probes, backups or APK/AAB builds. The only repository write in this preflight is this report. Existing working-tree changes were preserved.

## 13. Exact separate deployment approval request

> After the blockers in this report have been resolved and a fresh bounded read-only preflight passes, approve a separately scheduled REF-03 deployment to MedVeda, project `xbvenkfmesugrbjuufyw`, organization `wkqgfqmqukvhyyrlarzg`. Approve the specifically reviewed maintenance window and coordinated drain of attribution and affected settlement, reversal and compensation execution, with incoming authenticated events durably preserved. Then install only `supabase/migrations/20261129210503_ref03_transaction_coordination.sql`, SHA256 `2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878`, atomically replacing both functions with bounded deployment-session timeouts. Require read-only postflight definition, signature, owner, ACL, configuration and ledger verification before approved resumption, followed by the agreed aggregate contention/retry observation. Stop on mismatch or error. This does not authorize missing dependency migrations, Edge deployment, production configuration changes, live payments/refunds, financial DML or repairs, backup work, builds or rollback; each requires its own explicit scope and approval.

This is a reviewable request for a later operation, not authorization granted by this preflight. No deployment should start while readiness is BLOCKED. Work stops here.

## Appendix A. Exact hosted definition hashes

Hashes are SHA256 of UTF-8 `pg_get_functiondef` output, distinct from the migration-file hash.

| Signature | Prepared preflight hash | Hosted hash |
|---|---|---|
| `apply_referral_code(text)` | `59c80fa05438f5f7db799a17e876262ff9103d759b0c9799d79154426b920fe4` | `59c80fa05438f5f7db799a17e876262ff9103d759b0c9799d79154426b920fe4` |
| `finish_razorpay_compensation(text,uuid,text)` | `77a26365a6c5cc5d1ca9c6c8c8e1d842ba70f3278be64eb98c646909c666277e` | `dbfd30f1a29df6f1218e4fea3d3aeb200996c6b5c67e437b7250138aabdd7181` |
| `prepare_razorpay_compensation(text,uuid,boolean)` | `baa28239537a7ad75e83207d1caf4699995b27fdb9800af280d7054990b9b659` | `baa28239537a7ad75e83207d1caf4699995b27fdb9800af280d7054990b9b659` |
| `reverse_payment(text,text,boolean)` | `7b39e3392899b5edcf7ff9829b7910ceaa7abc4828f05e4ce77748f9c5895f9a` | `7b39e3392899b5edcf7ff9829b7910ceaa7abc4828f05e4ce77748f9c5895f9a` |
| `reverse_play_payment(text)` | `d66bf99d3b13abdd97fc5d8693ebf30807c81cd78f3f705c1a0bdd30c35dda30` | `d66bf99d3b13abdd97fc5d8693ebf30807c81cd78f3f705c1a0bdd30c35dda30` |
| `reverse_refunded_capture(text)` | `0f209fd6689c4665076c12dd27961a9aeddce5bd64d87a94814e769dc96e897a` | `0f209fd6689c4665076c12dd27961a9aeddce5bd64d87a94814e769dc96e897a` |
| `settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamp with time zone)` | `08f04aeffa37a15ac382b7f78d8dfce31e418f79ee64fbb6cbd8ff94415268c5` | MISSING |
| `settle_play_purchase(uuid,text,text,text,text,timestamp with time zone,text)` | `06d5ce758786336ca017a4851cf520d53d19022629d9ff6b580c368a8795d821` | MISSING |
| `settle_razorpay_payment(text,text,text,bigint,timestamp with time zone)` | `3c66a0917216b543d76ca398c5c8682b88d79d104142602233fed3056faf1e1c` | `3c66a0917216b543d76ca398c5c8682b88d79d104142602233fed3056faf1e1c` |
| `wallet_lock_order_parties(text)` | `3e671f9e73d369bbfee4a02e5a9b4d528120505d1459239937e279a520613e84` | `3e671f9e73d369bbfee4a02e5a9b4d528120505d1459239937e279a520613e84` |

## Appendix B. Complete observed migration ledger

Only version/name metadata was retrieved, not stored migration statements.

```text
20260701000000 baseline_live_schema
20260718 payment_backend
20260721 admin_orders_purchases_access
20260801 razorpay_webhook_atomic_grant
20260801150000 razorpay_webhook_atomic_grant
20260919120000 multi_course_and_referrals
20260919130000 referral_history_rpc
20260920120000 null_year_course_fallback
20260920130000 app_config
20260920140000 default_new_profile_course
20260921120000 analytics_retention
20260921130000 account_deletion_support
20260922100000 phase1a_sync_and_order_security
20260923100000 signup_profile_fields
20260924100000 critical1_lock_settlement_functions
20260924110000 critical2_orders_server_only
20260924120000 critical3_storage_profiles_rls
20260924130000 signup_name_phone_and_backfill
20260924140000 auth_rate_limits
20260924150000 free_preview
20260925100000 phase2_referral_config_and_product_type
20260925110000 phase2_wallet_ledger
20260925120000 phase2_orders_pricing_and_settlement
20260925130000 drop_debug_whoami
20260925140000 phase2_single_use_friend_discount
20260926100000 batch1_refund_dispute_revoke_access
20260926110000 batch1_settle_wallet_and_flags
20260926120000 batch1_block_owned_product
20260926130000 batch1_hygiene
20260927100000 f7_drop_legacy_admin_policies
20260927110000 f8_revoke_excess_grants
20260927120000 batch3_referral_hardening
20260927130000 batch3b_antifarming
20260928100000 referral_settings_limits_and_audit
20260928110000 referral_off_blocks_wallet
20260929100000 high_phone_change_rpc_and_notes_storage
20260930100000 medium_db_hardening
20260930110000 low_grants_tightening
20261001100000 admin_mfa_aal2
20261012100000 google_play_ucb
20261012110000 google_play_refunds
20261012120000 ucb_partial_refunds
20261013090000 ucb_atomic_completion
20261013100000 wallet_reservations
20261013110000 play_void_cursor
20261014100000 payment_audit_capture_inbox
20261014110000 payment_job_leases
20261015100000 play_payment_jobs
20261015120000 play_entitlement_order_snapshot
20261016090000 free_video_access
20261016100000 play_catalog_sync
20261018100000 verified_quiz_attempts
20261018110000 trusted_note_uploads
20261018120000 note_upload_deleted_retry
20261018130000 note_pdf_quarantine
20261019150000 play_catalog_queue_fences
20261019151000 play_duplicate_settlement_result
20261020100000 notes_service_reads
20261020101000 maintenance_mode_read
20261020102000 correct_stale_store_url
20261020103000 first_purchase_identity_retention
20261020104000 course_wide_content_browsing
20261020105000 quiz_answer_read_boundary
20261020110000 admin_url_mfa
20261104100000 razorpay_snapshot_discount_retry
20261104110000 course_year_profile_confirmation
20261108100000 notes_choice_checkout
20261109100000 billing_settlement_recovery
20261109120000 isolated_nonplay_test
20261110100000 mv003_razorpay_entitlement_commitment
20261110120000 mv005_razorpay_order_transitions
20261110130000 mv006_purchase_ownership_guard
20261111100000 phase_c_final_mv003_commitment
20261111110000 phase_c_play_entitlement_snapshot
20261111120000 p0_classified_reversal_commitment
20261111175746 all_row_foreign_key_indexes
20261112104610 audit_batch1_refund_revocation
20261112150427 audit_checkout_publication_guard
20261114040000 fix3_content_push_and_delete_guards
20261114040100 fix3_flag_resolution_row_count
20261114050000 fix4_new_sales_disabled
20261114050200 fix4_notification_requests
20261114050300 fix4_snapshot_rpcs
20261114050400 fix4_identity_retention_schedule
20261114090000 fix5_wallet_expiry_facts
20261118172019 question_papers
20261124063324 play_terminal_recovery
20261124064112 admin_catalog_readiness_and_revisions
20261124142010 play_india_price_validation
20261125134113 question_papers_exam_sessions
20261125210000 restore_admin_product_entrypoint_privileges
20261125210100 drop_redundant_play_sku_unique_constraint
20261126084815 razorpay_compensation_consumer_fence
20261126160000 question_paper_public_catalog
20261126190000 private_purchase_history
20261127130000 purchase_content_destinations
```

## Appendix C. Exact bounded read-only database request

This request was executed once after target identity verification. Metadata and configuration projection only; function definitions were read, not invoked. No follow-up hosted query was run after detecting blockers.

```sql
begin read only;
set local statement_timeout='10s';
set local lock_timeout='2s';
set local idle_in_transaction_session_timeout='15s';
with expected(signature,sha256,owner,acl) as (values
 ('apply_referral_code(text)','59c80fa05438f5f7db799a17e876262ff9103d759b0c9799d79154426b920fe4','postgres','{postgres=X/postgres,authenticated=X/postgres,service_role=X/postgres}'),
 ('wallet_lock_order_parties(text)','3e671f9e73d369bbfee4a02e5a9b4d528120505d1459239937e279a520613e84','postgres','{postgres=X/postgres}'),
 ('reverse_play_payment(text)','d66bf99d3b13abdd97fc5d8693ebf30807c81cd78f3f705c1a0bdd30c35dda30','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('reverse_refunded_capture(text)','0f209fd6689c4665076c12dd27961a9aeddce5bd64d87a94814e769dc96e897a','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('reverse_payment(text,text,boolean)','7b39e3392899b5edcf7ff9829b7910ceaa7abc4828f05e4ce77748f9c5895f9a','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('prepare_razorpay_compensation(text,uuid,boolean)','baa28239537a7ad75e83207d1caf4699995b27fdb9800af280d7054990b9b659','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('settle_razorpay_payment(text,text,text,bigint,timestamp with time zone)','3c66a0917216b543d76ca398c5c8682b88d79d104142602233fed3056faf1e1c','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('settle_play_purchase(uuid,text,text,text,text,timestamp with time zone,text)','06d5ce758786336ca017a4851cf520d53d19022629d9ff6b580c368a8795d821','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamp with time zone)','08f04aeffa37a15ac382b7f78d8dfce31e418f79ee64fbb6cbd8ff94415268c5','postgres','{postgres=X/postgres}'),
 ('finish_razorpay_compensation(text,uuid,text)','77a26365a6c5cc5d1ca9c6c8c8e1d842ba70f3278be64eb98c646909c666277e','postgres','{postgres=X/postgres,service_role=X/postgres}')),
contracts as (
 select e.signature, e.sha256 expected_sha256,
 p.oid is not null installed,
 encode(pg_catalog.sha256(pg_catalog.convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex') actual_sha256,
 pg_get_userbyid(p.proowner) owner, p.proacl::text acl, p.provolatile, p.prosecdef, p.proconfig,
 pg_get_function_identity_arguments(p.oid) identity_arguments, pg_get_function_result(p.oid) result_type,
 pg_get_functiondef(p.oid) definition
 from expected e left join pg_proc p on p.oid=to_regprocedure('public.'||e.signature)
)
select jsonb_build_object(
 'session',jsonb_build_object('database',current_database(),'version',version(),'current_user',current_user,
 'isolation',current_setting('transaction_isolation'),'default_isolation',current_setting('default_transaction_isolation'),
 'read_only',current_setting('transaction_read_only'),'statement_timeout',current_setting('statement_timeout'),'lock_timeout',current_setting('lock_timeout')),
 'contracts',(select jsonb_agg(to_jsonb(c) order by signature) from contracts c),
 'settings',(select jsonb_agg(to_jsonb(s)) from
 (select enabled,friend_discount_percent,friend_discount_max,referrer_credit_amount,credit_hold_days,credit_expiry_days,
 wallet_max_percent,wallet_product_types,apply_window_days,require_verified_phone,max_referrals_per_user
 from public.referral_settings where id=true) s),
 'ledger',(select jsonb_agg(jsonb_build_object('version',version,'name',name) order by version) from supabase_migrations.schema_migrations),
 'role_database_overrides',(select coalesce(jsonb_agg(jsonb_build_object('database',d.datname,'role',r.rolname,'setting',v.setting)),'[]'::jsonb)
 from pg_db_role_setting s left join pg_database d on d.oid=s.setdatabase left join pg_roles r on r.oid=s.setrole
 cross join lateral unnest(s.setconfig) v(setting)
 where v.setting like '%transaction_isolation=%' or v.setting like 'statement_timeout=%' or v.setting like 'lock_timeout=%'),
 'relevant_callers',(select coalesce(jsonb_agg(jsonb_build_object('signature',p.oid::regprocedure::text,'owner',pg_get_userbyid(p.proowner),'acl',p.proacl::text,'security_definer',p.prosecdef,'config',p.proconfig) order by p.oid::regprocedure::text),'[]'::jsonb)
 from pg_proc p join pg_namespace n on n.oid=p.pronamespace
 where n.nspname='public' and p.prokind='f' and (p.prosrc ilike '%wallet_lock_order_parties%' or p.prosrc ilike '%apply_referral_code%')),
 'database_counters',(select jsonb_build_object('deadlocks',deadlocks,'xact_rollback',xact_rollback) from pg_stat_database where datname=current_database()),
 'other_active_transactions',(select count(*) from pg_stat_activity where datname=current_database() and pid<>pg_backend_pid() and xact_start is not null),
 'advisory_locks',(select jsonb_build_object('waiting',count(*) filter(where not granted),'granted',count(*) filter(where granted)) from pg_locks where locktype='advisory' and database=(select oid from pg_database where datname=current_database()))
) as preflight;
commit;
```

Prepared source: [REF-03-LOCAL-DEPLOYMENT-PREPARATION.md](REF-03-LOCAL-DEPLOYMENT-PREPARATION.md). The external documentation check found no requirement to change this read-only procedure; current [Supabase timeout documentation](https://supabase.com/docs/guides/database/postgres/timeouts) supports distinguishing role, function and session limits. No default timeout from documentation was substituted for observed configuration.

