# REF-03 concurrency verification

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

**BLOCKED. No migration or accepted RPC correction.** The original stale eligibility race remains. The owner declined protected shared lock changes after reviewing the independently confirmed conflict.

The authoritative RPC is `apply_referral_code(text)` in `20260927130000_batch3b_antifarming.sql:320`. It checks duplicate attribution, signup window, successful purchases, paid orders and prior purchase identity before an optional `referrer:<id>` cap lock and insert. That cap lock does not coordinate with settlement.

Both providers call `wallet_lock_order_parties(text)` from `20261114090000_fix5_wallet_expiry_facts.sql:295`: discover buyer, committed referrer and prior credit owners; lock the discovered UUIDs in sorted order. Later settlement takes buyer/order/referral locks. Wallet credit insertion also takes its owner's advisory lock. The Play lane wrapper in `20261127090000_play_order_lane_isolation.sql` repeats party locking before delegating. Existing selected function bodies/ACLs match the audit exactly. Fresh disposable isolation is **READ COMMITTED**. [Catalog constraints/triggers/indexes](evidence/sql/eligibility-catalog.json) include unique referred_id, first-order and reward protections; none makes stale eligibility checks atomic.

Four original deterministic reproductions were freshly rerun: two referrer-cap lock barriers and two unlimited-setting SHARE-table barriers. All four still incorrectly accept attribution after settlement, with a purchase but no referral first-order marker/reward. They remain FAIL, not inapplicable or converted to passing assertions.

The minimum candidate added only the existing `wallet:<buyer>` transaction lock before the RPC's eligibility checks. It was exercised as a temporary function replacement in a disposable clone only, never as a repository migration. It exposes this deterministic cycle when referrer R sorts before buyer B:

1. Attribution A holds B, inserts its referral but has not committed. A cap barrier makes the overlap observable.
2. Settlement S discovers only B before A commits and waits for B.
3. A commits; S owns B and waits at a disposable order-row barrier.
4. Duplicate settlement T now sees the referral, acquires R and waits for B.
5. Release the row barrier. S needs R during reward insertion or nested Play party locking. S waits R; T waits B. PostgreSQL detects a deadlock and aborts one callback.

| Probe | Deadlocks | Surviving purchase/reward |
|---|---:|---|
| CANDIDATE-STALE-PARTIES-razorpay1 | 1 | 1 / 1 |
| CANDIDATE-STALE-PARTIES-razorpay2 | 1 | 1 / 1 |
| CANDIDATE-STALE-PARTIES-play1 | 1 | 1 / 1 |
| CANDIDATE-STALE-PARTIES-play2 | 1 | 1 / 1 |

**Four iterations, four detected deadlocks, zero successful deadlock-free candidate iterations.** The surviving transaction's one purchase/one reward proves rollback/uniqueness in these probes, not concurrency safety or successful delivery of both callbacks. Locking both prospective parties during attribution alone cannot repair S's stale discovery snapshot.

A safe correction needs coordinated participant discovery and lock acquisition across attribution and the shared settlement helper/necessary callers, including downstream Wallet triggers. That necessarily changes protected shared coordination. The owner explicitly selected “Keep the protected boundary; report REF-03 blocked.” No protected fix, backfill, historical eligibility rewrite, retroactive credit/debit or migration was made.

Other fresh concurrency/security evidence:

- Eight simultaneous settlement callbacks: one payment, one purchase, one reward.
- Two mixed-provider races with two actual sessions each: two distinct purchases, one referrer reward.
- Eight simultaneous attribution requests: one success, seven already_referred, one row.
- Eight maturity calls and eight expiry calls: one applicable financial effect each.
- Two nine-session refund/replay/maturity races pass.
- Existing Wallet redemption, Razorpay snapshot/retry, Play receipt/worker races pass in the 27 groups.
- Interrupted attribution and settlement rollback leave no partial committed financial effects; a forced 100ms attribution cap-lock timeout leaves no referral.
- Anonymous RPC is denied; missing identity returns error. Client monetary tampering and cross-account access are covered by unchanged SQL/Node suites.

Both serial order controls pass for both providers: committed attribution before checkout/settlement yields one configured reward (Razorpay discount ₹9.90 on ₹99; Play discount zero); first settlement before attribution returns already_purchased with no referral/reward. These four **serial controls do not establish atomic concurrency safety**. Failed/pending payment is not a new qualifying purchase; existing snapshots are not retroactively repriced.

[Original race results](evidence/original-52-results.json), [candidate results](evidence/ref03-lock-order-probe-results.json), [candidate transaction transcript](evidence/ref03-lock-order-probe-transcript.json), [extra security controls](evidence/boundary-security-results.json), [existing SQL groups](evidence/sql/results.json). Agents C and E independently reviewed supplied lock excerpts/results and agreed the candidate must not ship; neither executed tests.
