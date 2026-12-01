# REF-02 verification

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

**FIXED locally.** The original Play offer and terms reproductions now pass measured runtime predicates, with separate targeted render/handler coverage.

Affected surfaces: ReferralScreen hero, how-to steps, Wallet badge and sharing handler; ReferralTermsScreen; and the Referral paragraph of general TermsScreen. The original copy generalized Razorpay discount/redemption to Play. No billing code or formula was changed.

| Configuration/provider | Resulting disclosure |
|---|---|
| Enabled Razorpay | Fetched percentage/cap on eligible first Razorpay checkout; fetched reward/hold; fetched Wallet product types and percentage after discount |
| Enabled Google Play | Listed Play price; no Referral checkout discount; no Wallet redemption; eligible production first purchases may create the referrer's configured Wallet reward |
| Provider disabled | No numerical earning offer; sharing disabled; checkout/redemption unavailable |
| Program disabled | No new benefits or share controls; existing balances/history remain visible; terms explicitly say program disabled |
| Settings load failure | No benefit/share output; error/retry presentation |

Nondefault tests used **13%, cap ₹77, reward ₹63, hold four days, expiry 19 days, Wallet 37%, three-day application window**, and multiple product types. These are synthetic presentation inputs, not production settings or defaults. An uncapped configuration is also tested. Source defaults of 10%/₹100/₹50 are not hardcoded into any production offer.

Both sharing paths retain the exact code and Play Store URL and make no friend-discount promise for the Play installation destination. The payload explains that an eligible first purchase may earn the sender referral balance and that Play has no checkout discount or Wallet redemption. It contains no alternative-payment link or invitation to leave Play for a discount. The handler fetches the current program switch again immediately before sharing; disabled or failed configuration cannot publish a stale offer.

Local provider terms always remain visible. A configured hosted terms URL is an optional user-activated additional link only in the supported Razorpay configuration, rather than an automatic redirect that hides provider restrictions. Play Referral terms contain no Razorpay offer or unverified hosted payment link. Hold, refund recovery, expiry, ownership and noncash restrictions remain. The general Terms change is limited to Referral claims and preserves owner-written legal/distribution content.

[Runtime cases](evidence/targeted-node-results.json), [original client rerun](evidence/independent-node.json), [wallet terms regression](evidence/node/mobile-app_scripts_wallet-terms-selftest.cjs.log), [general disclosure regression](evidence/master-payment-disclosures-selftest.cjs.final.log). Existing financial regression and all 21 actual SQL calculation cases pass, confirming Play zero discount/redemption without modifying checkout. Agent B independently reviewed supplied excerpts; its stale-share concern was addressed by the fresh configuration check and two handler tests.

The retained original audit harness recorded UI-PLAY-OFFER with a hardcoded failure flag. Its original file is preserved. The remediation copy replaces that instrumentation flag with actual rendered offer/share predicates matching the original stated requirement; the separate targeted suite asserts actual payloads, nondefault values, disabled handlers and terms. No financial assertion was weakened. Physical layout/OS share sheet, current production values and contents of owner-hosted additional terms remain unverified.
