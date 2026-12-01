# Fresh test results

Audit date: 29 November 2026 UTC. All executable checks were local. No implementation file or existing test assertion was changed. Financial fixtures ran only in disposable databases under the audit's private /tmp PostgreSQL instance. The running Supabase database was not reset or modified. No hosted query, provider call, migration, deployment, worker activation or live transaction occurred.

Fresh results use different units and must not be added into a grand total:

- 31 existing Node commands: PASS. A preload guard denied real networking; provider/native dependencies were mocked.
- 27 existing SQL/concurrency command groups: PASS. Nine groups contain 414 individually named SQL assertions, all PASS. These 414 are included in the 27 groups.
- Five existing Deno commands: PASS, with cached-only imports and no network capability.
- 21 independent calculation scenarios: PASS. Seven prices were tested across Razorpay without Wallet, Razorpay with Wallet, and production-lane Play. Each used actual pricing/settlement RPCs and observed ledger/balance values.
- All custom scenarios together: 52 completed, 40 PASS and 12 FAIL. The 21 calculation scenarios are included in these 52. The twelve failures reproduce three distinct issues, not twelve defects: six pending-code probes (REF-01), two Play disclosure surfaces (REF-02), and four attribution races (REF-03).

The 125 historical Wallet/Referral assertions are historical evidence. Their 98 recorded inputs still match. The same suite was freshly executed and passed 125; this fresh run is already included in the 414 named assertions. Do not count historical and fresh executions as 250 independent checks.

## Existing SQL and concurrency groups

| Scenario group | Result | Named SQL assertions | Evidence |
|---|---|---:|---|
| phase2_referral_wallet_checks | PASS | 125 | [phase2_referral_wallet_checks.log](evidence/sql/phase2_referral_wallet_checks.log) |
| referral_limits_checks | PASS | 65 | [referral_limits_checks.log](evidence/sql/referral_limits_checks.log) |
| referral_off_wallet_checks | PASS | 19 | [referral_off_wallet_checks.log](evidence/sql/referral_off_wallet_checks.log) |
| referral_switch_off_paths | PASS | Not counted | [referral_switch_off_paths.log](evidence/sql/referral_switch_off_paths.log) |
| batch3_checks | PASS | 30 | [batch3_checks.log](evidence/sql/batch3_checks.log) |
| batch3b_checks | PASS | 31 | [batch3b_checks.log](evidence/sql/batch3b_checks.log) |
| f7_checks | PASS | 26 | [f7_checks.log](evidence/sql/f7_checks.log) |
| f8_checks | PASS | 17 | [f8_checks.log](evidence/sql/f8_checks.log) |
| razorpay_snapshot_retry_checks | PASS | Not counted | [razorpay_snapshot_retry_checks.log](evidence/sql/razorpay_snapshot_retry_checks.log) |
| billing-settlement-recovery | PASS | Not counted | [billing-settlement-recovery.log](evidence/sql/billing-settlement-recovery.log) |
| p0-classified-reversal | PASS | Not counted | [p0-classified-reversal.log](evidence/sql/p0-classified-reversal.log) |
| audit-batch1-refund | PASS | Not counted | [audit-batch1-refund.log](evidence/sql/audit-batch1-refund.log) |
| play_order_lane_checks | PASS | Not counted | [play_order_lane_checks.log](evidence/sql/play_order_lane_checks.log) |
| play_test_financial_isolation_checks | PASS | Not counted | [play_test_financial_isolation_checks.log](evidence/sql/play_test_financial_isolation_checks.log) |
| play_duplicate_settlement_checks | PASS | Not counted | [play_duplicate_settlement_checks.log](evidence/sql/play_duplicate_settlement_checks.log) |
| play_entitlement_snapshot_checks | PASS | Not counted | [play_entitlement_snapshot_checks.log](evidence/sql/play_entitlement_snapshot_checks.log) |
| play_terminal_recovery_checks | PASS | Not counted | [play_terminal_recovery_checks.log](evidence/sql/play_terminal_recovery_checks.log) |
| admin_mfa_checks | PASS | 23 | [admin_mfa_checks.log](evidence/sql/admin_mfa_checks.log) |
| wallet-concurrency.sh | PASS | Not counted | [wallet-concurrency.sh.log](evidence/sql/wallet-concurrency.sh.log) |
| discount-concurrency.sh | PASS | Not counted | [discount-concurrency.sh.log](evidence/sql/discount-concurrency.sh.log) |
| razorpay-retry-concurrency.py | PASS | Not counted | [razorpay-retry-concurrency.py.log](evidence/sql/razorpay-retry-concurrency.py.log) |
| payment-concurrency.sh | PASS | Not counted | [payment-concurrency.sh.log](evidence/sql/payment-concurrency.sh.log) |
| play-settlement-concurrency-local.py | PASS | Not counted | [play-settlement-concurrency-local.py.log](evidence/sql/play-settlement-concurrency-local.py.log) |
| batch1_checks | PASS | 78 | [batch1_checks.log](evidence/sql/batch1_checks.log) |
| nonplay-test-isolation | PASS | Not counted | [nonplay-test-isolation.log](evidence/sql/nonplay-test-isolation.log) |
| play_payment_pg_checks | PASS | Not counted | [play_payment_pg_checks.log](evidence/sql/play_payment_pg_checks.log) |
| play-worker-concurrency-local.py | PASS | Not counted | [play-worker-concurrency-local.py.log](evidence/sql/play-worker-concurrency-local.py.log) |

Commands and complete output: [Node](evidence/node/results.json), [Deno](evidence/deno/results.json), [SQL/concurrency](evidence/sql/results.json). Exact expected/actual calculation dictionaries are in [calculation-results.json](evidence/calculation-results.json).

[scenario-index.json](evidence/scenario-index.json) records each named assertion and custom scenario, expected behavior, actual behavior, expected/actual financial evidence, verdict, log line and assertion source. Original SQL suites sometimes print only a verdict and scenario name: a PASS proves the unchanged numeric/security predicate, but does not imply every raw value was printed. Two suites suppress passing rows: referral limits and program-off Wallet checks. Temporary copies changed only the final display filter and exposed their 84 passing rows. Admin MFA already prints all 23 passing names in a different format; those were parsed from its original passing log. All 414 named assertions now have individual evidence records, without counting reruns as additional unique assertions.

The complete run-all.sh was not executed because it applies migrations. Relevant suites were run separately against an already prepared schema clone. No migration file was executed.

## Independent scenarios

| Scenario ID | Result | Actual observation |
|---|---|---|
| CONC-DUP-SETTLE | PASS | `{"payments": 1, "purchases": 1, "rewards": 1}` |
| CONC-CROSS-PROVIDER-1 | PASS | `{"rewards": 1, "first_order_recorded": true, "successes": 2}` |
| CONC-CROSS-PROVIDER-2 | PASS | `{"rewards": 1, "first_order_recorded": true, "successes": 2}` |
| CONC-ATTRIBUTION-AFTER-PURCHASE-1 | FAIL | `{"purchase_success": true, "attribution_exists": true, "first_order_recorded": false, "reward_count": 0, "rpc_status": "success"}` |
| CONC-ATTRIBUTION-AFTER-PURCHASE-2 | FAIL | `{"purchase_success": true, "attribution_exists": true, "first_order_recorded": false, "reward_count": 0, "rpc_status": "success"}` |
| CONC-MATURITY-DELAYED-EXPIRY | PASS | `{"available": 50.0, "pending": 0.0, "policy_duration": 86400.0, "full_window": true, "credit_count": 1}` |
| CONC-EXPIRY-IDEMPOTENT | PASS | `{"available": 0.0, "expiry_entries": 1, "expired_amount": 50.0}` |
| CONC-CODE-64-REGISTRATIONS | PASS | `{"profiles": 64, "unique_codes": 64, "valid_codes": 64}` |
| REFUND-razorpay-pending | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 0, "reversed": 0, "unrecovered": 0, "access": 0}` |
| REFUND-razorpay-available | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 1, "reversed": 50.0, "unrecovered": 0, "access": 0}` |
| REFUND-razorpay-partial_spent | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 1, "reversed": 30.0, "unrecovered": 1, "access": 0}` |
| REFUND-razorpay-fully_spent | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 0, "reversed": 0, "unrecovered": 1, "access": 0}` |
| REFUND-play-pending | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 0, "reversed": 0, "unrecovered": 0, "access": 0}` |
| REFUND-play-available | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 1, "reversed": 50.0, "unrecovered": 0, "access": 0}` |
| REFUND-play-partial_spent | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 1, "reversed": 30.0, "unrecovered": 1, "access": 0}` |
| REFUND-play-fully_spent | PASS | `{"available": 0.0, "pending": 0.0, "reversal_entries": 0, "reversed": 0, "unrecovered": 1, "access": 0}` |
| CONC-DEFAULT-ATTRIBUTION-1 | FAIL | `{"purchase_success": true, "attribution_exists": true, "first_order_recorded": false, "reward_count": 0, "rpc_status": "success"}` |
| CONC-DEFAULT-ATTRIBUTION-2 | FAIL | `{"purchase_success": true, "attribution_exists": true, "first_order_recorded": false, "reward_count": 0, "rpc_status": "success"}` |
| CONC-REFUND-SETTLE-MATURE-1 | PASS | `{"available": 0.0, "pending": 0.0, "reward_count": 1, "access": 0, "max_reversal": true}` |
| CONC-REFUND-SETTLE-MATURE-2 | PASS | `{"available": 0.0, "pending": 0.0, "reward_count": 1, "access": 0, "max_reversal": true}` |
| PENDING-rate_limited-1 | FAIL | `{"pending_retained": false, "rpc_calls": 1}` |
| PENDING-rate_limited-2 | FAIL | `{"pending_retained": false, "rpc_calls": 1}` |
| PENDING-phone_not_verified-1 | FAIL | `{"pending_retained": false, "rpc_calls": 1}` |
| PENDING-phone_not_verified-2 | FAIL | `{"pending_retained": false, "rpc_calls": 1}` |
| PENDING-error-1 | FAIL | `{"pending_retained": false, "rpc_calls": 1}` |
| PENDING-error-2 | FAIL | `{"pending_retained": false, "rpc_calls": 1}` |
| UI-CODE-COPY | PASS | `"ABC2345"` |
| UI-SHARE | PASS | `{"message": "Join me on MedVeda - the study app for Ayurveda students.\n\nSign up with my referral code ABC2345 and get 10% off (up to ₹100) on your first purchase.\n\nhttps://play.google.com/store/apps/details?id=in.medveda.app"}` |
| UI-BALANCES | PASS | `"Invite friends, earn  ₹50 Your friend gets  10% off (up to ₹100) Your referral code ABC2345 Your wallet Available balance ₹25 ₹50 Pending Awaiting release; review or dispute holds may apply ₹75 Total earned Usable on  notes  purchases only, up to   50 % of the price How it works Your referrals R...` |
| UI-PLAY-OFFER | FAIL | `{"text": "Invite friends, earn  ₹50 Your friend gets  10% off (up to ₹100) Your referral code ABC2345 Your wallet Available balance ₹25 ₹50 Pending Awaiting release; review or dispute holds may apply ₹75 Total earned Usable on  notes  purchases only, up to   50 % of the price How it works Your re...` |
| UI-PLAY-TERMS | FAIL | `{"text": "Referral terms 1 .  A referral code can be used only once, when a new user signs up. It cannot be added later, and you cannot use your own code. 2 .  The friend gets 10% off, up to ₹100, on their first purchase. The discount is calculated on the selling price shown in the app. 3 .  You ...` |

All monetary calculation rows are tabulated in [03](03-REWARD-AND-DISCOUNT-CALCULATIONS.md). Additional exact financial observations include:

- Eight concurrent duplicate settlements: one payment, one purchase, one referral credit.
- Two mixed-provider races with two sessions each: two different-product purchases and one reward.
- Four attribution races: RPC success after first settlement, attribution exists, first_order_id absent, reward count zero. Two use a configured referrer cap; two use the default unlimited setting.
- Eight simultaneous maturity calls: available ₹50, pending ₹0, one credit. A delayed release retained a full one-day expiry window after a ten-day review delay.
- Eight simultaneous expiry calls: one ₹50 expiry fact and available ₹0.
- Sixty-four concurrent registrations: 64 profiles, 64 distinct codes, all valid seven-character codes.
- Eight refund lifecycle cases: pending, released, partly redeemed and fully redeemed rewards through each provider. All PASS. For a ₹50 reward, recovery after ₹20 redemption was ₹30 with an unrecovered flag; after ₹50 redemption recovery was ₹0 with a flag. No negative balance occurred.
- Two races with nine sessions each mixing refund, settlement replay and maturity: available/pending zero, no retained access, one original credit, at most one reversal. Both PASS.

The existing worker runner independently reports 34 executed checks and eight sessions per race. These remain within its command group; its internal checks are not added to the 414 named SQL assertion total.

## Initial attempts and recovery

A public-schema-only export intentionally did not include data or full auth/storage platform objects. Initial fixtures omitted the default GST app_config row, auth email/phone triggers, the test-only storage/config records and the recovery cursor singleton. Initial failures are retained in `evidence/sql/initial-fixture-attempt`, `results-before-platform-completion.json` and `*-before-platform-completion.log`. Only the disposable fixtures were completed from exact repository definitions/defaults. All 27 existing groups then passed unchanged. These initial failures were fixture failures, not confirmed product defects.

Extra Play refund probes hit a 40-second process timeout and a later 30-second SQL timeout while the disposable server checkpoint was slow. Both attempts are retained. The adapted final run with a longer local test timeout completed all remaining scenarios. No extra financial probe remains blocked, and no assertion was weakened to obtain a pass.

## Limits and reproducibility

UNVERIFIED acceptance remains for actual email/OTP delivery, physical-device copy/share/navigation, small screens and large fonts, real Razorpay or Play purchases/refunds/recovery/voids, hosted user-session RLS behavior, current deployed configuration, and historical test-finance provenance. These were not tested on production and are not marked PASS.

Eight actual specialist sessions were used. Their runtimes lacked filesystem and terminal tools; all executable verification ran through the lead. Specialists independently reviewed supplied evidence, not the complete filesystem or independently executed tests.

Temporary harnesses and their hashes are retained in [evidence/harness](evidence/harness). The schema clone used repository auth/storage/cron stand-ins and preserved exported public ACLs; these are not complete Supabase platform acceptance. All 38 selected effective function bodies matched migration source. The audit instance was stopped after verification, including the brief final capture of normally hidden passing rows.

Supplementary output-capture attempt: an overly broad temporary display-filter replacement also removed the admin MFA summary filter, printing “23 FAIL, 23 PASS” while every individual assertion printed PASS. This was an instrumentation error, retained in `evidence/sql/visibility-instrumentation-summary-error.log`. The unchanged original suite reports 0 FAIL, 23 PASS and supplies its 23 individual records. No production/test assertion or source implementation was changed.
