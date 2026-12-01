# Referral System independent deep audit

Audit date: 29 November 2026 UTC. Scope: Referral only, including its existing Wallet and payment dependencies. Implementation, customer balances, running local DB data, production records/settings, workers, migrations, product prices and INR 1/2 testing entries were not changed. No hosted query or provider call was initiated. Verdicts apply to the exact inspected working tree, including pre-existing uncommitted changes. PASS means the named local source/test scope passed; production acceptance is separate.

**Complete Referral release: NO-GO.** Three confirmed P1 defects were independently reproduced or cross-checked: retryable registration attribution is discarded (REF-01), Play discount/Wallet promises contradict checkout (REF-02), and attribution can succeed after first purchase settlement (REF-03). Confirmed P0:0. No discovered defect was fixed. No duplicate reward, unauthorized Wallet credit, Wallet overdraw, or settlement arithmetic defect was demonstrated in the executed tests.

The passing existing suites do not cover these three failure paths. All required corrections are in [09](09-CONFIRMED-ISSUES-AND-REQUIRED-FIXES.md); all 20 owner questions and separate verdicts are in [10](10-FINAL-REFERRAL-GO-NO-GO.md).

## Fresh evidence

- 31/31 existing Node commands pass, external network blocked by preload guard.
- 27/27 existing SQL/concurrency groups pass on a disposable schema clone; 414 individually named SQL assertions pass within nine of these suites. These counts overlap and must not be added as independent tests.
- 5/5 Deno provider commands pass with cached-only resolution and no network capability.
- 21/21 fresh calculation scenarios pass:7 prices×3provider/Wallet modes.
- Independent negative and concurrency results, including all confirmed failure reproductions, are recorded separately in [08](08-TEST-RESULTS.md). Eight actual specialist sessions were started; children had no terminal/filesystem tools, so all executable work ran through the lead. Child reviews are evidence-only, not eight independent executable audits.

Historical 125 Wallet/Referral assertions are retained separately. The same suite was freshly executed and passed 125 again; this is not 250 independent assertions. All 98 inputs in the selected historical manifest still match; later local definitions were separately checked, with 38 relevant effective function bodies matching source.

## Values and production boundary

Source defaults:10% friend discount capped ₹100 for eligible Razorpay first checkout; fixed ₹50 referrer reward (not a reward percentage);7-day hold; no expiry by default; Wallet cap 50% after discount on configured eligible product types. Every requested calculation uses explicit synthetic settings, never inferred production values.

Retained 27 November hosted projection observed enabled=true, hold 1 day and Wallet 70%, but omitted discount/reward amounts. Latest retained master continuation reports 96 installed migrations and unchanged 169 pre-existing public functions after two shared read-RPC installations; it does not establish remaining Play guard deployment or financial acceptance. Current production reward/discount/expiry/hold and complete behavior are UNVERIFIED. No new hosted query was made.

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

Preservation: unauthorized production changes ZERO; implementation corrections ZERO; applied migrations ZERO; Edge deployments ZERO; worker activations ZERO; live purchases/refunds ZERO. Only this audit directory and disposable/tmp test artifacts were written.
