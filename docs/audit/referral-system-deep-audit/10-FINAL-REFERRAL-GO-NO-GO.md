# Final owner verdict

Audit date: 29 November 2026 UTC. Scope: Referral only, including its existing Wallet and payment dependencies. Implementation, customer balances, running local DB data, production records/settings, workers, migrations, product prices and INR 1/2 testing entries were not changed. No hosted query or provider call was initiated. Verdicts apply to the exact inspected working tree, including pre-existing uncommitted changes. PASS means the named local source/test scope passed; production acceptance is separate.

**NO-GO for complete Referral production release.** Existing tests and core arithmetic pass, but three fresh confirmed P1 defects remain. Production/native acceptance is not established. No implementation correction has been made.

| Referral component | Expected behavior | Actual behavior | Test result | Issues | Required correction |
|---|---|---|---|---|---|
| Business rules | Authoritative settings and provider policy | Fixed reward/config-driven discount; defaults reconciled with retained settings | PASS locally; current settings UNVERIFIED | REF-02 disclosure | Provider-aware disclosures; confirm current config |
| Code generation/share | Unique stable own code and truthful offer | 64 concurrent synthetic profiles/unique valid codes; copy/share correct code; offer misleading on Play | PASS code; FAIL offer | REF-02 | Correct offer wording |
| Registration attribution | Immutable own attribution, recover interrupted registration | Serial safety checks pass; retryable result loses saved code; purchase race accepts late attribution | FAIL | REF-01, REF-03 | Retry classification and buyer-lock serialization |
| First purchase | One qualified purchase across providers | Shared marker and reward uniqueness pass; attribution boundary races | FAIL overall | REF-03 | Serialize attribution with settlement |
| Discount calculation | Server-authoritative Razorpay benefit; Play 0 | All 21 requested-price scenarios match actual formulas | PASS locally | None in arithmetic | No formula change |
| Referrer reward | One configured fixed credit to correct referrer | Fixed 50 pending under synthetic defaults, independent of spend; unique reward | PASS tested attribution already valid | REF-01/03 can omit attribution | Fix attribution only |
| Wallet life cycle | Pending→release→available→redemption/expiry | 125 fresh suite assertions and maturity/expiry/Wallet races pass | PASS tested scope | No Wallet implementation defect confirmed | No Wallet change justified |
| Refund/reversal | Cancel pending; bounded append reversal; no overdraft | Existing life cycle/refund/recovery and synthetic cases pass; unrecovered amount flagged | PASS in executed scope | Production acceptance open | Review actual provider acceptance evidence |
| Security/concurrency | No direct financial mutation or cross-user leakage | RLS/ACL/admin/identity checks pass; eligibility race confirmed | FAIL eligibility boundary | REF-03 | RPC lock/check correction |
| Razorpay | Verify capture before atomic settlement/reward | Mocked verification and real SQL idempotency/refund races pass; no live transaction | PASS local dependency; end-to-end UNVERIFIED | Shared REF-01/03 | Fix attribution; retain protected billing |
| Google Play | Verified production purchase rewards; test isolation; no discount/redemption | Local guarded path passes; retained hosted deployment lacks reviewed lane/hold changes | PASS local settlement; production UNVERIFIED | REF-02; retained PB-02/PB-03 | Disclosure correction and separately approved pending deployment/acceptance |
| Mobile UI | Accurate numbers, states and provider terms | Config-driven numbers/copy/balances pass; universal Play benefit claims fail | FAIL; device UNVERIFIED | REF-02 | Provider-aware copy; physical acceptance |
| Admin configuration | Authorized validated settings with audit history | Limits 65, admin 23 assertions, saving/rejection/history mocks pass | PASS tested controls; current production UNVERIFIED | No confirmed settings-write defect | No setting change; verify configured values |
| Local readiness | All required Referral paths correct | Three reproducible P1 defects remain despite passing existing tests | NO-GO | REF-01–03 | Owner-approved corrections and targeted retest |
| Production acceptance | Current deployed sources/settings and behavior accepted | No new hosted/provider/device checks; retained cutover/catalog/acceptance gates open | UNVERIFIED / NO-GO | P2 acceptance gaps; retained blockers | Separate bounded approval/evidence; no automatic deployment |

## Twenty explicit answers

1. **Complete system correct?** FAIL. Three confirmed P1 defects remain.

2. **Code generation correct?** PASS locally: unique, protected codes; 64 concurrent synthetic registrations produced 64 valid distinct codes. Physical sessions and a forced random collision are UNVERIFIED.

3. **Registration attribution correct?** FAIL. Retryable JSON responses delete the saved code (REF-01), and attribution can succeed after first settlement (REF-03).

4. **Exact friend discount?** Razorpay uses the configured percentage of selling price and configured cap. Source defaults are 10%, capped at ₹100, leaving at least ₹1 before Wallet use. Play discount is ₹0. Current production percentage and cap are UNVERIFIED.

5. **Exact referrer reward?** A fixed configured credit, default ₹50, for an eligible first purchase through either provider. Current production amount is UNVERIFIED.

6. **Reward calculation base?** No percentage base: the reward is the fixed referrer_credit_amount. The friend discount uses product selling price; Wallet cap uses price after discount.

7. **When pending Wallet credit?** Within the first qualifying successful settlement transaction, after authoritative payment verification. Registration, order creation and pending payment do not create it.

8. **When available?** At or after available_at when release processing runs, provided no dispute or review holds it. Default hold is seven days. Retained 27 November production evidence observed one day; current value is UNVERIFIED.

9. **When expiry?** NULL means no expiry by default. For configured nonlegacy credits, the duration starts when the credit actually becomes available. Existing credit policies retain their facts. Current production duration is UNVERIFIED.

10. **Wallet redemption correct?** PASS in covered local Razorpay cap, reservation, debit, refund and no-overdraw cases. Play does not support Wallet redemption. Production acceptance is UNVERIFIED.

11. **Duplicate rewards possible?** None occurred in eight-session duplicate settlement or the two mixed-provider races. Unique reward and first-order constraints protect the tested cases; this is not a guarantee about unverified production execution.

12. **Refunds and reversals correct?** PASS in all eight independent lifecycle cases across both providers and in both nine-session refund/settlement/maturity races. Pending cancellation and bounded recovery after spending are correct locally. Unrecovered value is flagged; live provider acceptance remains UNVERIFIED.

13. **Razorpay integration correct?** PASS for covered local verification, settlement, retry and reversal dependencies. Shared Referral attribution still FAILS. Live Razorpay acceptance is UNVERIFIED. No Razorpay billing correction is proposed.

14. **Google Play integration correct?** PASS for local full-price settlement, qualifying reward, receipt and test-isolation guards. Mobile financial disclosures FAIL. Current deployed guards and acceptance are UNVERIFIED; retained cutover blockers remain.

15. **Can testing generate real rewards?** Current local guarded routes prevent shared test rewards. Retained hosted source lacked these reviewed protections and could reach shared financial logic under its gates. Current deployed exposure and historical contamination are UNVERIFIED.

16. **Security or financial vulnerabilities?** REF-03 is a raceable eligibility boundary; REF-01 loses eligible benefits; REF-02 misstates financial offers. No P0 unauthorized credit, overdraw or cross-account financial write was demonstrated.

17. **Mobile UI accurate?** FAIL for Play discount and Wallet claims. Dynamic settings, code copy/share and balance renders passed mocked checks. Physical-device, small-screen and large-font acceptance are UNVERIFIED.

18. **Admin settings correct?** PASS for local validation, authorization, settings audit, save and rejection controls. Current production values and nondefault product-type help text acceptance are UNVERIFIED. No settings were changed.

19. **Are changes required?** Yes: owner-approved corrections for REF-01, REF-02 and REF-03. No reward, discount, limit, Wallet or Razorpay business-rule change is proposed.

20. **Ready for production release?** NO-GO. Resolve the three P1 defects and close current deployment, configuration, provider and native acceptance gaps. Unauthorized production changes: ZERO.

## Separate verdicts

| Area | Verdict |
|---|---|
| Referral business rules | PASS source authority/provider policy; production values UNVERIFIED |
| Referral calculations | PASS 21 fresh financial scenarios |
| Registration attribution | FAIL REF-01/03 |
| First-purchase qualification | FAIL boundary serialization; PASS one-reward settlement guard |
| Wallet integration | PASS executed local invariants; production UNVERIFIED |
| Financial integrity | FAIL complete benefit/attribution correctness; PASS covered ledger/arithmetic |
| Security | FAIL eligibility race; PASS covered RLS/grants |
| Razorpay integration | PASS local protected dependency; overall Referral FAIL; production UNVERIFIED |
| Google Play integration | PASS local settlement/isolation; FAIL disclosures; production UNVERIFIED |
| Mobile UI | FAIL REF-02; physical acceptance UNVERIFIED |
| Admin configuration | PASS local controls; current config UNVERIFIED |
| Local readiness | NO-GO |
| Production acceptance | UNVERIFIED; release NO-GO |

## Evidence accounting and owner action

Fresh:31 Node commands PASS;27 SQL/concurrency groups PASS including 414 named assertions;5 Deno commands PASS;21 calculation rows PASS. Independent additional negative/race probes and attempt limitations are in 08 and evidence/scenario-index.json. Historical 125 assertions remain historical; fresh 125 rerun is already in the 414 named count. Eight actual specialist sessions existed but child tool access was unavailable; lead executed all tests and consolidated independent reviews of supplied evidence.

Owner approval is required for future corrections listed in 09. Stop at this audit and fixes list:no deployment, migration, worker activation, live purchase/refund, backup, sales disable or balance adjustment has been performed. Unauthorized production changes:ZERO.
