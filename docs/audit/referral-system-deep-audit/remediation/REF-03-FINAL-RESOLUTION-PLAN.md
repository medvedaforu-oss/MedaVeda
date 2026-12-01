# REF-03 final resolution plan

29 November 2026 UTC · Project: `/home/ganeshp8545/AyurPulse`

**Recommendation: approve a two-function coordination change for local implementation review.** Add the same per-buyer transaction advisory guard to `apply_referral_code(text)` before eligibility checks and `wallet_lock_order_parties(text)` before party discovery. This is the smallest successful correction among the alternatives evaluated. It changes shared financial execution and requires explicit owner approval. It has been installed only in disposable databases.

**Verified experimental result:** all four original REF-03 failure mechanisms are prevented; all 48 previously passing custom scenarios remain PASS; all 21 calculation scenarios exactly match both a fresh unmodified baseline and the retained baseline; 150 candidate concurrency probes complete without deadlock. Application source remains unchanged. Local application and production Referral readiness remain **NO-GO pending approved implementation and deployment verification**.

**Correction to the earlier conclusion:** the original implementation also has a latent stale-party-discovery deadlock. It reproduced in 4/4 new probes using unmodified functions. The rejected buyer-only patch exposes that defect through another route; it did not create the underlying inconsistent participant discovery. The earlier report correctly rejected the patch, but had not demonstrated the original deadlock.

## Scope and evidence

Reviewed the original confirmed-issues report and the existing REF-03 concurrency, financial regression, preservation, deployment approval and final GO/NO-GO reports. This investigation addresses REF-03 only. REF-01 and REF-02 source was not changed.

Fresh evidence is under [evidence/ref03-final-resolution](evidence/ref03-final-resolution/summary.json). A new private PostgreSQL 17.12 cluster replayed all 103 existing repository migrations and the synthetic repository seed. This was fixture construction, not an application/owner-local/hosted migration. It used a private canonical `/tmp/medveda-ref03-final-*` Unix socket, `listen_addresses=''`, host authentication rejection, clean connection environments and synthetic database names. No credentials, production connection, account MCP database access, provider API, customer export or existing owner database was used. The cluster is now stopped.

The sandbox initially denied Unix-socket creation/access. Reviewed escalation permitted the private test server and runners. This was an environment restriction, not a candidate failure. A regression runner initially failed to save a catalog file to a missing evidence directory, and classified the successful client summary `FAIL 0` incorrectly. Those two evidence-harness errors were corrected and only the affected commands rerun. Initial results/logs are retained; no failed candidate or incomplete run is counted as a successful final command.

## Confirmed root cause and exact functions

| Function | Effective local source | Relevant behavior |
|---|---|---|
| `apply_referral_code(text)` | `supabase/migrations/20260927130000_batch3b_antifarming.sql:320` | Auth/rate/settings checks; profile/referrer checks; duplicate, signup-window, successful purchase, paid-order and prior-identity eligibility checks; optional referrer-cap lock; referral insert |
| `wallet_lock_order_parties(text)` | `supabase/migrations/20261114090000_fix5_wallet_expiry_facts.sql:295` | Discovers buyer, visible referrer and recorded reward-credit owners in one cursor; takes their `wallet:<uuid>` locks in UUID order |
| `settle_razorpay_payment(text,text,text,bigint,timestamptz)` | Same Fix 5 migration, line 716 | Calls party helper before buyer/order/capture locks and legacy settlement |
| `settle_razorpay_payment_legacy(text,text,text,bigint,timestamptz)` | `supabase/migrations/20261104100000_razorpay_snapshot_discount_retry.sql:107` | Financial settlement, first-order qualification and referral reward insertion |
| `settle_play_purchase(uuid,text,text,text,text,timestamptz,text)` | `supabase/migrations/20261127090000_play_order_lane_isolation.sql:94` | Calls party helper, buyer/order locks, lane checks, then internal settlement |
| `settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)` | Body from Fix 5 migration, line 840; renamed/restricted by Play lane migration, line 87 | Calls party helper again, then financial settlement and referral reward logic |
| `wallet_owner_lock()` | Fix 5 migration, line 183 | Wallet ledger BEFORE trigger acquires the affected owner's `wallet:<uuid>` lock |
| `reverse_payment(text,text,boolean)` / `reverse_play_payment(text)` | Fix 5 migration, lines 427 / 567 | Party-helper callers; refund/reversal execution is therefore affected by the proposed helper guard |
| `reverse_refunded_capture(text)` | Fix 5 migration, line 932 | Party-helper caller; nested reversal re-enters it |
| `prepare_razorpay_compensation(text,uuid,boolean)` / `finish_razorpay_compensation(text,uuid,text)` | `supabase/migrations/20261126084815_razorpay_compensation_consumer_fence.sql:29` / line 64 | Preparation calls the helper directly; completion calls preparation and reversal. Source remains untouched |

The attribution eligibility reads run before the optional `referrer:<R>` cap lock. That lock coordinates referral counts only. It does not conflict with settlement's Wallet locks. At READ COMMITTED, an attribution can pass eligibility, wait, let settlement commit with no visible referral, then insert and return success. The observed result is one successful purchase plus a late pending referral with no first-order marker or reward. Existing uniqueness constraints do not prohibit this cross-table state.

The helper's sorted order is insufficient because its **set of participants can become stale while it waits**. Later referral processing or a nested helper can require a newly visible owner whose UUID sorts before a lock already held.

## Exact deadlock dependency cycle

Let referrer `R` sort before buyer `B`. Attribution is transaction Q. Two callbacks are settlement transactions A and B2. All Wallet locks below are exclusive transaction advisory locks keyed by `hashtextextended('wallet:' || uuid, 0)`.

1. Q has not yet committed its referral. A's party cursor sees only the buyer. A waits for `wallet:B`.
2. Q commits the referral. A's cursor does not rediscover the participants. A acquires `wallet:B` and reaches an order-row barrier used by the test to expose the interleaving.
3. B2 begins after Q commits. Its cursor sees R and B, acquires `wallet:R`, then waits for `wallet:B` held by A.
4. Release the order-row barrier. A now needs `wallet:R`, through the reward-owner trigger for Razorpay or nested party locking for Play. R is held by B2.
5. Cycle: **A holds B → waits R → B2 holds R → waits B → A**. PostgreSQL aborts one callback with `deadlock detected`.

In the rejected buyer-only correction, Q itself holds B before its checks and waits on the cap barrier, making A's incomplete discovery easy to arrange. Acquiring R and B in sorted order inside Q does not refresh A's earlier cursor and also fails.

In the **unmodified implementation**, a separate ordinary Wallet-holder transaction delays A on B; unmodified Q can still commit while A waits. The same final A/B2 cycle follows. The test's Wallet and order barriers only control timing; neither barrier is an edge in the final two-callback deadlock. This establishes an original defect, not merely a patch-induced one.

Actual negative controls: original **4/4 deadlocks**, buyer-only **4/4**, sorted-attribution **4/4**; two iterations per provider for each. One purchase/reward survives each deadlock, demonstrating rollback/uniqueness but not callback safety. [Results and PostgreSQL error details](evidence/ref03-final-resolution/probe-results.json), [session commands and observed blockers](evidence/ref03-final-resolution/probe-transcript.json).

## Alternatives evaluated

| Candidate and exact change | Functions / source impact | Lock order, financial and compatibility impact | Evidence and decision | Approval needed if pursued |
|---|---|---|---|---|
| Add only existing `wallet:<buyer>` lock before eligibility | Attribution RPC only; no Razorpay or Wallet source edit | Q locks B; A can already have stale party set; later A B→R versus B2 R→B. Formulas unchanged, unsafe callback behavior | 4/4 deadlocks. Reject | Referral owner; cannot approve this unsafe version for release |
| Lock prospective buyer/referrer in UUID order before duplicate/purchase checks | Attribution RPC only | Q orders its locks, but A's pre-existing incomplete cursor persists. Formulas unchanged; unsafe settlement interaction | 4/4 deadlocks. Reject | Referral owner; unsafe version must not ship |
| Recheck successful purchases/paid orders after inserting, raise serialization failure if seen | Attribution RPC only; [experimental SQL](evidence/ref03-final-resolution/rejected-recheck.sql) | No shared serialization. Settlement can start after the final read and miss the uncommitted referral | 4/4 reproductions of late committed referral without first-order marker/reward. Reject | Referral owner; unsafe version must not ship |
| SHARE-lock orders and purchases before eligibility | Attribution RPC only; [experimental SQL](evidence/ref03-final-resolution/rejected-table-lock.sql) | Relation-level serialization blocks financial writes across all users and can interact with existing row/advisory locks. It is not financially independent simply because only Referral source changes | Both provider independence probes block an unrelated settlement until lock timeout. Reject before claiming full race safety | Financial/Wallet owners; unacceptable independence regression |
| Existing unique referred-user/first-order/reward constraints; conditional insert | No change, or attribution-only conditional INSERT | Prevent duplicates, not absence races against successful purchases in another table. Existing transaction boundaries are individually atomic but do not coordinate the two operations | Original cap/table race controls reproduce 8/8 across both providers. No constraint-only correction verified | Schema/financial owners for any new cross-table enforcement design |
| Raise transaction isolation to SERIALIZABLE and add retry handling | Transaction entrypoints/callers, potentially both providers | Requires transaction-start setup and reliable retry policy; changing isolation after RPC reads is not a valid fix. Does not repair inconsistent advisory lock order by itself | Design rejection; not implemented/tested as a candidate. Larger scope and new delivery behavior | Database and provider owners |
| **Per-buyer guard before checks and before party discovery** | **Two definitions: attribution RPC plus shared Wallet party helper. No Razorpay-specific source edit; Wallet helper source must change. Shared settlement coordination changes** | **Guard(B) first, then unchanged sorted Wallet locks, order/capture/referral/ledger processing. No monetary expression changes. Same-buyer waiting is intentional** | **150/150 repeated concurrency probes pass, zero candidate deadlocks; financial and custom parity pass. Recommend** | **Explicit owner approval covering Referral, shared settlement, Razorpay execution and Wallet execution** |

Reusing the buyer Wallet lock was tested and rejected. No existing attribution-compatible guard was found before participant discovery. A table-wide serialization fails unrelated-user independence. Within these evaluated minimal designs, a shared helper change is necessary: settlement must wait **before** discovering owners. This is not a proof that every conceivable Referral-only redesign is impossible; it is the smallest verified solution found without changing financial rules or provider callers.

## Exact proposed changes

Reviewable full SQL: [proposal-NOT-APPROVED.sql](evidence/ref03-final-resolution/proposal-NOT-APPROVED.sql). SHA256: `2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878`.

The proposal uses `CREATE OR REPLACE` in one transaction. No table, index, constraint, trigger, grant, return status, monetary formula, setting or historical record changes. No deployable migration has been created. The complete [SQL diff](evidence/ref03-final-resolution/proposal.diff) is:

```diff
--- installed function definitions
+++ proposed function definitions
@@ -29,6 +29,8 @@
   if v_settings is null or not v_settings.enabled then
     return jsonb_build_object('status', 'disabled', 'message', 'Referrals are not available right now.');
   end if;
+
+  perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_uid::text, 0));
 
   select * into v_caller from public.profiles where id = v_uid;
   if v_caller is null then
@@ -90,8 +92,12 @@
 
 create or replace function public.wallet_lock_order_parties(p_order text)
 returns void language plpgsql security definer set search_path=public as $$
-declare u uuid;
+declare u uuid; v_buyer uuid;
 begin
+ select user_id into v_buyer from public.orders where id=p_order;
+ if v_buyer is not null then
+  perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_buyer::text, 0));
+ end if;
  for u in select uid from (
   select user_id uid from public.orders where id=p_order
   union select r.referrer_id from public.referrals r join public.orders o on o.user_id=r.referred_id where o.id=p_order
```

| Path | Before | Proposed |
|---|---|---|
| Attribution | Eligibility reads → optional cap lock → insert | Guard(B) → eligibility reads → optional cap lock → insert → transaction end releases guard |
| Settlement | Discover parties → sorted Wallet locks → buyer/order/capture locks → referral/reward processing | Guard(B) → **fresh party discovery** → same sorted Wallet locks → same buyer/order/capture/referral processing |
| Duplicate callback | Can acquire R while another callback has stale B-only discovery | Waits Guard(B) before acquiring any Wallet lock |
| Refund/reversal/compensation | Existing helper → Wallet/order/ledger processing | Guard(B) in existing helper → unchanged processing; nested same-buyer helper calls re-enter the transaction lock |

If attribution wins, it commits before discovery; settlement sees R and B from the start. If settlement wins, attribution waits before its purchase checks, then returns `already_purchased`. A timeout/error remains an error with rollback, never a fabricated success. Transaction-scoped locks release automatically on commit/rollback. The tests explicitly observe waiting settlement sessions holding **zero granted advisory locks** before guard acquisition.

The visibility argument requires the tested READ COMMITTED execution and separate post-lock statements in VOLATILE PL/pgSQL functions. REPEATABLE READ or another transaction-wide stale snapshot is not approved by these tests. Verify actual invocation isolation before deployment; do not silently change production settings. PostgreSQL documents [snapshot behavior](https://www.postgresql.org/docs/17/transaction-iso.html) and [transaction advisory locks and lock ordering](https://www.postgresql.org/docs/17/explicit-locking.html).

## Concurrency and financial preservation evidence

| Fresh scenario | Exact executions | Result |
|---|---:|---|
| Original stale eligibility, unchanged implementation | 2 cap + 2 table interleavings per provider = 8 | Defect reproduced 8/8; these are expected negative controls |
| Original stale-party deadlock | 2 per provider = 4 | 4/4 deadlock; original defect confirmed |
| Buyer-only / sorted-attribution alternatives | 4 each | 4/4 deadlock each; rejected |
| Guard, attribution first after eligibility has already run | 10 cap + 10 table per provider = 40 | Settlement waits; success, one purchase, one first-order marker and one reward; existing pre-attribution checkout remains zero discount |
| Guard, settlement first while attribution overlaps | 10 per provider = 20 | Attribution waits then returns `already_purchased`; no referral/reward |
| Guard, formerly deadlocking attribution + duplicate settlement schedule | 10 per provider = 20 | Both callbacks complete; one purchase/reward; no deadlock |
| Guard, 8 simultaneous identical callbacks | 10 groups per provider = 20 groups / 160 callbacks | Exactly one payment, purchase and reward per group |
| Guard, mixed-provider distinct products | 10 per initial provider = 20 groups | Two successful purchases, one referral reward |
| Guard, same-provider distinct products | 10 per provider = 20 groups | Two successful purchases, one reward, no retroactive discount |
| Guard, reciprocal buyer/referrer Wallet parties across providers | 10 groups | Both purchases/rewards complete; sorted common Wallet set, no deadlock |
| Explicit settlement rollback | 1 per provider = 2 | No committed payment, purchase, reward or first-order marker |
| Guard timeout | Attribution and settlement per provider = 4 | Error and rollback; no partial attribution/settlement |
| Unrelated buyer/referrer independence | 1 per provider = 2 | Both attribution and settlement complete within a 2-second statement limit while another buyer's guard is held |
| Existing serial, duplicate attribution, rollback, cap timeout and auth controls | 10 groups | All PASS, including 8 attribution callers → one success/seven already-referred; anonymous denied and missing identity rejected |

Core candidate concurrency is **120 groups**; same-provider distinct-order and reciprocal-party additions contribute **30**, for **150 total**. The 160 duplicate callbacks are contained in the 20 duplicate groups and are not additional scenario counts. The two independence, two rollback and four timeout controls are separate. [Core results](evidence/ref03-final-resolution/probe-results.json), [supplementary results](evidence/ref03-final-resolution/supplementary-results.json).

The full private-server log contains exactly **12 deadlock errors**, all matching the original/buyer-only/sorted negative controls. None occurred in candidate concurrency or financial regression execution. [Runtime verification](evidence/ref03-final-resolution/runtime-verification.json).

The original four REF-03 cases are mapped individually in [original-ref03-four-resolved.json](evidence/ref03-final-resolution/original-ref03-four-resolved.json). Their old sequence—settlement overtaking attribution between eligibility and commit—is now blocked. The fix admits both legitimate serial outcomes; it does not require rejecting an attribution that actually commits before settlement. No original case is removed or declared inapplicable.

All **48 original passing custom cases** reran: 21 calculations, 6 other deep SQL cases, 10 refund/reversal cases and 11 client cases. [Exact original scenario IDs](evidence/ref03-final-resolution/original-48-preserved.json). Financial assertions retain their original expected values. REF-01/02 source and client expectations remain unchanged.

The **21/21 financial calculations** ran against both fresh baseline and candidate databases. All price, discount, Wallet amount, payable, reward, pending and available fields equal the expected values and the retained audit output, with **zero differences**. Fixtures use 10% Razorpay discount, ₹100 cap, ₹50 fixed reward, seven-day hold, no expiry and a 50% Wallet cap where eligible. These are synthetic settings, not production values. [Baseline](evidence/ref03-final-resolution/baseline-calculation-results.json), [candidate](evidence/ref03-final-resolution/calculation-results.json), [validated comparison](evidence/ref03-final-resolution/financial-parity.json).

Additional retained financial tests cover discount caps, Wallet reservations/redemption/overdraw, hold/maturity/expiry, provider retries, classified reversals, refunds, settlement recovery, Play lane isolation and receipt uniqueness. **28/28 regression commands PASS**, comprising the three custom SQL runners, 18 existing SQL suites, six existing concurrency runners and the 11-case client command. Seven SQL suites contain **313 named passing assertions**, included within the 18 suites. These counts overlap the custom and financial results and must not be added together. [Commands/results](evidence/ref03-final-resolution/regression-results.json).

Refund verification includes both providers with pending, released, partly spent and fully spent reward states, repeated reversals, and two nine-session refund/replay/maturity races. Available/pending balances, recovered amounts, unrecovered flags and access revocation remain exactly as expected. No duplicate reward, unauthorized tested attribution, partial committed settlement, incorrect Wallet credit or incorrect first-purchase discount was observed.

## Protected-system impact and preservation

**Razorpay execution is affected. Wallet execution is affected.** The helper is on settlement, refund/reversal and compensation paths even though their source bodies remain unchanged. The new guard can add same-buyer waiting or lock timeouts. The approval boundary therefore includes shared financial coordination, not merely Referral.

No reward amount, percentage, cap, hold, expiry, balance calculation, redemption rule, settlement expression, checkout pricing snapshot or refund/reversal formula changes. Checkout, verification, webhook and compensation source is untouched. Existing pre-attribution orders are not repriced; no retroactive rewards or balance repairs are proposed.

The effective disposable catalogs compare **177 public function definitions**: exactly the two proposed definitions differ, with execution ACLs and owners preserved. Other function bodies remain identical. [Catalog comparison](evidence/ref03-final-resolution/function-preservation.json). `CREATE OR REPLACE` preservation is also described in [PostgreSQL's function documentation](https://www.postgresql.org/docs/17/sql-createfunction.html).

The before/after workspace check covers **1,103 existing implementation/test/configuration files** across Supabase, mobile source/scripts and admin source: zero changed or deleted; zero new migrations. No protected source patch was applied to the project. Only this report and its new evidence directory were added. [Source preservation](evidence/ref03-final-resolution/source-preservation.json).

## Deployment compatibility and migration plan — requires later authorization

1. Owner approves the exact two-function scope and SQL hash above for local implementation. Only then create a new migration through the repository's Supabase migration workflow, containing both replacements atomically. Preserve existing owners, ACLs, signatures, SECURITY DEFINER and search paths. Do not rewrite historical migrations.
2. Separately authorize any target inspection/deployment. Verify installed definitions/permissions, migration dependencies including the Play lane wrapper, invocation READ COMMITTED isolation, and every current helper caller. The disposable catalog is evidence for this repository state, not for an uninspected hosted schema.
3. Verify the call contract: the buyer guard must precede Wallet/order/capture/referral locks at each top-level helper entry. Nested helper calls in the reviewed functions use the same buyer and re-enter the guard. Arbitrary service-role SQL that prelocks Wallet rows or batches different buyers in an incompatible order is not proven safe. Any additional caller or privileged referral mutation requires review before deployment.
4. Plan a short coordinated drain of attribution and affected financial transactions/callback execution, preserving incoming events for later processing. Old in-flight function executions do not participate in the new guard. A transactional definition update alone does not prove a mixed old/new rollout safe. Do not perform an unattended hot replacement while old paths remain active.
5. After separate deployment approval, install the approved atomic migration, verify both function hashes/owners/ACLs, and resume through an approved acceptance plan. Observe contention, timeouts, callback retry delivery and duplicate/reversal results. No live purchase/refund is authorized by this report.
6. On parity failure or unexpected locks, stop further rollout and retain evidence. Any rollback needs a drain and coordinated replacement of both functions after owner review. Never revert just one participant, blindly restore old code during active transactions, or repair financial records automatically.

There are no data/schema backfills or new indexes to build. Compatibility risks are transaction isolation, unreviewed entrypoints/privileged writes, long same-buyer transactions, mixed-version deployment and actual provider retry timeouts. The exercised graph is safe under the reviewed call contract; these probes do not establish universal absence of all possible database deadlocks or a production load capacity guarantee. Current hosted settings, installed versions, customer records and live provider/native acceptance remain unverified.

## Owner approval required and remaining blockers

**Approval request:** approve local implementation of the exact `apply_referral_code(text)` and `wallet_lock_order_parties(text)` proposal above, including its effect on Razorpay settlement/refund/compensation execution and Wallet coordination. This request does not authorize production access, deployment, settings changes, financial DML, historical attribution repair or live transactions. The explicit protected-system boundary in the user's request requires this approval before implementation.

| Readiness item | Disposition |
|---|---|
| Verified minimum experimental correction | PASS in isolated synthetic databases under the documented call/isolation contract |
| Four original REF-03 mechanisms | Resolved experimentally; remain present in unchanged application source |
| 48 original passing scenarios / 21 financial calculations | Preserved; 48/48 and 21/21 PASS |
| Protected implementation approval | **Pending** for the two-function shared coordination change |
| Application migration / deployment | **Not created / not performed** |
| Local application Referral readiness | **NO-GO** until approved implementation and validation |
| Production Referral readiness | **NO-GO** until separately approved compatibility/drain/deployment and acceptance checks |
| REF-01 / REF-02 | Existing local fixes preserved |
| Remaining confirmed application P1 | **REF-03**, because the proposal has not been installed in application source |
| Production access / changes / live transactions | **ZERO / ZERO / ZERO** |
| Backups, backfills, existing financial-record changes | **ZERO** |

Work stops at this verified proposal and approval request. No prior protected-boundary decision is treated as authorization to implement or deploy it.
