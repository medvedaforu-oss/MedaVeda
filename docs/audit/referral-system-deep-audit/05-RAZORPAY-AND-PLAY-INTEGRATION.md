# Razorpay and Google Play integration

Audit date: 29 November 2026 UTC. Scope: Referral only, including its existing Wallet and payment dependencies. Implementation, customer balances, running local DB data, production records/settings, workers, migrations, product prices and INR 1/2 testing entries were not changed. No hosted query or provider call was initiated. Verdicts apply to the exact inspected working tree, including pre-existing uncommitted changes. PASS means the named local source/test scope passed; production acceptance is separate.

## Razorpay

`supabase/functions/_shared/settle.ts:25` fetches authoritative payment/order facts, requires captured or confirmed full refund, matching order/INR/amount, then records durable capture. Client callback and webhook delegate to the same service-only transaction. HMAC/authentication/caller ownership remain in verifier/webhook handlers. SQL checks order snapshot price and locked financial state before granting, then records purchase identity/referral/reward/debit atomically. Capture inbox/provider verification are separate durable steps by design; SQL failure does not mean the external charge failed.

Fresh mocked security/routing/refund/recovery commands and real SQL snapshot/retry/refund/dispute/duplicate/concurrency checks pass. Additional captured payments/stale discounts/Wallet shortfall use existing compensation/refund queue semantics; no live refund was performed. Partial refund classification keeps access/reward for an incomplete refund under existing policy; full refund/lost dispute revokes. Pending disputes hold maturity; won-dispute resolution preserves qualified access as implemented. Review exact existing p0-classified-reversal and audit-batch1-refund evidence rather than inferring a full refund from one event.

No Razorpay implementation/configuration was changed. The Play lane migration retains the existing internal Play settler and does not rewrite Razorpay Referral formulas. Both providers use shared Wallet party locks and first-purchase identity/referral records. REF-01/03 are shared attribution defects; their correction must be scoped to Referral and approved, without altering protected Razorpay billing.

## Play answers

| Question | Local intended/implemented behavior | Actual deployed production evidence |
|---|---|---|
| Does a Play purchase qualify for Referral reward? | Yes, valid production receipt +first purchase+attribution/settings/identity/phone/referrer gates | Current behavior UNVERIFIED; retained installed settler has reward path |
| Does friend get checkout discount? | No; discount 0 | Supported production route has no discount; current provider acceptance UNVERIFIED |
| Can Wallet be redeemed through Play? | No; Wallet 0 | No supported redemption route; live acceptance UNVERIFIED |
| Can Play credit referrer's Wallet? | Yes; fixed configured pending credit | Amount/current qualification UNVERIFIED |
| Can testing affect real balances? | Local current guards deny test markers/shared settlement; standalone held; isolated nonplay tables | Retained hosted guards drift; cannot certify isolation or claim actual contamination |
| Can one user get reward through both providers? | One first_order_id/unique reward; two 2-session races gave one credit for two different products | Current production behavior UNVERIFIED |

A pre-existing Razorpay discount reservation/order retains its snapshot under existing recovery policy. Cross-provider reward uniqueness does not prove every pending checkout discount policy ordering; no new retroactive repricing rule is implied. Future checkout eligibility after first qualifying purchase is consumed across providers. Refunded qualification does not reset marker.

Production verifier checks provider receipt, IN region, quantity 1, SKU/BUY option, account and order hashes, purchased state, time/refundable quantity and test markers before SQL. Pending returns without settlement. SQL enforces owner/product/provider/lane and token uniqueness. Independent commitment proof precedes consumption; duplicates are terminal review outcomes without additional grant. Worker reconciliation/consumption retry uses durable fences; voided tokens reverse existing purchase/reward. Fresh play verification, consumption, isolation, recovery,8-session receipt and worker concurrency tests are local/mock evidence only.

## Retained deployment status

Read `PHASE-8-HOSTED-READ-ONLY-PARITY-AUDIT.txt`, `PHASE-9A-FINANCIAL-SAFETY-CONTAINMENT-PLAN.txt`, latest master `MASTER-RELEASE-STATUS.txt`/`PROTECTED-SYSTEM-PRESERVATION.txt`, and pre-build 05/06/10. The latest master checkpoint installed only history and destination read RPCs, raising ledger 94→96 and preserving 169 prior public functions. Pending token privacy/digest/Play lane and four Edges were not proved deployed. The earlier hosted snapshot lacks literal standalone hold/lane and production commitment proof. Environment gates mitigate but do not prove financial isolation.

No hosted/provider query was initiated here. Historical financial records were not inspected, so any prior license-test consumption of eligibility/rewards is UNKNOWN. Local passing tests/fingerprints are insufficient for production financial correctness. INR 1 and INR 2 testing entries remain untouched.
