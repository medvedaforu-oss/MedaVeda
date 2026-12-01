# MedVeda final release execution report

**30 November 2026 versionCode approval addendum:** See the [current 1.3.0 owner-confirmation addendum](../medveda-v1.3.0-final/FINAL-RELEASE-REPORT.md) and [exact remote versionCode 18 approval request](../medveda-v1.3.0-final/evidence/VERSIONCODE-18-APPROVAL-REQUEST.txt). The owner has confirmed the registered Upload certificate source and exhaustive bundle/track/draft/pending checks, with 18 unused and unreserved. These supersede the historical pending Console-evidence statements below. All 494 current frozen inputs match their recorded hashes. The remote update awaits explicit approval; the cloud build needs separate approval. No remote update or build has run. Incomplete Metro export remains acknowledged build uncertainty; Merchant Account NOT READY; production NO-GO; unauthorized production changes ZERO.

30 November 2026 UTC. **Production NO-GO. Local build inputs PASS. Signed APK and AAB compilation remain conditional. Unauthorized production changes ZERO.**

The completed master work is accepted, including PB-01/PB-04, 61 selected checks and seven SQL suites. All 16 reports in [the accepted release assessment](../../audit/medveda-final-production-readiness/00-MASTER-EXECUTIVE-SUMMARY.md) were read. This execution found no additional reproducible, authorized application correction. Remaining work requires specific owner evidence, protected-scope approval, hosted deployment or artifact acceptance. Merchant activation alone cannot close it.

The release handoff now includes a [machine-readable input manifest](evidence/release-inputs.json) pinning eight pending migration scopes, the existing exact envelopes, four Edge archives and Android inputs. [Local verification](evidence/local-verification.json) confirms zero drift across 2,933 accepted existing files and 263 accepted report/evidence artifacts. The focused build-input check passed; its initial sandbox child-process EPERM and permitted local retry are recorded. No financial/concurrency suite was repeated. The seven accepted SQL passes cover the full 104-migration fixture, including pending corrections; they do not certify the saved 96-entry production baseline or the two-migration Play path.

## 1 Exact two P1 blockers

| Item and final status | Exact dependency and existing evidence | Minimum remaining action | Local correction possible | Owner approval | Merchant required |
| --- | --- | --- | --- | --- | --- |
| **PB-02 — BLOCKED BY OWNER APPROVAL** | Saved deployed Play contracts differ from prepared lane-aware source. Legacy 2-argument creation and 6-argument settlement become denial wrappers; current production uses 3/7 arguments. [Exact retained request](../../audit/medveda-master-production-release/continuation/REMAINING-PLAY-DEPLOYMENT-APPROVAL-REQUEST.txt). | Establish supported client/track/route inventory, pending receipts/callbacks and delayed worker obligations; select a safe transition and compatible schema/Edge order; approve exact envelopes and bounded postflight. | Compatibility packaging is local; no new source defect demonstrated. Deployment cannot be completed locally. | Yes, for hosted reads/writes and any operational transition. | No for preparation and schema/Edge compatibility. Yes for subsequent provider acceptance. |
| **PB-03 — BLOCKED BY EXTERNAL DEPENDENCY** | Saved inspection found two active INR5 Notes products ineligible, zero eligible production Notes/tiers/mappings. The failed eligibility predicate remains unknown. [Catalog result](../../audit/medveda-master-production-release/continuation/catalog/result.json). | Supply sanitized aggregate eligibility evidence or authorize bounded read-only predicate diagnosis; identify the demonstrated cause before proposing a correction. Complete provider availability separately. | No evidenced local content/configuration correction. Price is not established as the cause. | Yes for hosted diagnosis; any future correction requires a concrete authorized scope. | No for eligibility diagnosis. Yes for provider catalog and purchase acceptance. |

PB-03 evidence must distinguish active state, existing price validation, course presence, scope/type/bundle-year shape, matching active Notes/PDF and chapter/subject/year/course relationships, and bundle coverage. Counts must preserve each existing predicate and identify which fails. No customer rows, product mutation, provider request or repricing is authorized.

## 2 Exact five P2 dispositions

All five are merchant independent. All remain owner blocked; prepared local proposals are preserved unchanged.

| Item | Exact defect or dependency and evidence | Minimum action and final status | Local correction and approval |
| --- | --- | --- | --- |
| **PLAY-ANALYTICS** | Frozen digest+lane path fails “explicit paid test order inflated production revenue.” Existing `20261127121000_explicit_test_analytics_isolation.sql` passes retained isolated evidence. [Accepted resolution section 9](../../audit/referral-system-deep-audit/remediation/MINIMUM-PRODUCTION-DEPLOYMENT-RESOLUTION.md). | Apply after lane only through a separately approved atomic envelope, or obtain an explicit evidence-backed owner disposition. **Existing correction prepared; deployment blocked.** | Correction already exists locally. It is outside the frozen two-schema approval. |
| **RECOVERY-LEASE** | Expired, unreplaced processing lease can complete the null-refund retry branch of `finish_razorpay_compensation(text,uuid,text)`. Retained before/after REF-03 reproduction; this branch issues no refund/reversal. [Resolution section 7](../../audit/referral-system-deep-audit/remediation/MINIMUM-PRODUCTION-DEPLOYMENT-RESOLUTION.md). | Exact minimal proposal adds `and lease_until>now()` to that branch's lease/status predicate. **Protected correction pending approval.** | Not authorized for a new implementation edit. The existing mixed worker proposal already contains it; that does not authorize the mixed migration. Approval must cover exact scope plus active/expired/replaced/attempt-12/non-null branch checks. |
| **WORKER-RETRY** | Saved baseline lacks prepared exhausted-claim/crash fences. [`20261127120000_worker_crash_retry_fences.sql`](../../../supabase/migrations/20261127120000_worker_crash_retry_fences.sql) mixes Play job/catalog recovery and protected Razorpay compensation changes. | Resolve exact deployed-worker compatibility and approve a bounded migration envelope or evidenced recovery disposition. **Mixed proposal retained; deployment blocked.** | Existing local proposal; no silent extraction, amendment or blanket deployment. Protected scope needs explicit approval. |
| **SEC-TOKEN** | Owner-bound RLS does not hide receipt/token columns. Existing `20261126190100_private_payment_tokens.sql` revokes table-wide SELECT and grants metadata columns. [Compatibility evidence](../../audit/play-production-readiness-final/day-2-evidence/compatibility-results.json). | Establish supported-client projections and exact order. Privacy after lane grants the lane column; privacy before lane does not. Wildcard reads fail in both privacy scenarios. **Correction prepared; compatibility/deployment blocked.** | No new local fix needed. Owner must accept supported-client transition and exact ACL envelope. No cross-user exploit is asserted. |
| **SEC-ADMIN** | Missing admin-policy state must fail closed. Existing `20261127132000_admin_policy_fail_closed.sql` and [`medium_admin_policy_checks.sql`](../../../supabase/tests/medium_admin_policy_checks.sql) cover the condition. Live singleton absence is not established. | Approve the existing exact patch or demonstrate an equivalent enforced invariant; retain explicit MFA-off/AAL1 and MFA-on/AAL2 semantics. **Correction prepared; deployment blocked.** | No new local fix needed. Hosted authorization change requires exact approval; no lane dependency is established for this patch. |

## 3 Authorized bugs fixed

**No additional application bugs fixed in this execution.** PB-01 and PB-04 remain accepted and hash-unchanged. Every remaining demonstrated implementation correction is already prepared or touches expressly protected recovery behavior. No speculative edit is justified.

New files are confined to this release handoff. Prepared build commands add the installed CLI's `--freeze-credentials` flag to prevent credential updates in noninteractive mode. Application source, configuration, dependencies, prices, UI, Razorpay, Wallet/Referral rules, approved migrations and frozen payloads remain unchanged.

## 4 Remaining merchant independent blockers

1. REF-03 actual authenticated/service invocation isolation, effective deadlines, same-buyer waiting budgets, current worker/ingress identity, durable replay inputs/capacity and deployment principal evidence.
2. An existing approved admission/cutoff/drain/resumption mechanism covering attribution, both providers' settlement, reversals, compensation, delayed provider callbacks and privileged callers. A zero-active-transaction snapshot does not establish a boundary.
3. PB-02 client/receipt/callback transition and exact compatible deployment; all five P2 dispositions; PB-03 eligibility diagnosis.
4. Selected deployment order and current baseline/principal confirmation. Existing REF-03 and Play envelopes cannot simply be concatenated.
5. EAS account/environment, intended remote version and existing signing identity evidence; separate authorization for one remote build.
6. Exact artifact inspection and scoped device/account/content/security/privacy acceptance; applicable Console listing, eligibility/testing, reviewer access and policy requirements.

Owner-supplied equivalent sanitized exports can satisfy the evidence requests without new hosted inspection. These are the existing release gates, not additional audit tasks.

## 5 Remaining merchant dependent blockers

Existing Merchant Account activation; confirmed Google account/credential authority; existing eligible product availability and India/INR BUY mapping; separately authorized provider catalog synchronization; actual purchase/receipt verification/consumption; pending/restart/duplicate/refund/reconciliation and worker delivery acceptance. Preserve prices and INR1/INR2 testing entries. No provider call or product mutation was performed.

## 6 Backend deployment approval requirements

Target is `xbvenkfmesugrbjuufyw`. Saved baseline is 96 entries, not a statement about current hosted state. Both shared history/destination migrations (`20261126190000`, `20261127130000`) are already installed in accepted evidence and must not be reapplied. [Release inputs](evidence/release-inputs.json) retain full hashes, dependencies and protected effects for all eight absent versions.

**REF-03:** unchanged migration SHA256 `2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878`; existing envelope SHA256 `6e1d446102d82f7ea0855e9dc3dcf160cd10dfb8821edaba78f670ee8f964e7b`; production input SHA256 `fe6bfcb250b91519bfc35ad2cde79078e884f115cd4927c89dd8bb442a2fbcdc`. Its accepted isolated path is 96→97, excluding the other seven pending migrations. Local atomic mechanics PASS is reused. The [latest runtime closure](../../audit/referral-system-deep-audit/remediation/REF-03-FINAL-RUNTIME-BLOCKER-CLOSURE.txt) withholds an actionable deployment approval until runtime/transition/principal prerequisites pass. Owner should provide exports named in the [existing bounded read-only request](../../audit/referral-system-deep-audit/remediation/evidence/ref03-runtime-blocker-closure/owner-readonly-request.txt), or separately authorize precisely that request.

Conditional REF-03 execution uses one dedicated connection, 120s watchdog, local lock 2s/statement 30s/idle 30s/PG17 transaction 90s limits, EXCLUSIVE ledger lock, two exact replacements and one original-script ledger entry in one transaction with one executable COMMIT. Bounded postflight uses statement 10s/lock 2s/idle 15s and checks both expected definition hashes, unchanged ACL/owner/attributes and the exact original ledger payload. Unknown commit means bounded read-only reconciliation, never automatic resend. Observation must cover at least a 180s lease plus applicable retry/completion horizon; retries can reach 3600s. Numeric production capacity thresholds cannot be inferred from local tests.

**Play digest and lane:** the preserved [envelope manifest](../../audit/medveda-master-production-release/continuation/local-release/remaining-play-deployment/manifest.json) pins digest envelope `8bcfbe101e87906685874d0bdf939fa6e40ca86f042f3c632c857a55f82f72c2` for 96→97 and lane envelope `9f35cb49b5d30d9ae9f2d1d9296832689927ac30fe785b6a03c66a13ccc7c77e` for 97→98. Limits are lock 5s, statement 30s/120s respectively, idle 15s and operator watchdog 180s per migration. Preserve full baseline/source/ACL/index/dependency preflight, original payload ledger recording and stop-on-drift behavior.

If REF-03 ships first, digest/lane would be 97→98→99; analytics alone afterward would reach 100. **Those counts are arithmetic, not prepared deployment approval.** New exact envelopes and parity inputs must include the changed parent baseline and REF-03 fingerprints. If Play ships first, the existing 96-baseline REF-03 envelope is likewise invalid. Current runtime/transition evidence and a selected approved order are unavailable; no combined production envelope or deploy runner is released. Changing only expected counts would remove necessary protection. Security/recovery scopes also need their own selected baselines and atomic envelopes. Retention review infrastructure may defer; accurate deletion/retention disclosures still require owner acceptance.

After approved compatible schema/transition, deploy only these pinned Edge archives, in order:

| Order | Endpoint | Archive SHA256 | JWT |
| --- | --- | --- | --- |
| 1 | verify-play-purchase | `95fb4d7d342ecf1100f27f9caedc8e7249067df012db5ade554eeac281d51a75` | true |
| 2 | create-play-order | `9f68f187d0e8d6cbfbafd4eb427d6570b722f854341f401e2b9c4012f25380a3` | true |
| 3 | play-payment-worker | `0fff5b777c6ffbd00eacabdfcbb6af9fb569e17c2c22e8ff9ecec0fa52111c06` | false |
| 4 | sync-play-catalog | `c5a924689286b259a7653e535f64f2f0ab4dcd6fbbd66d9833265f7d050de6c5` | false |

Archive paths and closures are in release-inputs.json. The worker endpoints retain dedicated cron-secret authentication. Deployment does not authorize worker activation, invocation or provider access. Postflight must verify exact named service-only 3/7-argument contracts, old-call denial wrappers, six valid/ready digest indexes, lane constraint/guard, shared RPCs, protected fingerprints and deployed source/JWT revisions.

**Worker/recovery compatibility remains conditional:** retained deployed Play revision 7 and compensation revision 3 differ from current local source. Play claims up to 20 jobs at concurrency 4; waiting within the batch consumes its three-minute lease. Compensation claims one job per invocation; process death need not reach its catch/retry path. Individual 15s provider aborts do not bound a whole worker. Preserve leases, dispatch fences, attempts, cursors, durable receipts and reconciliation ownership. No worker pause, checkout disablement, lease extension or financial retry is authorized. A hash-only event receipt alone is insufficient independent replay evidence.

## 7 Exact owner signing and version evidence

Retained owner evidence confirms MedVeda, `in.medveda.app`, version `1.2.3`, historical testing versionCode `17`, intended `play-billing-production`, remote version management and production project `xbvenkfmesugrbjuufyw`. Historical testing AAB upload-certificate SHA256 is `8C:95:98:E4:EA:07:22:BC:D6:F2:69:0B:10:60:B0:01:D9:FF:F6:19:F7:C1:8B:4B:3B:B5:B0:92:A4:CB:F3:00`. This fingerprint does not establish the current registered Console upload certificate or current EAS credential association. The owner explicitly confirms those facts remain unverified.

Provide dated sanitized evidence for:

1. Play Console application/package `in.medveda.app`; highest used versionCode across all tracks, drafts and inactive releases, plus reserved/pending candidate codes. Supply the exact intended unused eligible code and the corresponding EAS remote Android version. No code is inferred from historical 17. Production profile has `autoIncrement:false`.
2. Play Console **App integrity → Upload key certificate** SHA256, with SHA1 as supplementary evidence; existing EAS Android credential identity and certificate fingerprint proving the match. Distinguish upload certificate from Play app-signing certificate. Do not supply a private key/password or create a replacement key.
3. EAS project `2d642c70-8ec1-4d7b-a388-2f2f99e8a8df`, owner `ganeshp0305`, authorized account and existing credential association. Confirm production environment public inputs and Firebase file for `in.medveda.app`, without exposing secret values.
4. For preview, confirm existing usable signing identity, effective preview environment, intended remote code and clean-install/update strategy. A sideloaded testing APK does not require an unused Play upload code merely to compile; replacing an installed app still depends on signer/version compatibility.
5. Approve exactly one named profile, frozen inputs, builder/resource scope and allowed account quota/cost. No paid overage, automatic retry, credential replacement, upload or submission. Cloud builder image/toolchain resolution remains to be recorded from the actual build.

Remote version management injects the EAS version into native builds; changing source `android.versionCode` would not establish the intended remote code. [Expo version documentation](https://docs.expo.dev/build-reference/app-versions/). Upload and app-signing keys have distinct roles. [Android signing documentation](https://developer.android.com/studio/publish/app-signing).

## 8 Testing APK compilation readiness

**Local preparation PASS; signed remote compilation conditional on item 7 and separate build approval.** Existing `preview` is an internal APK with production Supabase and the default Razorpay route. It is not an isolated payment sandbox and does not exercise native Play billing. No Merchant Account or Play Console certificate evidence is inherently needed to compile this general testing APK.

Preview has no explicit `environment`; Expo's documented selection resolves this internal non-development-client profile to `preview`. Actual account variables still need confirmation. [Expo environment selection](https://docs.expo.dev/eas/environment-variables/usage/). No profile/configuration change was made.

## 9 Production AAB compilation readiness

**Local preparation PASS; final signed candidate compilation conditional on item 7 and separate build approval.** Existing `play-billing-production` is a store AAB, EAS production environment/channel, remote credentials, provider `play`, distribution `google-play-production`, runtime `1.2.3-standard-play-production-v1` and OTA disabled. Identity is `in.medveda.app`, app version `1.2.3`, EAS remote version source; source versionCode is unset.

Installed inputs are Expo 57.0.34, React Native 0.86.3, React 19.2.3 and pinned expo-iap 3.4.4. The pre-install hook removes the expo-iap autolinking exclusion only under the exact Play builder configuration. The focused test verified both Play profiles using temporary manifests and native autolinking, required upload sources/assets/Firebase, package matching, exclusions and IAP pinning. Do not substitute `--local` or mutate the hook.

Release intent includes R8/resource shrinking, no cleartext/backup and blocked broad storage/overlay permissions. Exact Play metadata guards reject test configuration and provider/server secrets. Production routing is distinct from standalone test routes; compiled test-code exclusion and effective merged permissions still require the actual artifact. The EAS archive's exclusion of secrets/generated native directories is not proof that every test file is absent from its source upload. Native compilation, generated Billing dependency/permission, ABI/16KB alignment and installation are not established by mocked/fixture tests. Historical versionCode17 AAB is not the final artifact.

Merchant activation is unnecessary for compilation. Correct signing and an eligible code qualify the intended upload candidate; a compiler's ability to build a reused code would not establish Play eligibility.

## 10 Exact build commands

Prepared and **unexecuted**. Run only the separately approved single command after its evidence gates pass, from `/home/ganeshp8545/AyurPulse/mobile-app`.

Testing APK:

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build --platform android --profile preview --freeze-credentials --non-interactive --no-wait
```

Production AAB:

```bash
EAS_NO_VCS=1 EAS_PROJECT_ROOT=/home/ganeshp8545/AyurPulse/mobile-app eas build --platform android --profile play-billing-production --freeze-credentials --non-interactive --no-wait
```

Installed EAS CLI 24.14.0 help confirms every flag. No CLI/dependency upgrade was made. `--freeze-credentials` prevents credential updates; it does not verify the registered certificate or grant build/cost approval. Neither command auto-submits. Backend/provider acceptance can remain open for an explicitly approved validation build, whose artifact remains unqualified for release.

## 11 Device and artifact acceptance checklist

- [ ] Record exact build ID, resolved profile/environment/toolchain, artifact path and SHA256. Match package, versionName, intended remote versionCode and upload signer; inspect APK signer separately from Play-distributed signer.
- [ ] Validate AAB with bundletool; inspect merged manifest, min/target SDK, native Billing dependency and permission, production backend/provider/runtime/Firebase, OTA-off, debuggable/test flags, permissions, R8 mapping, ABIs, ELF and generated APK ZIP/16KB alignment. Run the existing inspector with `--play-production`, actual manifest and exact release config. Use a device with a 16KB page size where available.
- [ ] Clean install and, with matching signer, upgrade the intended prior build; startup/restart/back/deep links/slow network and notifications/OS permissions. Verify no unintended layout change.
- [ ] Scoped QA identities: register/login/OTP, refresh/logout/revocation, password recovery, cross-account denial and approved account deletion/retention behavior.
- [ ] Catalog/search/course selection, free and existing entitled content, native PDF expiry/ownership, paid Notes online-only behavior, offline cleanup, Question Papers picker/large PDF, video/quiz resume/sync, history/restore and content navigation. Use authorized fixtures; do not create live payments.
- [ ] Confirm admin MFA/authorization and privacy/deletion disclosures against the actual deployed configuration using separately approved acceptance scope.
- [ ] After merchant/provider readiness and separate authorization: install exact AAB through the eligible Play test track; validate actual catalog mapping, purchase/pending/cancel/restart/duplicate/restore, server proof before consumption, refund/reversal and worker reconciliation. Preserve receipts and existing financial rules.
- [ ] Complete applicable track/testing eligibility, listing/reviewer access, content rating, Data Safety/privacy/deletion and prelaunch requirements; obtain separate upload, submission and publication approvals.

## 12 Final production decision

**NO-GO.** The two operational P1 blockers and five P2 dispositions remain open. No new local source correction is justified. The merchant-independent handoff and existing artifacts are pinned, but runtime/transition/security deployment evidence, owner signing/version/build inputs and exact artifact/device acceptance remain incomplete. No final APK/AAB was compiled; no remote build was authorized or started.

Precise next owner actions are to supply the item 7 build evidence and existing runtime/transition exports, supply PB-03 eligibility aggregates or approve the existing bounded read-only scopes, select the exact protected/security and deployment order after prerequisite evidence passes, then separately approve one concrete build command. Any new operational interruption must be specified and approved separately. These restrictions come from the accepted [owner requests](../../audit/medveda-final-production-readiness/13-EXACT-OWNER-APPROVAL-REQUESTS.md) and the current request's explicit protected-system/build limits.

No hosted access/change, production configuration change, financial operation, provider request, product mutation, repricing, backup work, worker pause, purchase disablement, signing change, remote build or publication occurred. Unauthorized production changes remain **ZERO**.

The owner's latest response permits only evidence preparation and asks for the missing evidence requiring owner action. The retained REF-03 exports were inspected: `runtime-source-evidence.json` identifies historical worker archives and the 30 November metadata observation; `postgrest-config.json` contains schema/search-path/pool fields, not effective isolation/gateway/Edge/cancellation budgets; saved job flags/cadences do not establish current delivery or recovery capacity. The existing testing-client transition sheet explicitly leaves its caller/receipt/cutover fields unknown. These exports do not close the requested current runtime/transition evidence.

If owner-supplied exports are unavailable, the exact **unexecuted read-only scope** is the linked REF-03 owner request: project `xbvenkfmesugrbjuufyw`, organization `wkqgfqmqukvhyyrlarzg`; one identity lookup; at most 12 before/after metadata reads over its six named endpoints and at most six changed/incomplete source bundles totaling 100 MiB, parsed without execution; existing sanitized 24-hour telemetry capped at 1,440 buckets/2 MiB; effective platform configuration and owner operational records; and one catalog-only deployment-principal/ledger-schema request under 10s statement/2s lock/15s idle limits. Stop on identity drift, cap or error, with no automatic follow-up. Provider access, financial probes, new instrumentation, raw customer records and operational changes are excluded. Existing application-path evidence, replay preservation, numeric budgets and a safe boundary still require the operator; permission to read cannot manufacture missing telemetry or infrastructure.

PB-03 separately needs owner-supplied aggregate predicate results, or a separately approved one-transaction `BEGIN READ ONLY`/`ROLLBACK` query against the existing eligibility inputs, capped at 15s statement/1s lock/15s idle, returning only counts per named predicate and an observation timestamp. Stop on error; no automatic retry, customer records, catalog mutation or Google access. This is the minimum missing diagnosis; no new query has been represented as reviewed or executed.

## 13 Independent reviewer verdict

Five focused specialists were actually assigned, staged within the session's three-specialist concurrency limit: operational P1, security/recovery, backend compatibility, Android, and independent QA. Each reported no filesystem/execution tools. The lead executed repository inspection, hash checks and the focused local build-input check. Operational, P2 and Android reviewers received actual report/file excerpts; independent QA received the execution findings and final report contents. Their review is independent reasoning over supplied evidence, not independent repository execution or full-system recertification.

Independent QA verdict: **production NO-GO; accepted local work can be reused; no additional authorized source fix established.** Prepared envelopes do not close operational blockers, the 104-fixture cannot certify the two-schema path, and unknown version/signing identity prevents unconditional final-AAB readiness. Final report review and its exact limits are recorded in [review evidence](evidence/independent-review.txt).
