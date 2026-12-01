# Production deployment disposition and acceptance request

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

**NO DEPLOYMENT APPROVAL REQUESTED OR GRANTED. REF-03 is blocked by the owner's explicit protected-boundary decision. There is no deployable migration.**

| Manifest field | Disposition |
|---|---|
| Exact accepted migration filename | N/A — none prepared because the Referral-only correction is unsafe and shared protected changes were declined |
| Accepted migration SHA256 | N/A |
| Changed deployable RPC definitions | NONE |
| Rejected experiment | `evidence/ref03-candidate-NOT-APPROVED.sql`; `apply_referral_code(text)` buyer lock only; DO NOT DEPLOY |
| Rejected artifact SHA256 | `e688101da7917a2f54e3bab2e85f2fcb82aec455921bbc43b214b69c100721d2` |
| Existing lock behavior | Settlement discovers parties, takes UUID-sorted Wallet locks, buyer/order/referral/ledger locks; attribution has no buyer settlement lock |
| Rejected proposed behavior | Add buyer Wallet transaction lock before eligibility checks; closes stale checks but deadlocks with stale settlement participant discovery |
| Dependencies requiring renewed authorization | `wallet_lock_order_parties(text)`, attribution and necessary Razorpay/Play caller coordination, downstream Wallet owner triggers; preserve formulas |
| Migration ledger implications | No version added; 103 migrations replayed only in synthetic fixture, not evidence of hosted installation |
| Current hosted schema compatibility | UNVERIFIED; no new hosted inspection; rejected candidate cannot be called compatible |
| Remaining prepared Play migrations | Existing source bytes preserved; synthetic replay passes with lane isolation; shared lock conflict reproduced with Play wrapper and Razorpay, so no compatibility approval |
| Razorpay impact | No shipped change; candidate deadlocks two of two probes with duplicate callbacks |
| Wallet impact | No shipped rule/formula/balance change; safe future correction must account for owner-trigger locks |
| Referral impact | REF-01/02 local client correction only; REF-03 attribution eligibility race remains |
| Lock/timeout risks | Candidate four of four deadlocks; additional 100ms cap-lock timeout rolls back attribution without partial row; do not deploy candidate |

A future approved coordination design must stabilize participant discovery and enforce a globally consistent guard/Wallet/order/referral lock order across all necessary entrypoints. Simply prelocking prospective buyer/referrer in attribution does not repair settlement's earlier incomplete participant snapshot. No such protected patch has been implemented, and no approval is inferred.

Future preflight, only after separate authorization: identify the exact project and installed function/body/ACL versions; inspect relevant migration ledger and pending Play dependencies; review every necessary helper caller/trigger and lock graph; rerun deterministic first-settlement and duplicate-callback races for both providers, timeout/interruption/rollback cases, mixed-provider and Wallet regressions in a fresh disposable DB. Require an accepted migration filename/hash and owner-reviewed deployment plan before hosted writes.

Future postflight, separately authorized: verify ledger/function hashes/ACLs and actual provider/config/native acceptance with an explicitly bounded plan. Do not use customer payments as an unapproved smoke test. Failure handling: stop rollout on timeout/deadlock or parity mismatch; preserve evidence and escalate. No automatic historical attribution repair, credit/debit, backfill, or blind old-function rollback is authorized. Any rollback must be separately reviewed against current schema and already committed transactions.

## Separate minimal read-only production acceptance request — NOT EXECUTED

Prepared SQL: [PRODUCTION-CONFIG-ACCEPTANCE-REQUEST.sql](PRODUCTION-CONFIG-ACCEPTANCE-REQUEST.sql), SHA256 `dd6ee7b6bc893a9855948b6be3fc2f993d5dba991771805a8d5daa414514aaa2`.

Approval must name the target project and read-only account. Scope is one modern Referral settings row; up to three relevant migration versions; and a small fixed set of function signatures, hashes and permissions. Queries use a read-only transaction, 10s statement timeout and 1s lock timeout. No customer identifiers, profiles, orders, payments, purchases, referrals, Wallet rows, balances, source bodies, credentials or provider calls. If ledger access is denied, stop; do not bypass permissions.

This can verify current configured percentages/reward/hold/expiry/types/window and source installation metadata only. It cannot close REF-03, native behavior, actual provider acceptance, historical test provenance, or pending Play cutover/catalog gates. Production configuration remains **UNVERIFIED**. The owner has not authorized executing this request.
