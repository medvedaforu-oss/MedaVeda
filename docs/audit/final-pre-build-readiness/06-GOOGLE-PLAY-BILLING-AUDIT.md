# Google Play Billing

**NO-GO for production acceptance.** PB-02/PB-03 and G09–G12 are authoritative remaining items. Source configuration selects standard Play for `play-billing-production`; it does not enable UCB or route digital Notes to Razorpay. Existing Razorpay profiles remain separate. Current standalone test handlers/SQL hard-hold shared financial settlement; do not remove that boundary to manufacture a passing purchase.

## Implemented local boundaries

`create-play-order/index.ts:17` admits standard Play separately from legacy UCB opt-ins, verifies Auth and route metadata, then calls the service-only lane-aware creator with server-selected production lane (`:40`). Product availability/course/publication/eligible content, ownership, price tier and BUY snapshots are server-controlled. Request headers alone are not payment proof.

`verify-play-purchase/index.ts:23` binds stored owner/product/provider/token/lane. Google V2 checks account and order hashes, SKU/BUY option, purchase state/time and test-marker presence before pending/replay handling. Old no-option orders retain a V1 recovery path. Settlement/duplicate proof precedes consumption (`:114`); consumption failures retain retry state rather than authorizing client-side fulfillment. Durable owner-scoped attempts, restored receipts, late callbacks and committed-fulfillment recovery are covered by retained lifecycle tests; actual Play/device acceptance is not inferred.

## Exact catalog limitation

Latest saved approved aggregate (Nov27) reports two active paid Notes at INR5, zero eligible products, zero production tiers, required production prices `[]`, two sync rows. INR5 satisfies local India policy INR4–84,000 with <=2 decimal places. **The exact failed predicate is UNKNOWN**, not “price too low.” `play_notes_product_eligible` in `20261124142010_play_india_price_validation.sql:24` additionally requires course, correct scope/type, active non-preview PDF-backed Notes with active chapter/subject/year and matching course; bundles require2–3 years and coverage of every year. A bounded aggregate of each predicate is the minimum additional hosted observation needed; no customer data or prices need changing to diagnose it.

The saved Google stage performed **zero OAuth exchanges and zero Google HTTP requests**. Credential parsing/local Firebase project match is not current runtime-account agreement or read permission. Write permission cannot follow from future read success. Historical INR1/2 stored403 errors are not a verified current permission failure. The exact approved account/source must be confirmed without exposing keys. No necessary SKU mutation can be specified from an empty eligible set; do not create/activate guessed products.

## Remaining payloads and operation

Only digest `20261126190200` and lane `20261127090000` remain in the reconciled migration request; history/destinations are already installed. Four remaining Edge archives: verifier, creator, payment worker, catalog sync. Fresh archive/member/current-source checks all match; exact envelope hashes match. See report07 and the retained concrete approval request. The root old manifest issue PB-01 does not corrupt these frozen payloads.

Existing jobs: `play-catalog-sync`, `play-consume`, `play-reconcile`, `play-voids`. Dedicated secret agreement/package/endpoints, Google authority, leases/retry/backoff/operational progress and monitored activation require separate approval/evidence; no worker was invoked. Catalog default read behavior still has guarded write capability, so worker invocation is not a harmless read-only check.

First public launch does not invent public legacy-client obligations, but supported distributed testing versions and external pending receipts/callbacks/in-flight requests must be accounted for. Zero stored orders is not proof of zero external work. Current old two/six-argument calls deny after lane cutover; a safe non-atomic schema/Edge transition needs actual G09 evidence and an operating window. No automatic bridge/backfill/sales shutdown is justified.

Minimum corrections are conditional on those observations, not a new billing architecture. Preserve testing entries, production Notes prices, and protected financial business rules. Production Play has no Wallet redemption or referral checkout discount, but preserves qualifying referrer rewards and first-purchase identity effects.
