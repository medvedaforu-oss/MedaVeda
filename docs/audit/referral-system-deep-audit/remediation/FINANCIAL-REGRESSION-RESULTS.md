# Financial regression results

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

**Protected financial regressions PASS in the executed local scope. Full Referral release remains NO-GO for REF-03.**

Fresh existing results: [31/31 Node](evidence/node/results.json), [27/27 SQL/concurrency](evidence/sql/results.json), [5/5 Deno](evidence/deno/results.json). SQL summaries contain **414 named passing assertions** in nine suites: 125+65+19+78+30+31+26+17+23. These are contained in the 27 groups. The historical 125 is not an additional fresh count.

The other original 40 custom scenarios remain passing. Eight original REF-01/02 failure cases now pass. Four original REF-03 race cases still fail: [all 52](evidence/original-52-results.json). New coverage is separate: 47 targeted client cases, two registration cases, ten boundary/security groups, eight supplementary Node commands and TypeScript. The independent custom Node harness has 11 cases already included in the 52. Do not add overlapping counts.

All 21 financial matrix rows were rerun through actual unchanged pricing/settlement functions. Explicit synthetic settings: enabled, 10% friend discount, ₹100 cap, fixed ₹50 reward, seven-day hold, no expiry, Wallet 50% on configured Notes types. Buyer Wallet fixture ₹1000 where applicable. Play catalog readiness is synthetic; no provider was contacted. These are not current production settings.

Every expected and observed field equals both the retained audit and fresh output: price, discount, Wallet, payable, reward, pending and available. [Zero-difference comparison](evidence/financial-before-after.json). Values below are INR; expected=before=after for every row.

| Case | Price | Discount | Wallet | Payable | Reward | Pending / available |
|---|---:|---:|---:|---:|---:|---|
| CALC-razorpay-5 | 5.00 | 0.50 | 0.00 | 4.50 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay_wallet-5 | 5.00 | 0.50 | 2.25 | 2.25 | 50.00 | 50.00 / 0.00 |
| CALC-play-5 | 5.00 | 0.00 | 0.00 | 5.00 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay-10 | 10.00 | 1.00 | 0.00 | 9.00 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay_wallet-10 | 10.00 | 1.00 | 4.50 | 4.50 | 50.00 | 50.00 / 0.00 |
| CALC-play-10 | 10.00 | 0.00 | 0.00 | 10.00 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay-49 | 49.00 | 4.90 | 0.00 | 44.10 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay_wallet-49 | 49.00 | 4.90 | 22.05 | 22.05 | 50.00 | 50.00 / 0.00 |
| CALC-play-49 | 49.00 | 0.00 | 0.00 | 49.00 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay-99 | 99.00 | 9.90 | 0.00 | 89.10 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay_wallet-99 | 99.00 | 9.90 | 44.55 | 44.55 | 50.00 | 50.00 / 0.00 |
| CALC-play-99 | 99.00 | 0.00 | 0.00 | 99.00 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay-199 | 199.00 | 19.90 | 0.00 | 179.10 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay_wallet-199 | 199.00 | 19.90 | 89.55 | 89.55 | 50.00 | 50.00 / 0.00 |
| CALC-play-199 | 199.00 | 0.00 | 0.00 | 199.00 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay-499 | 499.00 | 49.90 | 0.00 | 449.10 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay_wallet-499 | 499.00 | 49.90 | 224.55 | 224.55 | 50.00 | 50.00 / 0.00 |
| CALC-play-499 | 499.00 | 0.00 | 0.00 | 499.00 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay-999 | 999.00 | 99.90 | 0.00 | 899.10 | 50.00 | 50.00 / 0.00 |
| CALC-razorpay_wallet-999 | 999.00 | 99.90 | 449.55 | 449.55 | 50.00 | 50.00 / 0.00 |
| CALC-play-999 | 999.00 | 0.00 | 0.00 | 999.00 | 50.00 | 50.00 / 0.00 |

| Financial invariant | Fresh verification |
|---|---|
| Fixed reward | All 21 rows receive configured ₹50, independent of spend/provider |
| Razorpay first discount/cap | Matrix plus unchanged phase2 D4 ₹2000→₹100 cap→₹1900; serial first-purchase controls |
| Wallet redemption | Matrix and phase2 ₹500−₹50−₹225=₹225; reservation/overdraw concurrency suites |
| Pending credit/hold/maturity | Matrix pending 50/available 0; eight release calls; delayed actual release retains full expiry window |
| Expiry | Original expiry UI/admin tests, SQL expiry facts, eight processors create one ₹50 expiry fact |
| Refund/dispute reversal | Existing classified reversal/recovery suites, eight fresh refund lifecycle cases, two nine-session races |
| Duplicate settlement/reward | Eight callbacks produce exactly one payment/purchase/reward; mixed-provider races preserve one reward |
| Concurrent Wallet spend | Unchanged wallet-concurrency group PASS |
| Cross-provider eligibility | Mixed-provider one-reward guard PASS; attribution-versus-settlement REF-03 remains FAIL |
| Standalone testing isolation | Nonplay isolation and Play lane/financial isolation/verification suites PASS locally |
| Ownership/tampering | Original client role/RLS/RPC tests and additional attribution auth tests PASS |

Initial attempts are retained: one original /tmp checkpoint timeout and a later environment restart that removed the disposable instance. The final template was rebuilt from all **103 existing repository migrations** into a new /tmp-only PostgreSQL 17 cluster with auth/storage stand-ins and repository seed. No owner database export or reset was used for that rebuild. All fresh final suites completed. Migration application here means synthetic fixture replay only, never hosted or owner-local installation.

The supplementary payment-disclosure adapter initially lacked the new provider import mock; its initial failure log remains. The mock was added; its original assertions and all nine final verification commands pass. No financial assertion or formula changed. Agent D independently reviewed supplied comparison/preservation requirements; execution and artifact inspection remained with the lead.

Actual customer balances, live payment/refund/void behavior, deployed worker cadence, current hosted settings, SKU availability and physical-device acceptance remain unverified.
