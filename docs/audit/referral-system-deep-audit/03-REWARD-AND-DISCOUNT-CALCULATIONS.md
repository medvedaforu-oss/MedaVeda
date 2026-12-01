# Reward and discount calculations

Audit date: 29 November 2026 UTC. Scope: Referral only, including its existing Wallet and payment dependencies. Implementation, customer balances, running local DB data, production records/settings, workers, migrations, product prices and INR 1/2 testing entries were not changed. No hosted query or provider call was initiated. Verdicts apply to the exact inspected working tree, including pre-existing uncommitted changes. PASS means the named local source/test scope passed; production acceptance is separate.

Synthetic configuration: program enabled; friend percent 10; cap 100; fixed referrer credit 50; hold 7 days; expiry NULL; Wallet 50%; types notes/notes_bundle; phone verification off; fresh identity; unblocked parties; valid pre-purchase attribution. This explicitly seeded fixture is not a claim about local or hosted configured rows. Wallet scenarios give only the synthetic buyer ₹1000 available credit. Every row uses a different synthetic buyer/referrer/product.

Razorpay:D=clamp(round(P×10/100,2),0, min(cap, P−1)); B=P−D; W=min(floor(B×50)/100, available minus active reservations, B−1) on eligible products when requested; cash=P−D−W. SQL numeric rounding and paise settlement apply. Original/struck-through product price is not the base. No other coupon-stacking mechanism was found in this path. Client-supplied amounts are not pricing authority.

Play:D=0; W=0; cash=P, with verified INR tier/BUY option/owner/product snapshots. Test harness marked only disposable price-sync jobs ready without contacting Google. All seven integer prices≥₹5 are locally supported; this is not evidence that corresponding production SKUs exist. No ₹1/₹2 rows were modified anywhere.

Referrer reward R=referrer_credit_amount rounded to numeric(10,2), under qualification gates. There is no reward-percentage base. Neither list price nor net cash multiplies R. No minimum referral spend or additional reward cap is present beyond configured fixed amount/count.₹50 reward on ₹5 purchase is existing configurable behavior, not an arithmetic defect to “fix.”

| Scenario ID | Product price | Friend discount | Wallet | Final payable | Reward base | Expected reward | Actual reward | Pending credit | Available credit | Result |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| CALC-razorpay-5 | ₹5.00 | ₹0.50 | ₹0.00 | ₹4.50 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay_wallet-5 | ₹5.00 | ₹0.50 | ₹2.25 | ₹2.25 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-play-5 | ₹5.00 | ₹0.00 | ₹0.00 | ₹5.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay-10 | ₹10.00 | ₹1.00 | ₹0.00 | ₹9.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay_wallet-10 | ₹10.00 | ₹1.00 | ₹4.50 | ₹4.50 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-play-10 | ₹10.00 | ₹0.00 | ₹0.00 | ₹10.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay-49 | ₹49.00 | ₹4.90 | ₹0.00 | ₹44.10 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay_wallet-49 | ₹49.00 | ₹4.90 | ₹22.05 | ₹22.05 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-play-49 | ₹49.00 | ₹0.00 | ₹0.00 | ₹49.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay-99 | ₹99.00 | ₹9.90 | ₹0.00 | ₹89.10 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay_wallet-99 | ₹99.00 | ₹9.90 | ₹44.55 | ₹44.55 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-play-99 | ₹99.00 | ₹0.00 | ₹0.00 | ₹99.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay-199 | ₹199.00 | ₹19.90 | ₹0.00 | ₹179.10 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay_wallet-199 | ₹199.00 | ₹19.90 | ₹89.55 | ₹89.55 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-play-199 | ₹199.00 | ₹0.00 | ₹0.00 | ₹199.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay-499 | ₹499.00 | ₹49.90 | ₹0.00 | ₹449.10 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay_wallet-499 | ₹499.00 | ₹49.90 | ₹224.55 | ₹224.55 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-play-499 | ₹499.00 | ₹0.00 | ₹0.00 | ₹499.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay-999 | ₹999.00 | ₹99.90 | ₹0.00 | ₹899.10 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-razorpay_wallet-999 | ₹999.00 | ₹99.90 | ₹449.55 | ₹449.55 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |
| CALC-play-999 | ₹999.00 | ₹0.00 | ₹0.00 | ₹999.00 | Fixed config | ₹50.00 | ₹50.00 | ₹50.00 | ₹0.00 | PASS |


All 21 rows were executed through unchanged pricing/settlement RPCs and observed ledger/balance results. Pending=50 and available=0 at settlement because hold 7. Available after eligible maturity is 50; maturity/expiry timing and refunds are separate life cycle tests. Exact expected and actual dictionaries are in [calculation-results.json](evidence/calculation-results.json).

Additional existing boundaries: phase2 D4 verifies ₹2000 price→₹100 discount cap→₹1900 cash; Wallet W14 verifies ₹500−₹50 discount−₹225 Wallet=₹225 cash; settings 65 assertions cover 0/50/50.01 discount percent,0/10000 credit,1/100 Wallet percent and NULL/no-cap limits. Program-off suites verify both providers sell without new reward/Wallet side effects. Existing current order snapshots are not retroactively repriced.

Current production discount percentage, cap and fixed reward are UNKNOWN. Retained 27 Nov hold 1/Wallet 70 must not be substituted into an invented live calculation matrix without the missing settings and product eligibility.
