# Confirmed issues and exact required corrections

Audit date: 29 November 2026 UTC. Read-only implementation inspection and disposable synthetic testing only. No implementation correction, customer balance change, migration, deployment, hosted query or provider call was performed.

Three confirmed P1 issues; no confirmed P0. Mobile failures use actual transpiled service/screen code with mocked transport and native adapters. The attribution race was reproduced four times, twice with a configured cap and twice with the default unlimited setting. Specialist reviews independently assessed supplied evidence; children had no terminal/filesystem access.

## REF-01 — P1: Registration/pending attribution recovery

**Exact file and line:** mobile-app/src/services/referralsService.ts:83

**Related sources:** mobile-app/src/types/referral.ts:67; mobile-app/src/screens/home/HomeScreen.tsx:145; supabase/migrations/20260927130000_batch3b_antifarming.sql:342

**Root cause:** Every nonthrowing apply_referral_code response clears the saved code. JSON rate_limited, phone_not_verified and retryable error responses are treated as terminal. Result type omits rate_limited and phone_not_verified.

**Reproduction:** Save a matching-email code; mock actual repository response rate_limited (also phone_not_verified or error); invoke applyPendingReferralCode twice after changing response to success. Pending storage is null and repository was called only once. Each response reproduced twice using actual transpiled service.

**Expected behavior:** Preserve retryable pending attribution; retry after prerequisite recovery and apply once.

**Actual behavior:** Pending code deleted without attribution; later invocation cannot retry. Home alerts only success.

**Financial impact:** Eligible users can lose discount/referrer reward. Under synthetic default configuration this can forfeit a 10% capped100 discount and fixed50 reward; actual production values unknown.

**Affected payment provider:** Both; Razorpay discount and both-provider reward attribution.

**Wallet impact:** Expected referrer credit may never be created; no demonstrated unauthorized debit/credit.

**Security impact:** No privilege escalation established; account-email binding remains.

**Minimum necessary correction:** Owner-approved client change: explicitly classify terminal vs retryable statuses, preserve rate_limited/phone_not_verified/recoverable error, represent all backend statuses in the type, retry on appropriate recovery and communicate unresolved attribution. Add regression proving eventual single success. Do not change reward rules.

**Evidence:** evidence/independent-node.json: PENDING-*

**Release blocking:** Yes. **Owner approval required:** Yes. **Correction implemented:** No.

## REF-02 — P1: Mobile Referral, terms and shared offer

**Exact file and line:** mobile-app/src/screens/referral/ReferralScreen.tsx:115

**Related sources:** mobile-app/src/screens/referral/ReferralScreen.tsx:166; mobile-app/src/screens/referral/ReferralScreen.tsx:216; mobile-app/src/screens/referral/ReferralTermsScreen.tsx:66; supabase/migrations/20261114090000_fix5_wallet_expiry_facts.sql:886

**Root cause:** Discount and Wallet claims are rendered without consulting the supported payment provider. Sharing links to Google Play while promising the configured discount.

**Reproduction:** Render real ReferralScreen with enabled10%/cap100/credit50 settings, invoke Share and capture message; independently render ReferralTerms. Both promise first-purchase discount; Terms promise Wallet redemption. Play financial matrix returns discount0, Wallet0 for every tested amount.

**Expected behavior:** Offer, share copy and terms accurately distinguish Razorpay discount/redemption from full-price Play checkout and qualifying referrer reward.

**Actual behavior:** Unqualified discount/Wallet promises are visible on the same protected routes in Play builds, which receive no checkout discount or Wallet redemption.

**Financial impact:** Misadvertised payable amount (e.g.99 price implies89.10 but Play charges99). Backend accounting remains correct in tested cases.

**Affected payment provider:** Google Play; shared messages also reach users who install from Play.

**Wallet impact:** Terms advertise Wallet use unavailable through Play; pending reward itself is intended.

**Security impact:** No demonstrated unauthorized financial write.

**Minimum necessary correction:** Owner-approved provider-aware screen, share and terms wording. Explicitly scope friend discounts and Wallet redemption to supported Razorpay checkout; explain Play price/reward behavior. Preserve current billing calculations and never add discounts to Play.

**Evidence:** evidence/independent-node.json: UI-PLAY-OFFER and UI-PLAY-TERMS; evidence/calculation-results.json

**Release blocking:** Yes. **Owner approval required:** Yes. **Correction implemented:** No.

## REF-03 — P1: Attribution versus first-purchase concurrency

**Exact file and line:** supabase/migrations/20260927130000_batch3b_antifarming.sql:320

**Related sources:** supabase/migrations/20260927130000_batch3b_antifarming.sql:380; supabase/migrations/20260927130000_batch3b_antifarming.sql:401; supabase/migrations/20261114090000_fix5_wallet_expiry_facts.sql:895; supabase/migrations/20261104100000_razorpay_snapshot_discount_retry.sql:361

**Root cause:** apply_referral_code checks paid purchases/orders and then inserts attribution without acquiring the buyer financial transaction lock used by both settlement providers. A referrer-count lock does not serialize the buyer purchase boundary.

**Reproduction:** Fresh buyer/referrer and full-price99 order in disposable DB. Configure supported max_referrals1000. Hold referrer advisory lock. Start authenticated apply_referral_code; observe its lock wait after purchase checks. Settle first purchase; release held lock. RPC returns success, referral exists with first_order_id NULL, purchase success, reward_count0. Repeated twice. Additional default-limit barrier results, if completed, are recorded separately. The default unlimited setting was independently reproduced twice more using a SHARE table-lock barrier after checks; both also returned success after settlement.

**Expected behavior:** If settlement wins, reject late attribution as already_purchased; if attribution wins, bind it before qualifying settlement. Never report successful attribution based on a stale purchase check.

**Actual behavior:** Post-purchase attribution returns success and remains pending without a qualifying order or reward.

**Financial impact:** Incorrect accepted attribution and omitted qualifying reward; synthetic expected potential reward50, actual0. No unauthorized credit or duplicate reward demonstrated.

**Affected payment provider:** Shared attribution; reproduced with Razorpay settlement; both provider settlements use the same buyer serialization boundary.

**Wallet impact:** No reward credit is created for the falsely accepted first-purchase attribution.

**Security impact:** Eligibility boundary is raceable through authorized requests; no cross-account write bypass.

**Minimum necessary correction:** Owner-approved RPC correction: serialize attribution eligibility checks and insertion with the same buyer transaction lock before purchase-dependent checks, preserving a consistent global lock order. Recheck under that lock. Add deterministic races for both providers. Do not reprice/reward old production transactions automatically.

**Evidence:** evidence/independent-sql-results.json: CONC-ATTRIBUTION-AFTER-PURCHASE-1 and2; evidence/independent-sql-transcript.json; evidence/extra-sql-results.json: CONC-DEFAULT-ATTRIBUTION-1 and 2

**Release blocking:** Yes. **Owner approval required:** Yes. **Correction implemented:** No.

## Separately identified P2 unverified acceptance requirements

| ID | Requirement | Result and minimum closure | Release implication |
|---|---|---|---|
| ACC-01 | Current production modern Referral settings | UNVERIFIED; retained 27 Nov projection partial. Supply authorized current noncustomer configuration evidence | Cannot claim live 10%/50/7 days |
| ACC-02 | Deployed Play test isolation/verification/recovery | UNVERIFIED current; retained hosted drift and latest pending cutover/catalog blockers PB-02/PB-03 | Separately approved existing deployment/behavior acceptance; not new financial rule fix |
| ACC-03 | Actual auth/OTP/physical mobile flows | UNVERIFIED; provide email/OTP and native code/share/font/layout/account switch acceptance | Do not claim device acceptance |
| ACC-04 | Hosted financial life cycle and historical test provenance | UNVERIFIED; no hosted customer/provider calls in this audit | Owner redacted evidence or separate bounded readonly approval |
| ACC-05 | Non default admin product-type help text and all pending checkout cross provider discount orderings | UNVERIFIED policy/presentation acceptance; source allows configured types beyond static Notes help | Confirm actual policy/config; do not change Wallet business rules |

Optional P3: registration collision retry hardening and broader anti-Sybil policy could be considered by owner; no duplicate persisted code or new identity fraud exploit was demonstrated. No circular relationship ban, minimum spend, percentage-based reward or retroactive recovery rule is proposed.

## Required-fixes order for owner review

1. Approve REF-03 buyerlock/eligibility serialization with consistent lock order; reproduce both provider attribution races and show reject-or-qualify atomic outcome.
2. Approve REF-01 retryable-result classification/type/recovery; retain matching-account code until successful or terminal resolution; show eventual single application.
3. Approve REF-02 provider-aware financial copy in screen/share/terms; confirm Play discount 0/Wallet 0 without billing changes.
4. Complete independent production/native acceptance and previously prepared Play cutover/catalog gates under separate authority. No update, deploy, worker activation, customer balance repair or transaction is included in this audit.

### Optional minimal read-only production approval scope — NOT EXECUTED

Purpose: verify current modern settings and installation metadata only, without customer identifiers, receipts, financial rows or balances. Request must separately identify exact approved project and readonly account. No provider call or financial write.

```sql
begin read only;
set local statement_timeout='10s';
set local lock_timeout='1s';
select enabled,friend_discount_percent,friend_discount_max,referrer_credit_amount,
 credit_hold_days,credit_expiry_days,wallet_max_percent,wallet_product_types,
 apply_window_days,checkout_expiry_minutes,max_referrals_per_user,require_verified_phone
from public.referral_settings where id=true;
select version from supabase_migrations.schema_migrations
where version in ('20261126190100','20261126190200','20261127090000') order by version;
select p.oid::regprocedure::text as signature,
 encode(sha256(convert_to(p.prosrc,'UTF8')),'hex') as body_sha256,
 p.prosecdef,
 has_function_privilege('anon',p.oid,'execute') as anon_execute,
 has_function_privilege('authenticated',p.oid,'execute') as authenticated_execute,
 has_function_privilege('service_role',p.oid,'execute') as service_execute
from pg_proc p join pg_namespace n on n.oid=p.pronamespace
where n.nspname='public' and p.proname in
 ('apply_referral_code','create_play_order','settle_play_purchase',
  'settle_play_purchase_lane_internal','get_my_wallet','release_due_wallet_credits');
rollback;
```

Expected aggregate bounds:one configuration row,0–3 listed migration versions, small fixed function-signature/hash/grant set(typically≤12 rows), no customer data. `supabase_migrations`access may be denied; do not bypass. No orders/payments/purchases/profiles/referrals/wallet_ledger/customer queries. No JWT/key/connection string/source body returned. Edge-source deployment hash comparison and real financial behavior need separate evidence; these queries alone cannot close production financial acceptance. This is a prepared request only, not hosted authorization or automatic execution.
