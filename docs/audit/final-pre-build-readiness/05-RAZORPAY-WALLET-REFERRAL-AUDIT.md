# Protected financial systems

## Authoritative rules and evidence

Rules are implemented server-side; current production `referral_settings` was not read. Source defaults are not live configuration: friend discount10%, cap INR100, fixed referrer credit INR50 (not a reward percentage), hold7 days, expiryNULL, Wallet maximum50% after discount, eligible product types `notes`/`notes_bundle`, referral apply window2 days, unpaid checkout30 minutes. See `20260925100000_phase2_referral_config_and_product_type.sql:33`. Later settings can override these values; claim no live configured percentage.

Current effective Wallet definitions include `20261114090000_fix5_wallet_expiry_facts.sql:246` (balance), `:261` (no-overdraw), `:295` (deterministic party locks), `:308` (maturity), and `:1068` (`get_my_wallet`). Available balance is available credits minus debit/reversal/expiry facts; pending and earned rewards are distinct aggregates. Expiry is append-only and ties to actual availability through credit policy/consumption records. No unsupported UI field or ability to withdraw cash is invented. Monetary arithmetic uses numeric two-decimal amounts/paise boundaries.

Pricing uses authoritative product price, first-purchase identity/discount reservations, a price-minus-INR1 discount ceiling, Wallet cap `floor(base * wallet_max_percent)/100`, available/reserved funds and owner advisory locks. Failed/unpaid orders do not settle a debit. Existing orders retain snapshots; stale captured orders follow existing debit/compensation/review semantics rather than retroactive repricing. Program disabled denies new discount/Wallet redemption while preserving balances. Verified phones, self/duplicate attribution, signup window, immutable code/unique indexes and shared-network review constrain Referral. No production customer balances were read.

## Synthetic expected versus actual — retained, not newly executed

All125 historical SQL assertions passed in `shared-subset-evidence-final2/phase2_referral_wallet_checks.log`; test and source inputs match their recorded final revision. The suite uses synthetic users/products, runs in a local transaction and rolls back. These examples identify the fixture's10%/50% settings, not live settings.

| Scenario | Expected | Historical actual |
|---|---|---|
| INR500 eligible first purchase | Discount50, cash450 | PASS D2/D3 |
| INR2000 first purchase | Discount capped100, cash1900 | PASS D4 |
| INR500, balance50 | Wallet50, cash450 | PASS W5 |
| INR500, sufficient balance | Wallet250, cash250 | PASS W7 |
| INR500, discount and sufficient Wallet | Discount50, Wallet225, cash225 | PASS W14 |
| Failed order | No debit | PASS W13 |
| Repeated successful settlement | One debit/entitlement/reward | PASS suite's duplicate/idempotency checks |
| Refund in hold | Pending reward cancelled; applicable buyer Wallet restored | PASS F3 and refund restoration checks |
| Refund after release | Append reversal bounded by recoverable funds; unrecovered balance flagged | PASS F8 and recovery checks |
| Client edits/inserts monetary records | Rejected | PASS C1–C5 and RW8 |
| Superseded/stale captured order | Existing debit/review/recovery semantics, no duplicate reservation | PASS E-series |

Fresh commands `razorpay-security-selftest.cjs`, `razorpay-routing-selftest.cjs`, `wallet-terms-selftest.cjs`, `final-referral-persistence-selftest.cjs` all exit0. These use actual source with synthetic/mock transport/UI, not real payment/provider acceptance. Concurrency/expiry/reversal evidence is retained where source-bound; no new concurrent SQL execution occurred here.

## Google Play interaction — explicit financial effect

`20261114090000_fix5_wallet_expiry_facts.sql:840` settlement requires full list price, Wallet amount0 and referral discount0. **Production Play can still qualify the first purchase, record purchase identity, and credit a pending referrer Wallet reward** under existing settings/phone/identity/ownership rules (`:893` onward), with unique referral reward protection. It can affect eligibility for later first-purchase discounts. Therefore “no Wallet redemption” does not mean “no Referral effect.” The lane migration renames and guards the existing settlement implementation rather than changing those reward rules; standalone test settlement is rejected before delegation. Refund/void/reward reversal follows existing server paths. Live provider operation remains unverified.

## Verdict matrices

| Razorpay dimension | Verdict |
|---|---|
| Source correctness in inspected/retained cases | PASS within local evidence |
| Local regression | PASS (fresh security/routing; historical SQL/recovery retained) |
| Production acceptance | UNVERIFIED G06 |
| Preservation in this audit | PASS; no implementation/configuration change |
| Confirmed Razorpay defect / required protected change | NONE demonstrated |

| Wallet requested dimension | Verdict |
|---|---|
| Business-rule implementation | PASS within source-bound local cases; live settings UNVERIFIED |
| Financial integrity in local verification | PASS retained125 assertions; no fresh SQL assertions |
| UI and transaction history | Local rendered terms PASS; native/production UNVERIFIED |
| Google Play impact | SAFE in reviewed lane-isolation cases; production UNVERIFIED; qualifying rewards are intended |
| Production acceptance | UNVERIFIED G06/G12 |
| Required Wallet changes | NONE demonstrated |

| Referral requested dimension | Verdict |
|---|---|
| Business rules, reward calculations, duplicate protection, Wallet integration | PASS within retained source-bound local cases |
| Google Play impact | SAFE within reviewed isolation/production reward design; live acceptance UNVERIFIED |
| Production acceptance | UNVERIFIED G06/G12 |
| Required Referral changes | NONE demonstrated |

Current Git differences include a pre-existing Razorpay compensation worker response-shape guard. It was not introduced or deployed here and is excluded from the remaining Play deployment. Strong shared-table deployment locks in PB-02 can affect Razorpay availability despite preserved financial logic; zero downtime is not established.
