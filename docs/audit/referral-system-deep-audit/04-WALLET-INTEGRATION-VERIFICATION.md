# Wallet integration verification

Audit date: 29 November 2026 UTC. Scope: Referral only, including its existing Wallet and payment dependencies. Implementation, customer balances, running local DB data, production records/settings, workers, migrations, product prices and INR 1/2 testing entries were not changed. No hosted query or provider call was initiated. Verdicts apply to the exact inspected working tree, including pre-existing uncommitted changes. PASS means the named local source/test scope passed; production acceptance is separate.

Reward credit enters pending within the successful qualifying settlement transaction, linked by referral_id and order_id to the correct referrer. It does not enter at registration, order creation, failed payment or pending Play receipt. Unique partial index permits one referral_reward credit per referral; additional order-based credit/debit/reversal/expiry uniqueness protects retries. See supabase/migrations/20261114090000_fix5_wallet_expiry_facts.sql:840–932 and ledger indexes in the schema/source.

Available=sum(available credits)−sum(available debits, reversals, expiry). Pending=sum(pending credits). Total earned=sum(referral_reward credits in pending/available), a gross earned measure rather than current spendable/recovered amount; cancelled pending credits drop out. A released reward can remain in gross earned after an append reversal/expiry. Do not compare total earned to available as if they were equal.

Maturity uses server timestamptz and now()+hold-days; device date formatting is display only. release_due locks owners, matures due pending, holds dispute/shared-network flags, updates referral reward status. get_my_wallet invokes release and expiry before balance. No worker was activated by this audit; actual schedule cadence and native refresh latency are UNVERIFIED. User-triggered RPC processing works in tested fixtures even without an active scheduler.

Nonlegacy credit policy snapshots expiry duration at grant. Actual first release anchors effective expiry, preserving the full spending window after review/dispute delay. Existing legacy credits retain recorded facts. Expiry appends only unspent remainder, unique per credit; consumption allocations bind monetary facts. Pending/available timestamps and immutable policy protect later config changes.

| Check | Fresh result | Exact evidence |
|---|---|---|
| Correct reward owner/referral/order; pending 50 available 0 | PASS 21 rows | calculation-results.json |
| Pending/available/earned, discount Wallet interactions, late/repeated payment | PASS 125 assertions | sql/phase2_referral_wallet_checks.log |
| Eight simultaneous duplicate settlements | PASS 1 payment/1purchase/1reward | CONC-DUP-SETTLE |
| Concurrent Wallet spend and failed/expired reservation release | PASS | sql/wallet-concurrency.sh.log |
| Delayed reward maturity,8 simultaneous release calls | PASS 50 available,0 pending,1 credit; expiry window>23 hours after 10 day delay with 1 day duration | CONC-MATURITY-DELAYED-EXPIRY |
| Eight simultaneous expiry processors | PASS 1 expiry fact 50, available 0 | CONC-EXPIRY-IDEMPOTENT |
| Referral program disabled | PASS preserved balance, no new spend/reward | referral_off_wallet_checks; referral_switch_off_paths |
| Refund before/after release/spending | PASS executed cases; see 08 for all eight completed lifecycle cases | extra-sql-results; phase2; reversal suites |
| Ledger/client write/no-overdraw/security | PASS covered cases | phase2 C/RW checks; batch3; f8 |
| Network/account recovery display | PASS mocked persistence/balances; native UNVERIFIED | node/persistence; independent-node |

Released-credit refund recovery is bounded by the existing provider clawback/remainder/available policy. It may consume other recoverable available credit for the same owner under documented provider policy, never another user's funds. If the reward has been spent and cannot be recovered, an explicit referral_credit_unrecovered flag records the shortfall; automatic negative balance or repeated recovery is not intended. No claim of universal full recovery is made.

Wallet implementation correction required: NONE demonstrated. REF-01/03 affect whether a credit is ever created; REF-02 affects claims about using it. Do not rewrite Wallet rules to mask these Referral failures. Native transaction-history/date/expiry accessibility and real production acceptance remain UNVERIFIED.
