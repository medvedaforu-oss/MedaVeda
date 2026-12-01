# REF-03 deployment preparation — not deployment authorization

29 November 2026 UTC. Current authorization covers local implementation and disposable verification only. No hosted target was inspected or changed.

The only application migration is [`20261129210503_ref03_transaction_coordination.sql`](../../../../supabase/migrations/20261129210503_ref03_transaction_coordination.sql). Its SHA256 is:

```text
2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878
```

It is byte-identical to the experimentally verified proposal. The proposal's original review-only header is deliberately retained to preserve that identity; this file is now a prepared local migration, and production deployment remains unapproved. It replaces only `apply_referral_code(text)` and `wallet_lock_order_parties(text)` in one explicit transaction. There are no grants, table changes, settings changes, financial DML, backfills or record repairs. Existing migration files are untouched.

The [exact SQL diff](evidence/ref03-local-implementation/proposal.diff), [migration hash](evidence/ref03-local-implementation/migration.sha256), [104-file dependency inventory](evidence/ref03-local-implementation/deployment-inventory.json), and [source comparison before implementation](evidence/ref03-local-implementation/preimplementation-verification.json) identify the candidate. The prior experimental plan remains historical evidence.

## Dependency order and prepared Google Play compatibility

The tested order is all 103 preceding repository migrations in filename order, then this new migration. Relevant dependencies include:

1. `20260927130000_batch3b_antifarming.sql`: effective attribution definition and eligibility contract.
2. `20261104100000_razorpay_snapshot_discount_retry.sql`: retained Razorpay settlement implementation.
3. `20261114090000_fix5_wallet_expiry_facts.sql`: party helper, Wallet locking, provider settlement/reversal wrappers, credit policy facts.
4. `20261126084815_razorpay_compensation_consumer_fence.sql`: compensation preparation/completion callers.
5. `20261126190000_private_purchase_history.sql`, `20261126190100_private_payment_tokens.sql`, `20261126190200_play_token_digest_indexes.sql`: prepared history/token privacy and receipt constraints.
6. `20261127090000_play_order_lane_isolation.sql`: production lane wrapper and restricted internal settlement.
7. `20261127120000_worker_crash_retry_fences.sql`, `20261127121000_explicit_test_analytics_isolation.sql`, `20261127130000_purchase_content_destinations.sql`, `20261127131000_financial_retention_review_only.sql`, `20261127132000_admin_policy_fail_closed.sql`: remaining prepared worker, analytics, destination, retention-review and policy changes.
8. `20261129210503_ref03_transaction_coordination.sql`: both coordination participants, atomically.

The local Play review manifest in `play-production-readiness-final/day-2-evidence/play-remediation-manifest.json` requires one derived inventory addition for this migration. Its [verified delta](evidence/ref03-local-implementation/play-manifest-delta.json) changes only the new migration hash; previous inputs, Edge bundles, JWT policies, client contracts, database contracts and standalone holds are identical. This manifest remains `LOCAL_REVIEW_ONLY`, with hosted deployment and SQL certification flags unchanged. Fresh runtime SQL evidence is recorded separately.

This is compatibility preparation, not permission to apply the other prepared migrations. Current hosted migration history is unknown. Do not use a broad push that also installs unapproved pending migrations. Missing dependencies, definition drift or additional helper callers require a new review before proceeding.

## Hosted requirements and lock risks

- Verification used PostgreSQL 17.12, READ COMMITTED, and VOLATILE PL/pgSQL functions. Verify actual PostgREST/service invocation isolation, including database/role overrides and explicit transaction wrappers; a metadata session's isolation alone does not establish application invocation isolation. REPEATABLE READ and SERIALIZABLE invocation are outside this approval evidence.
- Preserve signatures, owners, execution ACLs, `SECURITY DEFINER`, volatility and configured search paths. The helper must remain unavailable to `PUBLIC`, `anon`, `authenticated` and `service_role` directly; approved definer callers retain their existing privileges.
- Order is buyer eligibility guard → fresh party discovery → unchanged UUID-sorted Wallet locks → existing buyer/order/capture/referral/ledger processing. Nested reviewed helper calls re-enter the same buyer's transaction lock.
- Same-buyer settlement, attribution, reversal and compensation may wait longer or time out. Errors must retain existing rollback/retry handling. Do not fabricate successful attribution, suppress lock failures, or change provider retries without separate authorization.
- Arbitrary privileged SQL that prelocks Wallet/order/capture rows, mutates referrals directly, changes an order's buyer, or processes multiple buyers in an inconsistent transaction order is outside the tested call contract. Review every additional hosted caller.
- Transaction locks release on commit/rollback. Sorted Wallet locks do not alone solve stale participant discovery; both replacements must ship together. The finite probes establish observed behavior, not universal deadlock freedom or production throughput.
- Mixed old/new execution is unsafe to assume: an old in-flight call does not take the new guard. A coordinated drain is required, including attribution, settlement callbacks, refunds/reversals and compensation consumers, with incoming events preserved for later delivery.

PostgreSQL documents [READ COMMITTED snapshots](https://www.postgresql.org/docs/17/transaction-iso.html) and [advisory locks and deadlock ordering](https://www.postgresql.org/docs/17/explicit-locking.html). The application-specific compatibility decision comes from repository inspection and disposable execution.

## Preflight, deployment and postflight plan

Prepared [preflight SQL](evidence/ref03-local-implementation/preflight.sql) and [postflight SQL](evidence/ref03-local-implementation/postflight.sql) are read-only metadata checks. They have not run on a hosted target. They inspect the two participants and reviewed callers, expected hashes/owners/ACLs, isolation overrides, active-transaction counts and lock/deadlock counters. They do not read customer financial rows or secrets.

Before any deployment, obtain separate authorization naming the hosted project, review migration history against the dependency inventory, and inspect definitions/callers/permissions and real invocation isolation. Compare preflight function hashes and ACLs with the approved baseline. Confirm all required earlier changes are already installed under their own approvals. Confirm existing delivery and timeout behavior can tolerate the drain and added same-buyer waiting. Missing or conflicting evidence means NO-GO.

During an approved maintenance window, drain affected execution, verify no old transactions remain, recheck the migration's SHA256, and install only this exact two-function transaction through an explicitly selected migration workflow. Do not change unrelated settings, deploy Edge Functions or install other pending migrations. The SQL transaction contains no new schema/data backfill work.

Before resuming, require every postflight hash/owner/ACL check to match, verify both functions are installed together, and confirm no unintended schema/configuration changes. Resume existing event delivery under the approved operations plan; monitor new advisory waiting, lock timeouts, transaction failures, retries and duplicate/reversal outcomes using separately approved observation. Capture pre/post counter deltas; historical database deadlock counts alone do not identify a deployment regression. No live payment, refund or financial test DML is included in this request.

On mismatch or regression, stop rollout/resumption, preserve evidence and investigate within the two-function scope. A rollback also requires coordinated drain and explicit approval for replacing both definitions together. Do not revert just one participant, restore old definitions during active callbacks, change formulas or repair records automatically.

## Exact production deployment approval request

> Approve a separately scheduled REF-03 deployment to an explicitly named MedVeda hosted project: first perform the prepared read-only metadata preflight and verify all reviewed dependencies, function hashes/owners/ACLs, callers and actual READ COMMITTED invocation. If every prerequisite matches, approve a coordinated drain of attribution and affected financial execution while preserving incoming events, followed by installation of only `20261129210503_ref03_transaction_coordination.sql`, SHA256 `2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878`, and read-only postflight verification before approved resumption. If prerequisites are missing or drifted, stop and return for review. This does not approve other pending migrations, Edge deployment, configuration changes, live payments/refunds, financial DML/repairs, backup work or a final APK/AAB build.

This is a reviewable request for a future operation. It has not been granted or executed in this session.
