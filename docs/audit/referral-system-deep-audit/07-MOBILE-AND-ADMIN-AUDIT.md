# Mobile and admin audit

Audit date: 29 November 2026 UTC. Scope: Referral only, including its existing Wallet and payment dependencies. Implementation, customer balances, running local DB data, production records/settings, workers, migrations, product prices and INR 1/2 testing entries were not changed. No hosted query or provider call was initiated. Verdicts apply to the exact inspected working tree, including pre-existing uncommitted changes. PASS means the named local source/test scope passed; production acceptance is separate.

Referral Wallet is embedded in Referral Screen; there is no standalone Wallet screen in this flow. Numbers are fetched from modern settings; referrer earning display is a fixed amount, not an invented percentage. Code/history/balance are loaded on focus, with loading, error and retry/empty states. Copy and Share handlers were invoked against actual transpiled screen with mocked native adapters; code ABC2345 and the Play Store URL were retained correctly. Native clipboard/share-sheet acceptance was not executed.

| Surface | Result | Detail |
|---|---|---|
| Own code display/copy/share code | PASS mocked render/handlers | Native OS behavior UNVERIFIED |
| Shared link | PASS plain code message; no auto deep link | URL does not contain code; manual entry is current implementation |
| Reward amount/settings data | PASS dynamic | Actual production amount unknown |
| Discount/provider disclosure | FAIL REF-02 | Universal 10% offer on Play where actual discount 0 |
| Wallet/provider disclosure | FAIL REF-02 | Terms/implied redemption not qualified for Play |
| Pending/available/earned/expired summary | PASS mocked existing+independent renders | Screen gets RPC; total earned gross not spendable |
| Referral history/status/maturity | PASS source path/existing SQL | joined, purchased_pending, credited, cancelled; available date pending; no infinite hold promise |
| Expiry disclosure | PASS configured new-credit terms | Existing dates retained; individual policy expiry/ledger-event UI physical acceptance UNVERIFIED |
| Errors/empty/retry/focus refresh | PASS source/existing terms mocks | No automated network timeout/long-lived focus poll guarantee; actual device UNVERIFIED |
| Registration restart/recovery | FAIL REF-01 nonterminal JSON | Matching email/network throw guards otherwise PASS |
| Account switch/navigation | PASS source keyed protected groups/persistence | AppNavigator.tsx:183; native acceptance UNVERIFIED |
| Small-screen/large font/layout | UNVERIFIED physical acceptance | ScrollView/flex source is not measured accessibility acceptance |

Admin`Referrals.tsx`supports program enable, friend percent/cap, apply window, fixed reward, hold days, expiry days, referral count limit, Wallet max percent, terms URL, history/status/search, rejection and audit log. `useReferrals`uses request guards and separate audit loading/error/retry. Save strips legacy fields, normalizes expiry 0→NULL and requires single row response; zero-row denial does not silently succeed. Rejection returns whether credit cancelled or already released and warns to admin; it does not pretend to recover all released funds.

Fresh 65 settings assertions,23 admin MFA assertions and four admin Node commands PASS. Negative NaN/Infinity/ranges and zero expiry/NULL handling were exercised. RLS denies student configuration writes and audit history; service-only financial functions are not exposed through a form. No actual setting was saved outside fixtures.

Limitations: verified-phone policy and Wallet product-type arrays are not exposed as complete editable controls in the Referral form. Static admin help text at Referrals.tsx:305 says Notes/Notes bundle and never Videos, while the backend array supports other configured types. Default behavior aligns; owner-configured nondefault types need help-text acceptance. This is a separately identified conditional presentation gap, not proof current production settings are wrong. No automated settings change is recommended.

Configuration timing: order discount/Wallet snapshot at checkout; reward amount/hold/expiry read at settlement then locked into credit policy. Existing pending credit amount/dates remain; expiry from actual release. Program-off stops new benefits/redemption but does not erase balances or stop all release. Admin copy“new orders immediately”must not be interpreted as retroactively changing already pending credits.

Required mobile correction: provider-aware offer/share/terms and pending code classification. No Mobile physical device acceptance or complete admin production acceptance is claimed.
