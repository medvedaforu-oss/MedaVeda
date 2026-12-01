from pathlib import Path
import json,re,hashlib,subprocess
E=Path(__file__).resolve().parent;R=E.parents[3];OUT=E.parent/'POST-REMEDIATION-FULL-PROJECT-AUDIT.txt'
I=json.loads((E/'inventory.json').read_text());D=json.loads((E/'database-summary.json').read_text());A=json.loads((E/'aab-source-comparison.json').read_text());B=json.loads((E/'baseline-manifest.json').read_text())
def ref(path,needle):
 lines=(R/path).read_text().splitlines()
 for n,l in enumerate(lines,1):
  if needle.lower() in l.lower():return path+':'+str(n)
 raise ValueError((path,needle))
sections=[]
def add(s):sections.append(s.strip()+'\n')
add(f'''MEDVEDA — PHASE 5: INDEPENDENT POST-REMEDIATION FULL PROJECT AUDIT
2026-11-27 UTC | Repository: /home/ganeshp8545/AyurPulse
FINAL PRODUCTION VERDICT: NO-GO
Audit-only: no application, test, migration, CI, deployment or prior-report changes.

1. EXECUTIVE SUMMARY

The remediation substantially improves the local candidate. Fresh PostgreSQL
replay and regression execution independently support the core financial hold,
settlement atomicity, lane boundaries, token privacy, owner history/destinations,
admin MFA policy and worker fencing. Prior reports were verification targets;
the results below are from this audit's executions against the preserved tree.

Two additional defects were reproduced with actual implementation modules and
synthetic local ports: PA-01 MEDIUM, unpaginated order reads can prevent Play
recovery for accounts exceeding the API row cap; PA-02 LOW, a reused web Notes
viewer retains its previous document after route parameters change. PA-02 is a
component-state reproduction, not an observed browser/native visual defect.
No new Critical or High exploit was established. This is not proof of absence.

Actual results:
 - 103 migrations replayed successfully; 55 registered principal SQL suites pass.
 - 1,022 successful ASSERT executions in 11 evidence-instrumented SQL copies.
   Original suites also ran unchanged. Fourteen older suites: 571 PASS / 0 FAIL.
 - Real independent-session settlement, wallet/discount/provider-creation races
   pass; worker regression reports 39 checks and five eight-session races.
 - Broad source runner: 239/241 passed initially. Two nested-process EPERM
   failures subsequently passed with reviewed local process permission.
 - Deno unit bundle: 77/77; lifecycle: 53/53; payment-state screens: 36 cases;
   Play authorization boundaries: 174 cases; worker boundaries: 101 cases;
   manifest mutations: 23; runner guards: 18/18 on permitted execution.
 - Mobile/admin TypeScript, lint, 26 Edge entrypoint/PDF-worker cached checks pass.
 - All {len(B):,} pre-audit Git-visible files remained byte-for-byte unchanged.

H03 and M02 have residual recovery incompleteness (PA-01); H05 remains partially
fixed operationally; M08's full retention lifecycle remains blocked on owner/legal
decisions. Hosted parity, current provider configuration, schedulers, signed final
artifact and physical-device acceptance remain unverified. Another scoped
remediation phase is required for PA-01, with PA-02 corrected for supported web
use. No production sales, build, deployment or hold removal is authorized by this
report. Production remains NO-GO until mandatory gates have independent evidence.

2. SCOPE, METHOD AND LIMITATIONS

Read the original consolidated COMPLETE-READ-ONLY-AUDIT-20261127.txt, REPORT.txt,
HIGH-BUG-FIX-REPORT.txt, HIGH-BUG-FIX-REPORT-V2.txt,
HIGH-BUG-DATABASE-VERIFICATION-REPORT.txt, MEDIUM-BUG-FIX-REPORT.txt and
LOW-BUG-FIX-REPORT.txt. Followed current callers through navigation, resource hooks,
repositories, payment factory/handlers, SQL declarations and installed local
catalog definitions. Inspected all current screen and Edge entrypoint inventories;
focused runtime/negative-path coverage is enumerated below. No whole-project
line/branch coverage percentage was measured or claimed. Not every branch of all
177 installed SQL functions was executed; their definitions/ACLs are retained.

Source-verification means current code and local synthetic behavior, not a real
Supabase Auth gateway, PostgREST service, Storage service, provider or native UI.
The PostgreSQL support stub supplies Auth/Storage roles/functions/grants and a
no-op cron substitute. It cannot certify deployed Auth/MFA/JWT signing, real Storage
semantics, cron/pg_net/Vault delivery or provider acceptance. No hosted account,
production/staging database, live provider, SMTP/FCM delivery or physical device
was accessed. No intrusive external scanning or network advisory refresh occurred.

The audit used existing local tools/dependencies. rg is unavailable (first search
exited 127); Python/find/grep were used thereafter. mobile-app/AGENTS.md requires
versioned Expo documentation before writing application code; no application code
was written. No subagents, external messages, skill/plugin writes, builds,
exports, prebuilds, deployments or Git mutations were performed.

The unmodified broad runner dynamically discovers current tests; --full was NOT
used. Child environments were stripped of application/provider/PG credentials.
Database work used new local-only credentials, synthetic rows and provider doubles.
Independent probe errors and reruns are retained; no existing tests were edited.
No pre-remediation source was substituted to manufacture an original defect.
Original triggers were exercised through current positive/negative regressions.
Unreproducible external conditions remain NOT VERIFIED.

3. EXACT AUDITED SOURCE SNAPSHOT AND PRESERVATION

HEAD: dbae295073f6e62a8e4fc3d50e3e8983d34a4bc6
This HEAD alone does NOT identify the candidate: the worktree already contained
substantial tracked edits and untracked remediation source/migrations/tests.
Snapshot: post-remediation-evidence/baseline-manifest.json
Snapshot SHA-256: 456281ac5ec18efd130ddd172b91af419834ef1a92b671eedf2ec13015e1401d
Files: {len(B):,}; SHA-256 and byte size per tracked/nonignored untracked file.
Separate ignored AAB checksum/provenance is recorded in section 15.

Tracked inventory: 1,459 paths. Baseline nonignored untracked project files: 349.
The stored untracked listing has 353 entries because four audit metadata files
had been written before that listing; those four are not baseline project files.
Baseline status captures the dirty tree; use baseline hashes, not git diff against
HEAD, to determine preservation. All original report/test/source/config/migration
bytes were preserved. Generated dependency/build caches are not release-source
provenance. Historical copies beneath build/ are reference artifacts, not additional
current application roots. Audit output is excluded from baseline comparison.

Evidence: git-head.txt, git-status-before.txt, tracked-files.txt,
untracked-files-before.txt, baseline-manifest.json, preservation-final.json and
final evidence manifest. Only this report and post-remediation-evidence/ are
intended new repository additions. No reset, clean, checkout, commit or push ran.

4. CURRENT INVENTORY — CALCULATED FROM THIS TREE

47 screen implementation files including platform variants and two root gates;
42 registered stack route names; 44 top-level shared component files; 19 top-level
shared hook files; 26 Edge index.ts entrypoints; one standalone PDF validator;
103 timestamped SQL migrations; 55 registered principal SQL suites; one CI workflow;
10 EAS build profiles. Local replay catalog: 177 public functions (159 SECURITY
DEFINER), 65 base tables with RLS enabled on every one, five views, 54 public and
13 storage policies (67 total), 201 public indexes, five storage buckets.
Counts exclude extension-schema functions and historical/retired SQL suites.

inventory.json contains every counted screen/route/component/hook/Edge/migration/
workflow/profile and 65 line-local literal mobile/Edge/worker RPC call occurrences.
That lexical RPC count is not a claim to count multiline or dynamically dispatched
calls. database-catalog.json contains actual installed signatures, owners, ACLs,
search paths and complete definitions, policies/indexes/buckets. Source-reference
index: screen-edge-source-index.txt. The guarded release manifest separately
checks eight transitive bundles, 32 backend and three client named RPC call sites.
Deployment manifest status remains LOCAL_REVIEW_ONLY, not a deployment receipt.

Registered routes (current, including conditional implementations):
{', '.join(I['routes'])}

Payment roots: config/paymentProvider.ts, services/paymentService.ts,
services/playBillingCore.ts and playBillingService.ts, services/ports.ts,
services/purchasesService.ts, paymentRequest/recovery helpers, screens/payment/,
repositories/ordersRepository.ts and purchasesRepository.ts; authoritative Edge
handlers, _shared/settle.ts, Google/Razorpay helpers and settlement SQL. Wallet,
referral, refund, void and first-purchase locks live in the migration chain.
Environment boundaries: app.config.js/eas.json and mobile config modules; public
client publishable keys are configuration, service/provider keys stay server-side.
No actual .env/credential file contents were copied to this report.

Schedulers: setup-play-cron.sql, setup-play-catalog-cron.sql, UCB/payment and
compensation setup/worker sources and the PDF validator operational procedure.
Their presence is not activation evidence. No cron setup SQL was executed.
CI: .github/workflows/ci.yml, local guard/manifest checks and private socket mount.
Current hosted deployment state is unknown. Dated deployment archives remain
historical. No old hosted ledger was promoted into today's pending-migration count.
''')
originals=[
('H01','SOURCE VERIFIED — HOSTED ACCEPTANCE PENDING',
'Schema/RPC/Edge bundles were mutually dependent and the earlier review manifest was stale.',
'Reviewed manifest hashes current transitive inputs and named overloads; replay installs lane wrappers, private history and destination APIs. Old creator/settler arities resolve but deny. Current projections avoid secret columns.',
[('scripts/check-play-release-contracts.cjs','function'),('supabase/migrations/20261127090000_play_order_lane_isolation.sql','create function public.create_play_order'),('mobile-app/src/repositories/purchasesRepository.ts','get_my_purchase_history')],
'Manifest and 23 mutations, pristine DB preflight/body/ACL/argument checks and all migration/SQL execution pass. Missing/wrong signatures, dependency/JWT/hold drift and old arities are negative cases.',
'Hosted ledger, grants/bundles/gateway, supported older clients and coordinated maintenance rollout are NOT VERIFIED. Database behavior independently verified locally; no deployment compatibility with every installed binary is claimed.'),
('H02','INDEPENDENTLY DATABASE VERIFIED',
'The standalone lane previously delegated to shared accounting, affecting first purchase, referral/wallet and normal ownership.',
'Literal source holds and SQL lane guards deny standalone creation before mutation and settlement before internal delegation, including paid replays. Immutable provenance remains explicit; NULL is unknown. Internal financial function is revoked from application roles.',
[('supabase/functions/create-standalone-play-order/index.ts','STANDALONE_ISOLATION_HOLD'),('supabase/functions/verify-standalone-play-purchase/index.ts','STANDALONE_ISOLATION_HOLD'),('supabase/migrations/20261127090000_play_order_lane_isolation.sql','standalone_test_isolation_hold')],
'Whole financial state comparisons for created/cancelled/paid tests, repeated/cross-lane/unknown-lane attacks, real parallel held callbacks and production positive control pass. 174 handler boundary cases and 57 held-verifier cases pass.',
'This verifies a BLOCKED test path, not a working isolated test-entitlement store. Hosted hold parity and historical contamination/eligibility adjudication remain pending. Do not relabel NULL lanes or remove the hold.'),
('H03','PARTIALLY FIXED',
'Native dispatch could resolve without callbacks, leave checkout busy, discard late receipts/cancellation bindings, and hide unresolved attempts.',
'Actual billing factory now processes returned/late receipts through common idempotent handling, coalesces pending-to-purchased transitions, defers cancellation until dispatch resolves, retains ambiguous owner hints and emits bounded pending/support outcomes.',
[('mobile-app/src/services/playBillingCore.ts','async function startPlayPurchase'),('mobile-app/src/services/playBillingCore.ts','async function restorePlayPurchases'),('mobile-app/src/screens/payment/PlayOrderSummaryScreen.tsx','Defensive fallback')],
'53 lifecycle cases, 81 final-launch assertions and nine restore-screen cases pass; lost callback, returned/late receipt, timeout, cancellation/purchase race, epoch switch, storage failure and original orphan-hint triggers exercise production factory code.',
'PA-01 leaves high-volume/row-capped recovery incomplete; existing fixtures return complete arrays. New AAB, physical bridge and licensed-provider acceptance remain pending. Original dispatch regressions were not reproduced in current local tests.'),
('H04','INDEPENDENTLY DATABASE VERIFIED',
'Lane SQL suites were unregistered, fixtures called denied overloads, and CI TCP transport conflicted with socket-only guards.',
'Current runner registers seven prepared and 48 direct suites, explicit production fixture lanes and intentional old-arity denial cases. Shell mutation guards run before psql; PG redirection variables are stripped. CI mounts the private Unix socket and installs mobile TypeScript for handler harnesses.',
[('supabase/tests/run-all.sh','source "$here/disposable-db-env.sh"'),('supabase/tests/run-play-lane-checks.py','SUITES ='),('.github/workflows/ci.yml','/tmp/medveda-ci-pg')],
'Fresh complete chain, all 55 suites, actual concurrency and 18 safety guards pass. Wrong/socket-symlink/URI/TCP/ordinary names, inherited hostaddr/service settings, stale manifest and failed SQL deny.',
'Real hosted parity and GitHub Actions execution are unverified. The local stub is not Supabase deployment. Older helper runners have weaker standalone target guards; they were used only under this identity-verified private parent.'),
('H05','PARTIALLY FIXED',
'Latest dated capture had inactive Play recovery jobs; later review also found malformed queue/cursor acknowledgments and crash retry/lease defects.',
'Workers validate queue/order/cursor/metrics shapes and reversal acknowledgments; SQL fences stale leases, parks exhausted work, retains durable refund dispatch and cursor/backoff state. Catalog retains SKU identity across interruption.',
[('supabase/functions/play-payment-worker/index.ts','Deno.serve'),('supabase/functions/sync-play-catalog/index.ts','Deno.serve'),('supabase/migrations/20261127120000_worker_crash_retry_fences.sql','create or replace function')],
'101 worker boundary cases, catalog suites, real 39 worker checks/five eight-session races and payment/provider doubles pass. No skipped cursor advancement on malformed pages; expired leases and crashes are tested.',
'Current schedule activation/secret agreement/delivery/provider permissions, backlog capacity and real recovery latency remain NOT VERIFIED. Source corrections do not close the original hosted operational finding.'),
('M01','INDEPENDENTLY DATABASE VERIFIED',
'Row ownership alone did not hide receipt columns, and raw token B-trees could overflow on long incompressible values.',
'Column-specific client projections/revocations, token-free owner history and digest uniqueness/index lookup are installed in the local candidate. Raw tokens remain private for reconciliation.',
[('supabase/migrations/20261126190100_private_payment_tokens.sql','revoke'),('supabase/migrations/20261126190200_play_token_digest_indexes.sql','create unique index'),('mobile-app/src/repositories/ordersRepository.ts','ORDER_FIELDS')],
'Real anon/owner/admin role attempts, SELECT(*)/raw column denial, current projections, 4096-character opaque Play/external receipts, replay/deduplication and concurrency pass.',
'Hosted indexes/grants, PostgREST API and historical installed-client select(*) compatibility remain pending. No restoration of token grants is recommended.'),
('M02','PARTIALLY FIXED',
'My Purchases ended at accounting history despite content-access promises; pending/failed restore outcomes were not visible.',
'Owner-bound destination RPC rechecks successful entitlement and paid order/catalog/course; Open actions validate returned routes, bundle choices reauthorize, history remains token-free, pull refresh and restore/support/status retry are visible.',
[('supabase/migrations/20261127130000_purchase_content_destinations.sql','function public.get_my_purchase_destinations'),('mobile-app/src/screens/purchases/MyPurchasesScreen.tsx','async function openContent'),('mobile-app/src/services/purchaseNavigation.ts','fetchPurchaseDestinations')],
'Eight screen and eight navigation scenarios, 25 history regressions, nine restore cases and destination SQL positive/foreign/revoked/deleted/course mismatch attacks pass. Destination never grants a PDF; signing reauthorizes.',
'PA-01 limits Play recovery despite accurate history/Open behavior. Hosted destination RPC/provider parity, new AAB and installed restoration journey remain pending.'),
('M03','SOURCE VERIFIED — AAB/DEVICE ACCEPTANCE PENDING',
'Home discarded individual resource errors and rendered failed loads as legitimate empties.',
'Independent section feedback/retries, retained background data and bounded resource deadlines are wired; account/course generations invalidate stale/A-B-A responses; notification/recent loaders propagate failures.',
[('mobile-app/src/hooks/useDashboardResource.ts','export default function'),('mobile-app/src/screens/home/HomeScreen.tsx','SectionFeedback'),('mobile-app/src/components/SectionFeedback.tsx','export default')],
'Actual Home/hook tests exercise loading, empty success, independent failures, stale response/account changes, retry and ownership-dependent suggestions. Existing six Medium Home scenarios and Low recommendation state cases pass.',
'Native layout, real offline/slow network and hosted data availability remain acceptance work. Timer/source checks do not establish mobile render timing.'),
('M04','SOURCE VERIFIED — AAB/DEVICE ACCEPTANCE PENDING',
'Profile read failures were silent; stats could look like zero, and separate Auth/profile writes could partially persist names.',
'Profile resource exposes retry/loading and blocks editing before authoritative load. profiles.name is the display authority; name saves are single-service, phone has explicit partial/uncertain outcomes and reload. Quiz stats expose errors instead of zero.',
[('mobile-app/src/hooks/useAccountProfile.ts','export default function'),('mobile-app/src/screens/profile/EditProfileScreen.tsx','async function save'),('mobile-app/src/repositories/usersRepository.ts','export async function setUserDoc'),('mobile-app/src/hooks/useQuizStats.ts','loadStats =')],
'Production hook/repository/form tests cover initial failure, retained refresh, stale account result, name/phone partial success, ambiguous save/reload and aggregate statistics failures; TypeScript/lint pass.',
'Auth metadata intentionally remains a signup snapshot. Actual device keyboard/font behavior and all downstream non-mobile display consumers are not certified. Hosted profile/MFA/Auth behavior is pending.'),
('M05','SOURCE VERIFIED — AAB/DEVICE ACCEPTANCE PENDING',
'Question Paper sign/read/render/export had unbounded stalls and no exposed download cancellation.',
'Network/resource/viewer/native export deadlines, generation/owner/course-bound cancellation, PDF validation, partial-file cleanup, retry controls and picker-specific export authority are present. Web preview fetches validated bytes and revokes blob URLs.',
[('mobile-app/src/features/question-papers/usePaperPdf.ts','export default function'),('mobile-app/src/features/question-papers/download.native.ts','export async function'),('mobile-app/src/features/question-papers/download.web.ts','export async function'),('mobile-app/src/features/question-papers/PaperReaderToolbar.tsx','Cancel')],
'Actual modules tested for hangs, timeout/cancel, late create/write cleanup, blur/unmount/account/course changes, invalid MIME/size/signature, permission handoff and toolbar states; paper session/visibility SQL also passes.',
'OS picker, disk-full/provider/file-system behavior, real PDFs/renderer, iOS export lifecycle, actual browser preview and physical layout remain pending. Exported FREE papers cannot be recalled; paid Notes stay separate and online-only.'),
('M06','INDEPENDENTLY DATABASE VERIFIED',
'Upload treated absent/malformed require_mfa policy as MFA disabled.',
'Upload rejects missing/nonboolean/error policy before body/Storage effects; AAL is decoded only after Auth verifies the token. Shared SQL admin policy now denies missing policy; no MFA switch was changed.',
[('supabase/functions/upload-note-pdf/index.ts','typeof settings.require_mfa'),('supabase/migrations/20261127132000_admin_policy_fail_closed.sql','create or replace function public.am_i_admin')],
'Admin/nonadmin, AAL1/AAL2, MFA on/off, missing/bad/error row matrices pass on actual handler ports and real SQL roles; denied requests produce no upload/quarantine side effect.',
'Hosted policy/enrollment/JWT/gateway/Storage checks remain pending. Local injected Auth is not a token-cryptography acceptance test.'),
('M07','SOURCE VERIFIED — AAB/DEVICE ACCEPTANCE PENDING',
'Fixed checkout/card/tab sizes and top padding posed small-screen/large-font risks; initial report did not visually reproduce clipping.',
'Checkout/history/profile scroll and safe insets, wrapping cards/tabs/statistics, bounded dialogs/toolbars, 48dp control minimums, labels/roles and contrast corrections are present in targeted shared components.',
[('mobile-app/src/screens/payment/PlayOrderSummaryScreen.tsx','return <ScrollView'),('mobile-app/src/components/ProductPosterCard.tsx','useWindowDimensions'),('mobile-app/src/components/BottomNav.tsx','useWindowDimensions')],
'Accessibility/layout/contrast/source and JSX regressions pass. No native Yoga measurements, TalkBack focus, screenshots or real keyboard/touch acceptance was performed.',
'Every screen still needs 320/360dp, landscape, cutouts/gesture navigation and 200% text acceptance. Static minHeight/flex assertions cannot close this device gate; no observed visual defect is invented.'),
('M08','BLOCKED — OWNER ACTION REQUIRED',
'Financial retention/disclosure had no demonstrated complete approved expiry operation, processor/backup lifecycle or legal-hold policy.',
'New service-only REVIEW_ONLY reporting, append-only hold/release events and review journal protect 20 table families. Policy is NOT_APPROVED and eligible_for_deletion is always zero. Release of a hold does not authorize expiry.',
[('supabase/migrations/20261127131000_financial_retention_review_only.sql','create function public.financial_retention_dry_run'),('supabase/functions/delete-account/index.ts','RETAINED_NOTE')],
'Real role/ACL/dry-run tests and 24 successful retention assertions pass; normal and hold/release paths are non-destructive. No financial records were expired/reclassified.',
'The original retention lifecycle is NOT closed. Owner/legal must reconcile disclosures, accounting requirements, disputes/eligibility dependencies, processors/backups and approved operational procedures. This report makes no legal finding about an eight-year period.'),
('L01','SOURCE VERIFIED — HOSTED ACCEPTANCE PENDING',
'Question Paper gateway JWT configuration was implicit, though handler authentication existed.',
'Explicit verify_jwt=true plus strict Bearer shape, authoritative nonanonymous getUser, user-RLS visibility and am_i_admin validation; public discovery remains metadata-only RPC.',
[('supabase/config.toml','[functions.question-paper-access]'),('supabase/functions/question-paper-access/handler.ts','Bearer')],
'15 actual-handler Deno tests and gateway/bundle mutations pass; malformed/expired/anonymous/foreign requests cannot sign or validate on injected ports. Public catalog/navigation tests and SQL policies pass.',
'Current signing-key/gateway compatibility, actual expiry and deployed bundles remain pending. No AAB solely for the config stanza; combined client fixes still need a new artifact.'),
('L02','INDEPENDENTLY LOCALLY VERIFIED',
'A standalone v1 legacy branch required a missing BUY option that an earlier guard already rejected.',
'Unreachable standalone fallback/import removed. Explicit production v1 receipt recovery and already-paid proof/worker recovery remain; unknown NULL provenance never acquires an inferred lane.',
[('supabase/functions/verify-standalone-play-purchase/index.ts','v1 recovery belongs'),('supabase/functions/verify-play-purchase/index.ts','Existing orders predate')],
'174 boundary cases include missing-option standalone denial and production v1 created/cancelled/paid controls. Held-verifier and worker/recovery suites pass without provider calls.',
'Deployed parity and all supported historical client/provider combinations remain pending; cleanup is not authorization to release standalone settlement.'),
('L03','SOURCE VERIFIED — AAB/DEVICE ACCEPTANCE PENDING',
'Failure copy said Play billing was retired and lost safe recovery context in certain routes.',
'Provider/state-aware pending/failed/cancelled/refund/uncertain copy retains internal order context; malformed state falls back conservatively and authRequired provides sign-in guidance without another charge.',
[('mobile-app/src/screens/payment/PaymentFailedScreen.tsx','export default function'),('mobile-app/src/screens/payment/PaymentCheckoutScreen.tsx','internalOrderId')],
'36 actual screen cases across nine states/two providers/authRequired, checkout/poll/verdict and malformed-state cases pass. No route state is accepted as proof of payment.',
'Native layout, installed navigation and provider/recovery acceptance remain pending. Unknown outcomes still route to history/restore/support, not a new charge.'),
('L04','SOURCE VERIFIED — AAB/DEVICE ACCEPTANCE PENDING',
'Recommendations passed no ownership signals, omitted broad entitlement scopes/deduplication and used inaccurate/admin-facing empty copy.',
'Actual course candidates are unique/active/bounded, prefer the selected year and exclude successful chapter/subject/year/bundle ownership. Ownership load/error suppresses suggestions with independent retry; empty copy is student-facing.',
[('mobile-app/src/services/chaptersService.ts','export function select'),('mobile-app/src/screens/home/HomeScreen.tsx','Explore Your Course')],
'11 selector/query checks plus actual Home loading/error/refilter/retry/account-race scenarios pass. Foreign/refunded ownership does not suppress legitimate candidates; duplicate candidates are removed.',
'The 30-item sample can legitimately yield no suggestions despite other unowned catalog rows; copy allows browsing. No durable entitlement is derived from recommendation filtering. New AAB/device acceptance remains pending.')]
add('5. INDEPENDENT VERIFICATION OF ALL 17 ORIGINAL FINDINGS\n\nStatuses below describe the narrow evidence boundary; a local/database status\ndoes not imply hosted, provider, legal or device acceptance. Closure of a root\ntrigger is separated from additional residual defects and operational gates.')
for fid,status,root,impl,refs,tests,gaps in originals:
 add(f'{fid} — {status}\nOriginal root cause: {root}\nCurrent remediation/caller evidence: {impl}\nSource: '+ '; '.join(ref(p,n) for p,n in refs)+f'\nPositive/negative and original-trigger checks: {tests}\nMissing coverage / remaining boundary: {gaps}\n')
add('''6. COMPLETE SCREEN AND ROUTE AUDIT

Shared boundary: AppNavigator's owner-keyed protected group registers content,
profile and purchase routes only for a current user; auth/recovery routes remain
available. Owner changes replace the protected group. Splash resolves session and
course setup; useQuestionPaperRouting/useNotificationRouting hold links until
navigation/auth/course readiness. Root maintenance and force-update are separate
availability gates, not stack routes. No mobile administrator route is registered.
The external admin panel has its own Auth/MFA/SQL authorization.

Each entry below is current SOURCE review plus named local harness coverage, not
physical acceptance. R = reachable via registered navigation/root gate; A = auth
boundary; S = loading/empty/error/retry behavior; C = lifecycle/account/resource
review. A static information screen has no data-loading/empty/retry requirement.
Global device matrix remains NOT VERIFIED: offline/resume/slow responses, 320/360dp,
landscape, 200% text, cutouts, keyboard, TalkBack order/actions and touch bounds.
Source-inferred risks are labelled, never promoted to observed visual defects.
''')
S={
'SplashScreen.tsx':('R initial route. A persisted session + course/recovery decision.', 'S spinner and caught-error retry. C mounted guard; Promise.all includes Auth and native initial URL. Source-inferred residual: neither this native URL wait nor the combined startup task has an application-wide deadline; actual stall not observed.'),
'LoginScreen.tsx':('R auth route. A email/mobile password + authoritative session.', 'S form validation/busy lock, credential/network distinction and lockout. C submit/epoch/alive guards and listener/timer cleanup; login and auth-race harnesses pass. Real Auth rates/refresh/session-switch acceptance pending.'),
'RegisterScreen.tsx':('R Login/register route. A public signup; email confirmation before normal access.', 'S validation, submit single flight, confirmation and referral-save warning. C actual signup/profile/referral regression paths pass; native navigation-away/network/email delivery is not exercised.'),
'ForgotPasswordScreen.tsx':('R auth recovery route. A public account-neutral reset request.', 'S busy/validation and neutral completion; network failure does not disclose account existence. C recovery/link tests pass; actual delivery and redirects pending.'),
'ResetPasswordScreen.tsx':('R reset-password deep link/auth route. A verified recovery controller and enrolled MFA.', 'S invalid/expired/replay, password-policy, save/error/cleanup retry states. C link revisions, async generation/unmount and secret-free routing reviewed; controller tests pass, browser/email/device handoff pending.'),
'SelectCourseYearScreen.tsx':('R post-login setup and Profile change route. A protected; server validates course/year.', 'S independent course/year load/empty/error/retry and save confirmation. C generation checks prevent stale year assignment; same-course/change-confirmation/race tests pass. Keyboard/back/device acceptance pending.'),
'HomeScreen.tsx':('R Home root/tab. A protected; course-scoped metadata and owner progress/purchases.', 'S independent load/error/retry/empty + retained background data, pull refresh. C account/course epochs and recommendation ownership paths tested; M03/L04 apply, no observed visual defect.'),
'YearsScreen.tsx':('R academic browse from Home/Store/content shortcuts. A protected; notes/video/quiz mode validated.', 'S list loading, saved copy/error/retry and genuine empty. C account/course scope and stale reads through resource hooks; source/local list-state tests pass.'),
'SubjectsScreen.tsx':('R year and purchased year/bundle destinations. A protected; selected course/year validated.', 'S load/error/retry/empty. C Notes leads to chapters; free video/quiz leads to subject list. Destination access is rechecked downstream; route/list tests pass.'),
'ChaptersScreen.tsx':('R subject/purchase navigation. A protected; server ownership remains authority.', 'S load/empty/error/retry plus ownership warning. C focus refresh and content mode guards; local content/ownership tests pass; revoked access rechecked on PDF signing.'),
'ChapterDetailsScreen.tsx':('R chapter/search/purchase destination. A protected; metadata and ownership.', 'S Notes/free video/quiz actions, ownership load/error and unlock feedback. C recent-activity and focus/account guards reviewed; all content opens converge on authoritative services.'),
'StoreScreen.tsx':('R Store tab/shortcuts. A protected; real new-order gates on server.', 'S product/catalog/ownership load/empty/error/retry/stale states and disabled purchase controls. C scope filtering/product-poster responsive tests pass; actual catalog price/availability pending.'),
'NotesScreen.tsx':('R chapter/search/shared note journey. A protected; signed URL service rechecks free/purchased entitlement.', 'S list/search/load/empty/error/retry, purchase warning and unlock states. C focus/owner guarded opens and free-preview download/remove; Notes tests pass. Paid Notes offline access is denied by current policy.'),
'PdfViewerScreen.native.tsx':('R Notes/free-preview Downloads. A protected; local files require admitted owner/free-preview licence; remote URLs are issued by protected signing.', 'S native render fallback, error/retry, remote fresh-link authorization on resume, page label. C foreground/auth generation masks late callbacks; no remote native cache/TLS bypass. Native PDF, disk stalls and offline local-file waiting require device acceptance.'),
'PdfViewerScreen.web.tsx':('R web Notes route. A protected; current signing service, account invalidation.', 'S manual fresh-link retry and iframe error UI. C subscription cleanup present; iframe cannot reliably report PDF HTTP/render failure. PA-02 reproduces stale document on route reuse; native viewer has a keyed document session.'),
'VideosScreen.tsx':('R subject/chapter/search. A protected; published FREE videos with server read boundary.', 'S load/search/empty/error/retry/pull refresh. C validated YouTube/external open and focus guards; no in-app paid-video entitlement is claimed. Real external player/network behavior pending.'),
'DownloadsScreen.tsx':('R Profile/shortcuts. A protected; owner-admitted local storage and preview licences.', 'S loading, totals/filter/empty, offline copy, pause/resume/retry/cancel/remove/clear confirmation. C owner purge, paid-note filtering and answer-stripped quiz storage tested. Question Paper exports are separate and absent from this list.'),
'TestListScreen.tsx':('R subject MCQ list. A protected; public answer-stripped quiz API.', 'S load/error/retry/empty, offline save/remove. C sharing/quiz opens and offline format tests pass; answer keys are not exported to normal clients.'),
'QuizInfoScreen.tsx':('R quiz App Link information destination. A protected/current course.', 'S load/error/retry and guarded start. C fresh public quiz lookup on focus, invalidated owner/link requests; no client metadata establishes verified credit.'),
'QuizScreen.tsx':('R test list/info/download. A protected; offline draft practice, server grades submitted selections.', 'S invalid/offline data guard, save/submit failure with retained answers and explicit retry; prior/next/time/result states. C persisted deadline, app-state draft save, before-remove guard and sync/idempotency tests pass; physical clock/background behavior pending.'),
'ProfileScreen.tsx':('R Profile tab. A protected; profile authority and owner quiz stats.', 'S loading/error/retry, no failed progress-as-zero; referral availability and logout confirmation. C focus profile resource and owner invalidation reviewed; M04/M07 apply.'),
'EditProfileScreen.tsx':('R loaded Profile edit action. A protected; profile UID + auth epoch pinned.', 'S blocked initial error, save validation, name/phone partial outcome and uncertain reload. C single-flight save, alive/owner guards and request timeouts; keyboard/navigation-away acceptance pending.'),
'ChangePasswordScreen.tsx':('R Profile menu. A protected; Auth password update, server policy remains required.', 'S password/confirmation validation, busy/error/success feedback. C current-session/account validation and recovery policy tests reviewed; real reauthentication/MFA/session behavior pending.'),
'ReferralScreen.tsx':('R referral-enabled menu/side drawer; protected route remains registered.', 'S settings/profile/wallet/history load/error/retry, disabled-program empty and existing balance visibility. C focus reload; source-inferred risk: overlapping same-account focus loads lack an explicit generation/abort guard. No monetary authority is inferred from display state.'),
'ReferralTermsScreen.tsx':('R Referral terms link. A protected stack route.', 'S policy/disclosure display and load/failure handling where settings are read. C no client credit/settlement authority; terms and actual policy/legal acceptance pending.'),
'OrderSummaryScreen.tsx':('R conditional non-Play OrderSummary implementation. A protected; server price/order reservation and distribution gates.', 'S quote/loading/ownership/error/retry and wallet/discount presentation. C server pricing authoritative, retired alternative-billing routes guarded; provider/installed acceptance pending.'),
'PlayOrderSummaryScreen.tsx':('R conditional Play OrderSummary implementation. A protected, standalone build capability and held server creator.', 'S bounded quote errors, pending/cancel/success messages, scroll/insets and My Purchases/Restore. C owner/epoch/focus + receipt/order-matched subscription and dispatch fallback; original H03 trigger now passes. Invalid internal route params and physical checkout need acceptance.'),
'PaymentCheckoutScreen.tsx':('R Razorpay checkout; Play distribution uses its dedicated summary. A protected plus server-created order.', 'S WebView load/recovery/failure/cancellation/pending states; safe ambiguous recovery. C navigation allowlist, checkout-message validation, focus/owner polling and process-loss cleanup tested. Actual UPI/browser/provider SDK handoff pending.'),
'PaymentSuccessScreen.tsx':('R verification result route. A protected; route success is revalidated using Auth/order/purchase/proof.', 'S confirmed versus pending/recovery presentation, safe Home/My Purchases reset. C owner/generation discards stale status; route amount alone never grants access. Actual provider response-loss/device acceptance pending.'),
'PaymentFailedScreen.tsx':('R checkout/error/history recovery route. A protected, provider/state hints only.', 'S nine state families, malformed fallback, auth guidance, order reference and safe restore/history/support. C focus/epoch-bound pending polling and no ambiguous-pay-again action; 36 state cases pass. PA-01 affects underlying Play recheck.'),
'MyPurchasesScreen.tsx':('R Home/Profile/payment recovery. A protected; owner-paginated token-free history + fresh destination RPC.', 'S load/empty/error/retry/pull refresh, every status, restore summary, bundle choices/support. C duplicate taps/blur/epoch/unmount guards and fresh entitlement navigation tested. PA-01 prevents complete large-account Play recovery; history pagination is separate and passes.'),
'SearchScreen.tsx':('R Home/search control. A protected; course/owner caches and downstream signing.', 'S debounce/results/filter/empty/error/retry/offline saved results and purchase-status warning. C scoped cache, stale-request guards, recent-search isolation and guarded destination open tested; scale/performance and screen-reader filters pending.'),
'NotificationsScreen.tsx':('R Home bell/notification routing. A protected; owner reads and broadcast visibility.', 'S load/empty/error/retry/pull refresh with preference filtering/read states. C owner/inflight/focus routing and late-response tests pass; real FCM/delivery/permission acceptance pending.'),
'NotificationPreferencesScreen.tsx':('R notification settings. A protected screen; preferences are intentionally device-local.', 'S defaults while reading, save errors and disabled busy switches. C serialized writes preserve preferences; wording distinguishes foreground/feed filtering from background delivery. Native switch focus/layout and persistence failures need device acceptance.'),
'SettingsScreen.tsx':('R settings/menu. A protected; logout and server account deletion.', 'S confirmations, delete busy/error, store/contact/share failure feedback. C deletion success requires explicit server status, logout cleans local owner storage. Hosted erasure/processor-retention proof is pending under M08.'),
'StudyReminderScreen.tsx':('R Settings study reminder. A protected; local scheduled notification, no server entitlement.', 'S current schedule/permission/toggle/time/error feedback. C notification channel/restore and rollback tests pass; Android permission/OS scheduling/background acceptance pending.'),
'AboutScreen.tsx':('R menu/settings. A protected static information route.', 'S informational content/external links; remote loading/empty states not applicable. C no privileged mutation; small-screen/text/link accessibility remains device work.'),
'ContactScreen.tsx':('R support/payment/menu. A protected support route.', 'S contact/link failure feedback and readable order-support guidance. C no entitlement/charge granted; installed mail/browser targets and accessibility pending.'),
'PrivacyScreen.tsx':('R Settings/legal. A protected static disclosure route.', 'S scrollable disclosure; no data-loader required. C privacyInventory and online-only/download/payment disclosures source reviewed. Actual processor/retention/Data safety/legal approval remains owner work.'),
'TermsScreen.tsx':('R Settings/legal. A protected static terms route.', 'S static scrollable content; no data-fetch retry requirement. C purchase/refund/retention terms require owner/legal approval; source text is not such approval.'),
'UpdateRequiredScreen.tsx':('R root force-update gate; not stack-registered. A may appear before sign-in.', 'S store-open failure feedback/retry. C root availability tests pass; actual hosted minimum-version policy/store target/installed upgrade pending.'),
'MaintenanceScreen.tsx':('R root maintenance gate; not stack-registered. A may appear before sign-in.', 'S notice/retry and availability error behavior. C root gate tests pass; live switch/refresh/operational policy pending.'),
'QuestionPaperYearsScreen.tsx':('R Quick Access/Question Paper route. A nonanonymous session + course.', 'S PaperLayout load/offline/empty/error/retry. C scoped resource and course/account invalidation; catalog SQL and route tests pass.'),
'QuestionPaperSubjectsScreen.tsx':('R Question Paper year. A protected/course/route match.', 'S subject load/empty/error/retry via shared layout. C route mismatch rejects stale course and resource generations mask late results; no PDF URL in public catalog.'),
'QuestionPaperSessionsScreen.tsx':('R paper subject. A protected/course visibility.', 'S paginated catalog grouped by exam year/session/month, load/empty/error/retry. C resource guards and session SQL tested; ScrollView/map rather than virtualization leaves real large-catalog performance unverified.'),
'QuestionPaperPdfScreen.native.tsx':('R session/shared paper link. A fresh signed URL through user-RLS Edge lookup.', 'S preview loading/error/deadline, page badge, export/retry/cancel/share toolbar. C owner/course/focus generations, TLS and no cache; M05 local tests pass. Native renderer/folder picker/disk/export need device acceptance.'),
'QuestionPaperPdfScreen.web.tsx':('R web paper route/shared link. A same sign/visibility boundary.', 'S validated byte fetch, preview fallback and export/retry/cancel. C abort/blob URL lifecycle and route/resource invalidation tested; actual PDF object rendering/browser download acceptance remains pending.')}
assert len(S)==47,(len(S),set(Path(p).name for p in I['screens'])-S.keys())
for p in I['screens']:
 desc,state=S[Path(p).name]
 lines=(R/p).read_text().splitlines();line=next((i for i,l in enumerate(lines,1) if 'export default' in l),1)
 add(f'{p}:{line}\n {desc}\n {state}')
add('''Administrative features: admin-panel/src contains the separate browser admin
Auth/MFA route boundary and course/year/subject/chapter/Notes/video/quiz/product,
Question Paper, order/purchase/review-flag, referral/wallet/settings/notification
operations. Local admin TypeScript and dialog/revision/pagination/authorization
regressions pass; SQL am_i_admin and upload gates independently deny unauthorised
roles. No mobile admin privilege is inferred from user metadata. Real enrolled
admin sign-in, browser PDF upload, MFA challenge/recovery and hosted Storage/RLS
acceptance remain NOT VERIFIED. Full admin browser visual QA was not performed.
''')
add('''7. BACKEND AND SECURITY AUDIT

Authoritative local catalog is database-catalog.json, not a regex count of old
CREATE statements. All 65 public base tables have RLS enabled. The five RLS-off
objects are VIEWS, not exposed unprotected base tables: admin_play_billing_status,
payment_queue_metrics, play_recovery_metrics, play_void_sweep_metrics and
wallet_credit_terms. ACLs/gates and financial/token tests were inspected; this
inventory alone is not proof that every view result is suitable for every caller.

All 159 SECURITY DEFINER functions have an explicit search_path setting. New
critical wrappers pin pg_catalog,public,pg_temp; older definitions often pin public
and qualify table names. No missing-search-path definer was found. Function-only
execution gates, service-only internal settlement, client RPC owner derivation,
admin MFA and row/column denial were exercised on real PostgreSQL roles. A fixed
public path is not automatically an exploit; schema-create grants/trusted role
assumptions and historical installed definitions still require hosted inspection.

Only five public-schema functions were executable by anon in the replay catalog:
am_i_admin(), get_maintenance_mode(), normalize_phone(text),
question_paper_public_catalog(), user_owns_chapter(text). Ownership/quiz/purchase
APIs derive auth.uid(); no body UID authorizes another account. Public Question
Paper catalog is metadata-only, without object paths/signed URLs. Service-role
clients bypass RLS, so each privileged handler was assessed for independent
identity/admin/secret/provider checks rather than relying on RLS implicitly.

Storage: thumbnails is public; notes, note-quarantine, nonplay-test-notes and
question-papers are private in the local replay. Paid Notes URLs require server
entitlement, published hierarchy and 120s signing; paper signing first reads the
visible row using the unchanged user client, then signs the server-selected path
for 120s. Admin upload validates MFA before body/storage work; bounded upload,
quarantine/hash/idempotency/validation tests pass. Browser/service Storage behavior
and real URL expiry were not exercised against Supabase.

Per-entrypoint source/caller review (index path and handler dependencies):
''')
F={
'attach-external-token':'Verified user, order/token choice binding, version/distribution and ownership gates; service RPC reserves atomically. Test token reuse, foreign order and legacy recovery separately from new sales.',
'create-order':'Thin wrapper over createOrderHandler: authenticated user, fail-closed new-sales setting, validated server-priced product, native/website distribution boundary, reservation/provider idempotency. Provider test/live mode guards are local-tested.',
'create-order-play-choice':'Authenticated Notes-only approved Play-choice boundary, minimum build and external-token reservation checks before shared pricing. Not a generic alternative-billing bypass; acceptance remains owner/provider gated.',
'create-order-nonplay-test':'Authenticated explicit test allowlist/environment and isolated pricing/order tables/credentials; does not import live pricing handler. Actual test-handler/PostgreSQL integration passes with provider doubles.',
'create-play-order':'Authenticated rate-limited owner creator; explicit production lane and server catalog/price/BUY snapshot. New-sales gate is separate from historical verification. Cannot create a standalone lane from body/headers.',
'create-standalone-play-order':'Authenticated server tester allowlist/feature/distribution checks plus literal financial hold before new order/native payment. SQL independently denies test-lane creation. Tests cannot authorize hold removal.',
'delete-account':'Verified current user only, IP/account limits, service-only erase then Auth admin delete; admin accounts refused, partial retry explicit. Current complete processor/financial retention acceptance remains M08; local stub does not simulate GoTrue deletion.',
'get-note-url':'Verified user and bounded identifier/rate limit, service entitlement-with-AAL RPC, server catalog path, private 120s signed URL. No route URL/access flag grants permission; local tests exercise real SQL service authorization with Auth/Storage doubles.',
'get-note-url-nonplay-test':'Authenticated isolated tester/order/note namespace, private test storage and test entitlement SQL; production content namespace remains inaccessible. Test entitlement integration passes.',
'get-video-url':'Verified user, bounded identifier/rate limit and service access-with-AAL RPC. Published free video access only; mobile currently reads published video URLs through its normal repository boundary.',
'login-with-mobile':'JWT-off public entry, method/body validation, hashed fail-closed IP/number limits, private phone-to-email lookup, authoritative Auth password check and decoy failure path. Generic credential failures; no raw password/phone logging.',
'nonplay-test-catalog':'Verified allowlisted tester + explicit isolated environment/config. Reads isolated catalog, not production purchases or finance. Host configuration and credentials remain unverified.',
'play-payment-worker':'JWT-off dedicated constant-time cron secret. Strict claims/order/metrics/cursor contracts, bounded wave/provider calls, proof before consume, durable void tokens, lease fencing and cursor retry. No new unpaid settlement; 39 SQL worker checks and boundary suites pass.',
'question-paper-access':'JWT-on handler, strict bearer shape + nonanonymous Auth, user-client RLS row read, server-selected 120s sign path. Validation requires am_i_admin and immutable object naming/PDF checks; one local in-flight validation gate is not a global distributed limiter.',
'razorpay-compensation-worker':'Dedicated secret/cutoff/config gate, strict claim identity and durable at-most-one refund dispatch fence; ambiguous refund responses reconcile by stable marker/readback. Local lease/concurrency/refund tests pass; real provider acceptance pending.',
'razorpay-webhook':'JWT-off raw-body HMAC, current/previous secret support, validated IDs/entities, durable inbox/capture, authoritative provider reread and common settlement/reversal. Invalid/modified signatures denied; replay and concurrent callbacks tested in synthetic SQL harness.',
'razorpay-webhook-nonplay-test':'Separate test webhook HMAC and test credentials/table lane; cannot accept live provider identity as isolated settlement. Local actual handler/PostgreSQL test integration passes.',
'report-external-transaction':'JWT-off dedicated UCB cron secret and leased queued reporting. Historical paid commitment/reversal handling retained; no caller-controlled new entitlement. Google/network outcomes remain mocked in local tests.',
'request-password-reset-by-mobile':'JWT-off public method/normalized input, per-IP/number limiter and neutral response; verified account email stays private; background reset send. Auth delivery/redirect and timing under real traffic unverified.',
'send-push-notification':'Gateway JWT-off for CORS; handler verifies Auth, admin membership, well-formed MFA policy and AAL. Audience/notification idempotency/persistence-before-send and partial ticket/dead-token cases pass; Expo acceptance is not device delivery.',
'sync-play-catalog':'Dedicated catalog cron secret, explicit provider-write policy, strict lease/candidate/price validation, bounded budget and readback before tier activation; retains candidate identity on retry. 189 catalog scenarios plus provider-status checks pass.',
'upload-note-pdf':'Handler Auth/admin/fail-closed MFA, bounded body/PDF/hash/request-id binding, quarantine workflow and retry-safe Storage verification. Auth policy failures precede parsing/privileged writes. Native/admin-browser/hosted validation acceptance pending.',
'verify-payment':'JWT-off signed callback HMAC or explicit verified-owner unsigned recovery, bounded UUID, owner filter/rate limits, provider captured/order/currency/amount reread, common settlement and independent commitment proof. Foreign/missing indistinguishable; no route success authority.',
'verify-payment-nonplay-test':'Verified isolated tester/order owner and dedicated test provider mode, common test-lane authoritative checks/settlement; cannot reach shared live accounting. Actual SQL test integration passes.',
'verify-play-purchase':'Verified owner, bounded token/id, fail-closed limiter, explicit production provenance and authoritative Google v2/v1 validation. Rejects test markers/cross-lane/NULL; exact committed identity/proof before consume; duplicate charge no second access/consume.',
'verify-standalone-play-purchase':'Verified allowlisted tester, explicit standalone provenance/BUY option, Google license marker/identity, then literal hold before settlement/consume. Missing-option v1 fallback removed; retained downstream held code remains unreachable under the hold.'}
assert len(F)==26
for p in I['edge_entrypoints']:
 name=Path(p).parent.name
 add(f'{ref(p,"Deno.serve")}\n {F[name]}')
add('''Shared security observations and limitations:
 - Auth helpers call Auth.getUser; AAL decoding is used only after that verification.
   Current hosted JWT/JWKS/gateway behavior is not inferred from injected sessions.
 - Payment IDs/token lengths and provider snapshots are validated before financial
   RPCs; rate-limit failure is fail-closed on critical payment/auth paths.
 - Uploads have explicit size bounds. Several JSON endpoints and webhook raw-body
   reads lack a per-handler streaming byte cap; gateway/global request limits and
   authentication/cost controls need operational review. No memory-exhaustion
   exploit was attempted or demonstrated, so no severity is invented for this risk.
 - Google/Razorpay helpers have bounded fetches, OAuth/provider error handling and
   sanitized diagnostic handling. Whole invocation latency/backlog capacity is not
   established by per-call timeouts or modeled load tests.
 - Replay/idempotency is enforced by financial constraints/locks and inbox/queue
   state, not by assuming callbacks arrive once. Dedicated worker headers are
   secrets, not browser authentication. No secret values were read out or rotated.
 - Fresh broad secret scanner reports zero candidates over Git-visible files and
   archived inputs. It is heuristic; no binary/processor/remote secret-free claim.

Dependency review: existing package/lockfiles, pinned expo-iap 3.4.4, Expo 57,
React Native 0.86.3, Edge npm Supabase 2.118.0, frozen Deno lock and native build
boundaries were inspected. Offline npm audit exited 0 for mobile-app/admin-panel/
tooling and returned empty advisory sets. Because advisory data was not refreshed,
this is NOT a current vulnerability clearance. No dependencies were installed or
updated; native/transitive advisory review against current authoritative feeds
remains pending. No identifiable dependency exploit was reproduced locally.
''')
add('''8. PAYMENT AND FINANCIAL INTEGRITY AUDIT

Google Play initiation: build capability -> owner session/epoch -> durable
unresolved-attempt gate -> held standalone creator, or production server creator
for the independently controlled production lane. SQL selects product/course/
publication/current INR tier/BUY snapshot; client price or distribution headers
never choose authoritative amount/provenance. There is no reviewed production
Play build lane in the current release configuration.

Receipt: native listener and request-return/late-return handling -> owner/order/
SKU hashes -> authoritative Google response -> lane-specific backend verification
-> locked SQL settlement -> exact payment/entitlement/identity proof -> consume.
Pending receipts grant nothing. Cancellation/timeout cannot prove no charge;
ambiguous hints survive. Duplicate callbacks coalesce, and SQL token uniqueness/
order locks prevent duplicate financial grant. A second payment for already-owned
content records duplicate disposition without granting or consuming another
entitlement. Paid status alone is insufficient. Server-only receipt tokens stay
out of history/navigation/analytics projections. PA-01 affects the client recovery
lookup before it reaches the otherwise sound authoritative proof.

Razorpay: authenticated server-priced order/reservation -> provider order claim
-> signed callback or verified-owner status recovery / raw-HMAC webhook ->
authoritative captured payment AND provider order amount/currency/identity ->
durable capture -> one shared SQL transaction for purchase/wallet/referral ->
independent exact commitment proof. Invalid/authorized-only/mismatched/refunded
payments cannot return entitlement success. Response loss and historical paid
orders use current commitments; a contradiction is held for manual review rather
than blindly compensated or regranted. Isolated non-Play test credentials/tables
have separate boundaries and actual handler/local SQL integration.

Financial SQL: wallet-party/buyer/order lock order, reservations, single-use
first-purchase identities, referral eligibility, exact amount snapshots and
purchase uniqueness were exercised. Test-lane creation/settlement is blocked both
in source and SQL; production positive controls still grant once. Unknown legacy
NULL provenance stays unknown, and old lane-less creators/settlers deny. Already-
recorded paid fulfillment/proofs and refund/reconcile paths are retained without
provenance relabeling. This is conservative recovery, not full historical review.

Refund/void/dispute: authenticated inbox and authoritative provider reread,
atomic revoke/reversal, durable void-token replay, recognized-result checks and
lease/cursor fencing preserve retries. Compensation claims have an enduring
single-dispatch fence and reconcile ambiguous provider responses before any new
POST. Synthetic interrupted persistence/replay/concurrent cases pass. A local
at-most-one dispatch design is not proof that a live refund completes on time.

Revenue: explicit standalone rows are excluded from the revised admin revenue
classification. Legacy NULL rows are not automatically called test or production.
Historical wallet credits/spend/identity contamination and reporting correctness
on existing hosted records remain unverified. No financial row was deleted or
reclassified. No production sales flag, standalone hold, provider or hosted
scheduler was changed or invoked.

Boundary test quality: actual Edge/factory modules and real SQL transactions are
used, with synthetic provider responses. No live provider acceptance, genuine
Play pending-to-purchased, refund timing, native Billing transport or merchant
permission has passed merely because these local cases passed.
''')
add(f'''9. DATABASE MIGRATION AND SQL VERIFICATION

Fresh PostgreSQL 17.12 cluster: /tmp/medveda-post-audit-8fuxx1k8
Data: /tmp/medveda-post-audit-8fuxx1k8/data
Socket: /tmp/medveda-post-audit-8fuxx1k8/socket; port 55447
listen_addresses='' throughout; directory/socket mode 0700; max_connections=60.
Cluster system identifier: 7712861430079303692.
Main audit database: ap_ci_post_audit. Integrated runner creates its own ap_ci_*
database/clones in THIS instance. New random local-only initdb password file was
0600, never printed or packaged. No app URL, PGSERVICE, inherited password,
hostaddr or application credential was used. Parent environment is allowlisted.
Local trust is confined by the private directory/socket; host auth is SCRAM and
TCP disabled. psql uses -X/-w, bounded connect/statement/lock settings.

Identity checks preceded migrations and each driver mode: exact data directory,
socket, port, user, disabled TCP, inet_server_addr() IS NULL, version and saved
system identifier. Fresh target database identity was checked before support stub.
Prepared preflight checks actual body hashes/named args/return type/owners/ACLs/
search paths/columns/trigger/constraint state; a filename was not accepted as proof.

First initdb succeeded, first socket start failed (exit 1, EPERM); first identity
connection failed (psql exit 2, driver exit 1). Reviewed local socket permission
then allowed the same newly created cluster. Both failures remain in evidence;
no hosted fallback occurred and no automatic approval review rejected an action.

Replay: support/supabase_stub.sql exit 0; all {len(I['migrations'])} migrations in lexical
applicable timestamp order exit 0; support/seed.sql exit 0. No failed migration
was skipped/repaired. replay-permitted/migrations.json records every source hash,
command/exit and raw per-migration log. The integrated runner independently
replays the full chain in its fresh synthetic database, exit 0/ALL SUITES PASSED.
Additional historical publication-migration repeatability/financial fingerprint
and service-only pricing/lane ACL replay also exits 0.

Registered SQL: seven prepared suites plus 48 direct suites = 55. Every current
registration ran. Original assertion/fixture files were not modified. Focused
counter copies in counted-inputs-final retain all original ASSERT statements and
increment a temporary counter only AFTER each successful ASSERT. check_asserts
is on. They execute independently and roll back; failure traps, Python checks,
older framework checks and looped ASSERT executions are not conflated.

Actual successful focused ASSERT executions:
''')
for name,count in sorted(D['assertions'].items()):add(f' {name}: {count}')
add(f''' TOTAL: {D['successful_assert_executions']:,} successful ASSERT executions.
Separate older framework suites: {D['older_framework_passes']} PASS / 0 FAIL.

All registered suite names/partitions are in database-summary.json; actual prepared
commands/exits are in integrated-initial/prepared-sql/results.json, direct suite
outcomes in integrated-initial/all-suites.log. Assertions alone are not a count
of independent vulnerability classes or provider scenarios.

Auth/storage schemas, roles, claims and pg_cron are local substitutes. PostgreSQL
RLS/ACLs/functions/indexes/transactions are real; real Auth/JWT/gateway/Storage,
pg_net/Vault/scheduler activation and provider behavior are not simulated as passed.
No scheduler setup SQL was run. Cleanup identity/inventory/stop exited 0. Only
this cluster's databases/data/password/socket/root were removed; see
cleanup-final/cleanup.json and environment-removed.json. No test DB or credential
created by this audit remains running or retained. Other local services untouched.
''')
add('''10. ACTUAL CONCURRENCY AND INTEGRATION RESULTS

Fresh integrated run, exit 0; all are independent PostgreSQL sessions unless
explicitly described as synthetic provider/handler ports:
 - Eight simultaneous Play settlements: one newly settled payment/entitlement,
   idempotent successful replays, cross-user token reuse denied. A separate charge
   for owned content records duplicate disposition and cannot prove entitlement.
 - 4096-character opaque receipt and durable void-token deduplication pass.
 - Injected entitlement INSERT failure rolls back payment/order; retry with the
   original token creates exactly one durable entitlement.
 - Eight mixed correct/forged-lane paid replays; eight held standalone callbacks:
   forged lane denied, no shared test payment/entitlement/wallet grant.
 - 39 worker checks, four scenario groups and FIVE eight-session races: payment
   claim, catalog claim, void-cursor claim, compensation claim and compensation
   prepare/dispatch. Old/expired leases cannot finish; crash attempt 12 parks/fails
   visibly; backoff is retained; failed page does not advance; replacing a lease
   never resets the durable refund dispatch fence.
 - Concurrent product inserts reserve one price job/SKU. Concurrent admin edits:
   one revision commits, one stale revision conflicts, price/scope preserved.
 - Wallet/discount races prevent underfunded grants; both create-first/settle-first
   retry races avoid deadlock and preserve single discount/right late-capture price.
 - Concurrent provider-order creation claims once; repeated Razorpay captures and
   parallel webhook/client settlement grant once. Play parallel token grant once.
 - Actual refund/reversal SQL rolls back injected failure, restores wallet once,
   cancels referral once and revokes legacy entitlement; lost-dispute semantics
   preserve the distinct wallet rule. Service-only ACLs enforced.
 - Webhook harness: 25 checks with actual handler/HMAC and local SQL, provider
   doubles. Content URL handlers: 45 service-authorization cases with real local
   SQL and mocked Auth/Storage. Isolated non-Play handler/SQL integration passes.

These results are retained in integrated-initial/all-suites.log. The modeled
1,500-job/41-minute load case is a synthetic timing model, not observed hosted
throughput. SQL lock races are actual; native/provider timing and scheduling are
not. No live provider, webhook URL or hosted worker endpoint was invoked.
''')
add('''11. TEST QUALITY, REGRESSIONS AND THE FOUR PREVIOUS FAILURES

Broad run: 241 commands, 227 Node entrypoint files. 239 exit 0 / two exit 1 in the
first run. The two failing commands are closed-testing-selftest.cjs and
play-billing-tests/build-inputs.cjs, both nested spawnSync Node EPERM. Restricted
reruns also failed; reviewed local process permission reruns pass without edits.
This is passing coverage ACROSS RUNS, not a clean 241/241 first execution.

Current Deno bundle has 77 passed/0 failed with cached/frozen dependencies; all
13 exact input files and commands are in broad-initial/results.json. Current
Question Paper actual-handler bundle passes 15 tests. Both admin tsconfig checks,
mobile tsc, lint and all 26 Edge entrypoints plus PDF validator cached checks pass.
Local payment-state 36, Play boundary 174, held standalone 57, lifecycle 53,
launch 81, worker boundary 101, catalog 189 and manifest 23 reported counts are
from their fresh logs, not totals summed across overlapping wrappers.

Runner guards: restricted first attempt has 18 setup/socket EPERM errors; permitted
18/18 pass with temporary sockets and MOCKED psql. These tests do not replay SQL.
The separate actual database replay/concurrency does, as reported above.

Independent investigation of previous Low phase's four failures:
 1. closed-testing aggregate: historical and current restricted logs both show
    spawnSync /usr/local/bin/node EPERM. Current permitted 30-suite wrapper passes.
 2. build-inputs: same nested-process EPERM, current permitted fixture test passes.
    It copies/modifies temporary fixtures only; no AAB/preinstall/build ran here.
 3. question-paper-access-selftest: historical TS2322 in new credential fixture,
    inferred {Authorization?: undefined} not assignable to HeadersInit.
 4. full Deno bundle: the SAME TS2322 in the same fixture, not a second defect.
    Current source explicitly types the header map; both checks now pass on the
    initial broad run. This audit made no correction.

Evidence supports two environment restrictions and one prior test-fixture typing
mistake manifested in two commands. No evidence of test-order dependency or an
application source regression explains those four failures. Historical failed
logs remain unchanged. One successful rerun is not a statistical flakiness study;
no claim that all tests are deterministic under every environment is made.

Test strengths: production billing factory and actual handlers/hooks/components
are transpiled/loaded, real HMAC/provider-validation helpers are exercised, and
SQL role/transaction/concurrency tests run against complete current migration
state. Mutation tests reject deployment/contract/hold drift. Recovery tests keep
uncertain charges and never infer payment from navigation copy.

Coverage limitations:
 - Many source-contract tests use regex/JSX/style assertions; these are not actual
   React Native rendering, Yoga, native lifecycle, PDF engine or accessibility QA.
 - Auth/Storage/provider ports are replaced, so real token cryptography/gateway,
   service request behavior and provider permissions are outside their evidence.
 - Existing billing fixtures return complete order arrays. They miss API row caps,
   which independent PA-01 demonstrates using the actual repository/factory.
 - Existing web PDF tests miss same-instance route-parameter replacement (PA-02).
 - No line/branch-coverage measurement, long-duration stress, real PostgREST row
   limits, large hosted histories or supported older binaries were exercised.
 - Hosted_quiz_controlled_test.ts, note_upload_staging_test.ts and live/provider
   smoke scripts are intentionally unexecuted. DB tests excluded by broad runner
   were covered where registered by the separate integrated DB run; exclusions
   are retained, not silently counted as broad passes.

Audit-owned probe failures: first independent-probes child exited 1 because the
VM fixture omitted the URL global; corrected audit-only fixture then passed both
reproductions/positive controls. Initial AAB decoder exited 1 due wrong protobuf
root field mapping; corrected evidence decoder then decoded actual bytes. A
read-only decoder diagnostic first exited 1 due missing __file__, then succeeded.
These were audit harness mistakes, not product failures. Original failed probe/
decoder logs and initial scripts are retained; no production test was changed.
''')
add('''12. COMMANDS, EXIT CODES AND EVIDENCE LEDGER

Evidence root: docs/audit/play-production-readiness-final/post-remediation-evidence/
commands.json indexes retained command/result ledgers. results.json files contain
exact argument arrays, exits and durations; raw per-command logs are adjacent.
verify-db.py, run-extra.py, independent-probes.cjs, decode-aab-manifest.py,
count-assertions.py and this report driver retain the audit-owned commands/code.
No application environment DB URL was loaded. Reproduction exit 0 means that the
DEFECT and its positive control were observed, not that product behavior is good.

Top-level executions (repository root; child exits are authoritative):
 python3 scripts/check-readiness-local.py --output docs/audit/play-production-readiness-final/post-remediation-evidence/broad-initial
   exit 1; 239/241 initial passes, two EPERM failures. No --full.
 python3 .../post-remediation-evidence/verify-db.py init init-initial
   exit 1; initdb child 0, start child 1 (private socket EPERM).
 private pg_ctl start using instance.json exact work path
   exit 0 on reviewed permitted execution; start-permitted.json retains args.
 python3 .../post-remediation-evidence/verify-db.py replay replay-initial
   exit 1; identity psql child 2 (socket EPERM), no migration reached.
 python3 .../post-remediation-evidence/verify-db.py replay replay-permitted
   exit 0; identity/create/stub/103 migrations/seed all 0.
 python3 .../post-remediation-evidence/verify-db.py full integrated-initial
   exit 0; identity 0, bash supabase/tests/run-all.sh 0, ALL SUITES PASSED.
 python3 .../post-remediation-evidence/count-assertions.py counted-inputs-final
   exit 0; creates evidence copies only.
 python3 .../post-remediation-evidence/verify-db.py counted-admin counted-initial
   exit 0; 11 instrumented suite children all 0; 1,022 ASSERT executions.
 python3 .../post-remediation-evidence/verify-db.py catalog catalog-initial
   exit 0; read-only local catalog capture, identity and SQL child 0.
 python3 .../post-remediation-evidence/verify-db.py remaining migration-repeatability
   exit 0; independent fresh historical replay/repeatability/ACL child 0.
 python3 .../post-remediation-evidence/run-extra.py reruns-initial
   wrapper exit 0; closed-testing/build-inputs/guards child exits 1; website 0/0.
   This evidence wrapper did not aggregate failed child exits; use results.json.
 python3 .../post-remediation-evidence/run-extra.py reruns-permitted
   wrapper exit 0; all five child commands 0; 30 wrapper suites/18 guards pass.
 python3 .../post-remediation-evidence/run-extra.py artifact-dependencies
   exit 0; all eight child commands 0 (AAB/ELF/signature/signer/3 offline audits/diff).
 python3 .../post-remediation-evidence/run-extra.py independent-probes
   wrapper exit 0; probe child 1 (audit VM URL omitted), retained.
 python3 .../post-remediation-evidence/run-extra.py independent-probes-final
   exit 0; probe child 0, PA-01 and PA-02 reproduced with positive controls.
 python3 .../post-remediation-evidence/run-extra.py decode-artifact
   wrapper exit 0; decoder child 1 (audit protobuf root-field assumption), retained.
 python3 .../post-remediation-evidence/run-extra.py decode-artifact-final
   exit 0; corrected decoder child 0; actual manifest bytes inspected.
 python3 .../post-remediation-evidence/verify-db.py cleanup cleanup-final
   exit 0; identity/database inventory/pg_ctl stop all 0; own data/password removed.
 own-cluster root removal after stopped/data/password/socket checks
   exit 0; cleanup-final/environment-removed.json records absence.
 git diff --check
   exit 0 (recorded in artifact-dependencies/results.json).

Other read-only discovery: pwd/rg initial failed 127 (rg absent); binary/path and
optional absent-file probes sometimes exit 1/2 without running tests. find/cat/
sed/Python source inspection and Git status/rev-parse/list/hash commands were
used. Their tool-session commands/exit codes are the exploratory record; not
every ad-hoc read-only shell pipeline has a separate on-disk raw log. This is a
command-retention limitation, not an unreported SQL/test execution. A report-draft
anchor lookup exited 1 twice on CREATE OR REPLACE spelling before being corrected;
no report/source bytes were modified by those failed generations. All substantive
verification, migration, assertion, guard, concurrency and artifact command outputs
are retained in the indexed machine-readable ledgers. No failure was discarded or
converted into a first-run pass; no skipped/hosted/device check is counted passed.
''')
add(f'''13. NEWLY DISCOVERED DEFECTS BY SEVERITY

Critical: 0 demonstrated. High: 0 demonstrated. Medium: 1. Low: 1.
No duplicate settlement, arbitrary entitlement, cross-account token exposure or
hold bypass was established. No absence-of-vulnerabilities certification implied.

PA-01 — MEDIUM — API ROW CAP CAN PREVENT PLAY ORDER RECOVERY
Status: PARTIALLY FIXED (existing H03/M02 recovery remains incomplete)
Verification class: reproduced with actual repository/factory + synthetic capped
transport; hosted row cap/population NOT VERIFIED. Confidence: HIGH for conditional
implementation defect, not a claim about today's number of affected users.

Affected module: Play restore/recheck/late receipt matching; My Purchases recovery.
Source:
 {ref('mobile-app/src/repositories/ordersRepository.ts','export async function getOrdersByUser')}
 {ref('mobile-app/src/services/playBillingCore.ts','async function lookupAttemptForPurchase')}
 {ref('mobile-app/src/services/playBillingCore.ts','async function restorePlayPurchases')}
 {ref('mobile-app/src/services/playBillingCore.ts','async function recheckPlayOrder')}
Root cause: getOrdersByUser performs a single unpaginated SELECT with no stable
ordering/range/count check. Recovery searches that returned array for an exact
known order BEFORE calling owner-scoped authoritative fulfillment. A successful
truncated API response is treated as the complete order set.
Preconditions: owner has more matching orders (including unpaid/cancelled attempts)
than the configured API row limit; the target is omitted. Native matching without
a durable local hint also relies on that same incomplete set. Actual hosted API
limit is not read; 1,000 is the synthetic probe cap, not asserted current config.

Safe reproduction (independent-probes.cjs, no network/provider):
 1. Feed the ACTUAL orders repository 1,001 synthetic owner rows through a query
    adapter returning at most 1,000, as a capped PostgREST response would.
 2. Inject that ACTUAL repository method into the ACTUAL billing factory.
 3. recheckPlayOrder('order-0') -> authoritative fulfillment RPC called -> success.
 4. recheckPlayOrder('order-1000') for an existing paid order -> success:false,
    pending:true; authoritative fulfillment RPC call count does not increase.
Final probe exit 0 confirms the discrepancy. No receipt/token/financial write was
needed. This is a production-code conditional reproduction, not an actual hosted
PostgREST run. Lack of ORDER BY makes the omitted subset unspecified in reality.

Expected: exact known owner order reaches bounded authoritative proof irrespective
of unrelated order count; receipt-to-order matching handles API pagination safely.
Actual: omitted existing order looks indefinitely unresolved; if the native token
is absent after consume, an owner-bound hint can remain blocked despite valid paid
fulfillment. Without a hint, a real receipt can fail server-order matching.
Impact: failed automatic restoration/status recovery, support burden and prolonged
checkout hold. No double charge, forged success or lost server entitlement shown.
Severity MEDIUM because access/recovery reliability fails under a bounded scale
condition; no demonstrated financial/security integrity loss warrants High.

Recommended remediation: use an exact owner-bound lookup for known order IDs;
use complete stable bounded pagination or a purpose-built owner/hash recovery API
when locating a native receipt. Do not remove row limits, trust client paid flags,
clear ambiguous attempts on absence, expose tokens or weaken the financial hold.
Required regression tests: capped first page omitting target, >1,000 mixed-status
orders, stable multi-page reads, missing/foreign targets, revoked/paid/consumed
recovery, absent hints after process death, account switch/page failure, retry
without new charge and bounded timeout. Add a local PostgREST integration when
available; current complete-array mocks did not cover this boundary.
New AAB: YES for Android billing/repository fix. Database migration/backend deploy:
not necessarily if exact existing authorized reads suffice; REQUIRED if a new
owner-scoped recovery RPC is chosen. Hosted/provider/device acceptance required.
No fix was made during this audit.

PA-02 — LOW — WEB NOTES VIEWER RETAINS PREVIOUS PDF ON ROUTE REUSE
Status: NOT FIXED
Verification class: actual component-state/JSX reproduction; browser rendering and
normal navigation reuse frequency NOT VERIFIED. Confidence: HIGH for component
state defect, MEDIUM for real supported-user reachability/frequency.
Affected screen: PdfViewerScreen.web.tsx (Notes, not Question Paper reader).
Source:
 {ref('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx','const [source, setSource]')}
 {ref('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx','ContentShareButton type')}
 {ref('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx','src: source')}
Compare keyed native document session:
 {ref('mobile-app/src/screens/pdf/PdfViewerScreen.native.tsx','PdfViewerSession key=')}

Root cause: local source state initializes from pdfUrl once, with no document-key
remount/effect resetting source/error/busy/generation when noteId/pdfUrl changes.
Precondition: same mounted web route receives another document's parameters.
This can occur under route reuse; a complete normal browser navigation journey
that triggers reuse was not exercised, so do not call this universally observed.

Safe reproduction (same final independent probe): render actual web component
with note-a/pdfUrl-a, replace route params with note-b/pdfUrl-b in the same hook
instance, rerender. The Share control uses note-b while iframe src remains URL-a.
A positive control invokes existing Reload; it reauthorizes note-b and corrects
iframe src. No actual signed URL or network/browser/native engine was used.
Expected: document/label/share/error and in-flight authorization all change
atomically with route identity. Actual: old document remains until manual reload;
a stale in-flight request may also outlive a changed document scope.
Impact: wrong study document under the new route/share identity; possible confusion
or incorrect sharing. No entitlement bypass/cross-account read demonstrated.
Severity LOW because conditional route reuse is required and explicit reload
recovers; web only, no native Android defect established.

Recommended remediation: key web document session by noteId/pdfUrl or reset all
state and invalidate pending requests on document identity change; retain owner
checks and authoritative signing. Required tests: same-instance A->B, change during
in-flight retry, late A response/error, invalid B URL, account switch, unmount and
manual reload positive control; actual browser navigation/renderer acceptance.
New AAB: NO for a web-only correction; web bundle release required. No database
migration/backend deployment required. Combined Android remediation still requires
a new AAB for other changes. No fix made during this audit.
''')
add('''14. REMAINING UNVERIFIED RISKS AND NEGATIVE EVIDENCE

No current hosted parity evidence exists in this audit. Do not infer today's
missing migration count, policy state, tester membership, merchant eligibility,
provider product status, worker activation or production balances from Nov24/26
captures. Local stubs cannot prove real JWT verification/MFA enforcement or signed
URL denial/expiry through deployed infrastructure.

Source-inferred UI/reliability risks (not reproduced device defects): remaining
native startup/file/permission waits outside bounded module paths; same-account
focus-load overlap in older referral UI; huge ScrollView-based paper lists; very
large text/keyboard/safe-area layouts; iframe/PDF engine success observability;
iOS exported temporary-file lifecycle; actual device clock/offline-store failures.
These require targeted acceptance, not speculative severity escalation.

JSON/raw webhook ingress size/global timeout/rate/cost limits and expected worker
backlog/park thresholds require hosted operational review. Advisory data was not
refreshed; offline empty npm findings are not current CVE clearance. Browser,
physical Android, real CI and supported-old-client compatibility were not run.
Historical financial records/referrals/first-purchase identities, processor/backup
retention and owner/legal policy are unverified; no cleanup is implied.

A successful local test on a hard-held standalone path does not establish a
functional isolated test entitlement. A future acceptance design must preserve
the hold or obtain separate approval/design for isolated accounting; do not force
a test purchase to settle in shared money/eligibility tables to claim a pass.
''')
add(f'''15. EXISTING AAB VERSUS CURRENT SOURCE AND BUILD CONFIGURATION

Artifact: build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab
Bytes: {A['aab_bytes']:,}
SHA-256: {A['aab_sha256']}
Fresh direct decoding of actual embedded Android manifest protobuf confirms:
 package in.medveda.app; versionName 1.2.3; versionCode 17;
 compile/target SDK 36; minimum SDK 24; Billing Library 8.3.0;
 updates.ENABLED=false; channel play-billing-testing; backup/cleartext false;
 debuggable not enabled. Thirty permissions include BILLING/notifications/network/
 screenshot detection/biometric/boot/FCM/install-referrer/vendor badges. Current
 validator allowlist accepts them for this testing profile; this is not a claim
 that every permission is necessary on every build or approved by Google.

Fresh inspect-android-bundle and ELF/config checks exit 0; 54 ELF64 libraries meet
local LOAD alignment checks. Embedded config selects Play/google-play-testing/
play-testing/profile, not production Razorpay or an approved production Play lane.
R8 mapping/optimization metadata inspected without rebuilding. APK packaging,
16KB-device runtime, installation and Console acceptance NOT VERIFIED.

jarsigner -verify exits 0 with 'jar verified', BUT warns of self-signed/untrusted
certificate chain, no timestamp, unprotected POSIX attributes and manifest/archive
ordering differences between JarFile and JarInputStream. Preserve these warnings;
exit 0 does not certify every verifier or Play acceptance. No duplicate-content
exploit/tampering was demonstrated. Bundletool validation was not freshly rerun
because its jar/tool is unavailable; historical bundletool success remains dated.
Public upload signer SHA-256 independently read by keytool:
 8C:95:98:E4:EA:07:22:BC:D6:F2:69:0B:10:60:B0:01:D9:FF:F6:19:F7:C1:8B:4B:3B:B5:B0:92:A4:CB:F3:00
Registered Console upload certificate, app-signing certificate and versionCode
availability are NOT VERIFIED. A self-signed upload certificate is not by itself
a demonstrated Play signing defect; owner must compare the registered fingerprint.

Provenance comparison uses the artifact-associated source manifest:
 docs/audit/billing-remediation-20261126/mobile-source-manifest.json
 Manifest SHA-256: {A['manifest_sha256']}
Captured 2026-11-26T18:53:02Z; associated EAS build completed Nov26 19:22:26Z.
{A['manifest_paths']} paths: {len(A['unchanged'])} unchanged, {len(A['changed'])} changed, {len(A['missing'])} missing.
{len(A['new_src_paths'])} current runtime source files have no entry in that old manifest.
This is a recorded-build-source comparison, not decompilation proving each branch
of bundled JavaScript; it identifies that the artifact cannot be the current
candidate. Exact before/current hashes are available from associated manifest
and current baseline. Complete changed/new path list follows.
''')
for p in A['changed']:add(' CHANGED since artifact source: '+p)
for p in A['new_src_paths']:add(' ABSENT from artifact source manifest: '+p)
add('''Fixes absent from the artifact source revision: H03 lifecycle/late-receipt/
cancellation/orphan recovery changes; M02 purchase destinations/navigation and
visible recovery; M03 Home section failures/retries; M04 authoritative profile/
partial-save/stat feedback; M05 Paper/PDF deadlines/cancel/export recovery;
M07 targeted accessibility/layout changes; L03 payment-state/recovery copy and
order context; L04 ownership/deduplication/recommendation states. Shared/auth/
notification/quiz/PDF follow-ups in the changed-path list are also newer.
H01/H02/H04/H05, M01/M06/M08 and L01/L02 contain backend/database/config changes:
an AAB never packages hosted SQL/Edge deployments. Those must be independently
installed/verified, not inferred from this artifact or a future build.

Current app.json/package version remains 1.2.3. EAS appVersionSource=remote;
play-billing-testing autoIncrement=false/remote credentials/store AAB, preview
environment, isolated runtime and OTA off. Production/internal-testing select
Razorpay; staging-validation disables payments; non-Play isolated/live-test profiles
are separate. Standard mobile dependency excludes IAP autolinking; the EAS-only
prepare hook adds it for the standalone testing builder. Hook was inspected and
fixture-tested, never run against the workspace. Screenshot profile is not an
approved sale/release profile. Public environment variables are bundled data;
service/provider secrets must never enter them. OTA runtime separation and optional
code-signing certificate logic exist; actual future configured signer is unknown.

Future independently authorized build requirements: first remediate/review PA-01
and supported-web PA-02, freeze a new source manifest, pass relevant local checks,
reconcile hosted/provider/owner policy, choose the intended distribution/payment
policy explicitly, verify remote versionCode and upload signer securely, then
build once under separately granted authorization. Capture effective config,
source/lock hashes, native manifest/permission/Billing version/R8/mapping/signature/
ELF/package checks, new checksum and device/provider acceptance. No new AAB/APK,
version increment, signing rotation or production-Play enablement occurred here.
''')
add('''16. REQUIRED REMEDIATION ACTIONS (NOT PERFORMED)

Engineering: fix PA-01 using exact owner reads/safe complete receipt lookup and add
row-cap regression coverage against actual modules. Fix PA-02 if web is supported,
with document-keyed state and late-request tests. Preserve H02 holds, NULL-lane
unknown treatment, token privacy, proof-before-consume, refund dispatch fences and
all existing positive/negative financial regressions. Do not alter tests merely
to accept truncated recovery or stale documents.

QA/release: exercise remaining device/browser/source-inferred risks and failure
journeys, supported old binaries, account switches and offline/timeouts. Retain
failures rather than substituting mock passes. A corrective mobile build is
required for PA-01 and the earlier client remediations, under separate authority.

Backend/operations: obtain separately authorized current hosted read-only parity
capture; assess exact missing ledger/definitions/bundles/config and coordinated
rollout plan, then verify deployment and scheduler/provider health separately.
Do not blindly replay a dated migration archive or activate jobs during an audit.

Owner/legal: decide complete retention policy/processors/backups and historical
financial adjudication; maintain the standalone hold and closed sales pending
explicit decisions. No isolated test-entitlement system is implemented here.
''')
add('''17. HOSTED VERIFICATION REQUIREMENTS

Current state remains NOT VERIFIED. The following is a future evidence procedure,
not execution authorization:
 - Verify intended project identity; capture timestamped migration ledger and
   installed function signatures/named arguments/returns/owners/ACLs/search paths,
   constraints/triggers/digest indexes/RLS and Storage policies. Compare exact
   local reviewed hashes; never print raw tokens, credential values or cron SQL
   that embeds secrets. Decide supported-old-client compatibility before rollout.
 - Compare all affected Edge transitive bundles and explicit verify_jwt policies,
   actual Auth key/gateway compatibility, admin policy/enrollment/AAL behavior and
   service role grants. Exercise valid/absent/malformed/expired/anonymous/foreign
   sessions; private direct Storage reads denied, correct signed links expire.
 - Review only intended play-catalog-sync/play-consume/play-reconcile/play-voids
   jobs and compensation/UCB dependencies; capture active/schedule/endpoint/phase/
   header/secret-match booleans and request IDs without secret material. Observe
   cron->pg_net->Edge outcomes, queues/backoff/park counts, lease expiry, cursor
   progress and latency over an owner-agreed period (prior plan suggests ten
   periods). HTTP 200 or a deployed source hash alone is insufficient.
 - Independently verify Google Publisher service-account scope/app permissions,
   actual product/BUY/IN/INR readiness and provider modes/webhook subscriptions;
   distinguish merchant/track/license-test/device account requirements. Do not
   use a live payment to compensate for a missing preflight or remove the hold.
 - Authorize controlled acceptance separately: order/create/receipt/late/pending/
   cancel/duplicate/response-loss/process-death/account/restore/refund/reconcile,
   authoritative accounting and entitlement proof, with redacted correlated device/
   provider/DB evidence. Historical NULL/contradictory records need individual
   adjudication, not a bulk inferred lane or destructive cleanup.
''')
add('''18. OWNER AND LEGAL DECISIONS

Accountable roles below are proposed responsibilities, not proof someone accepted
the task. Owner must name the actual individuals and retain sign-off evidence.

Product/financial owner: keep test financial hold; choose whether a separately
reviewed isolated entitlement system is required; approve any eventual sales and
provider acceptance scope. Historical shared test/referral/first-purchase impacts
need provider/order evidence and treatment of already-spent rewards, without
automatic deletion or guessed NULL provenance.

Legal/privacy/finance: reconcile current deletion/retention wording, applicable
record classes/durations and dependencies (refund/dispute/identity/wallet), legal
holds, processor/export/backup handling and support requests. REVIEW_ONLY is an
inventory, never expiry authorization. No duration/legal approval inferred here.

Release/operations owner: select supported versions/minimum-update policy, exact
rollout/migration sequence and rollback/support plan; decide intended Play versus
Razorpay distribution. Verify Console access, upload signer/version availability,
listing/app-access/Data safety/privacy/deletion disclosures and production release
approval. A valid local artifact is not approval to publish or transact.
''')
add('''19. COMPLETE RELEASE-GATE CHECKLIST

Gate | Required evidence | Responsible role | Dependencies | Current status
G01 Source freeze/remediation | PA-01 corrected+row-cap regression; supported-web PA-02 correction/decision; new signed source manifest | Engineering lead | This report | NOT FIXED (PA-01/PA-02); no source edits this audit
G02 Local SQL integrity | exact candidate 103-chain/55-suite/1,022 ASSERT results, role denials and races | Backend QA | Frozen source, private DB | INDEPENDENTLY DATABASE VERIFIED for audited tree; rerun affected checks after future source change
G03 Local mobile/backend tests | tsc/lint/Deno/lifecycle/state/worker/guard/mutation ledgers | Release QA | Frozen source | INDEPENDENTLY LOCALLY VERIFIED within stated mock boundaries; initial EPERM failures retained
G04 Hosted Supabase migration ledger | current identified project ledger, reviewed truly missing versions | Backend owner/DBA | Authorized read-only capture, G01 | NOT VERIFIED
G05 Hosted RPC signatures/grants | exact bodies/arguments/returns/owners/ACLs/search_path/constraints/indexes/RLS compared to manifest | DBA/security lead | G04, supported-version plan | NOT VERIFIED
G06 Hosted Edge parity | current deployed transitive hashes and revision/config for every affected function | Backend operations | G04/G05, coordinated rollout | NOT VERIFIED
G07 JWT/MFA/Auth/Storage | real gateway keys/session/expired/anonymous/admin AAL1/AAL2/missing-policy matrix, private reads and URL expiry | Security QA/backend owner | G05/G06, enrolled admins | NOT VERIFIED
G08 Scheduler activation/health | intended active jobs, secret-match booleans, pg_net/Edge delivery/cursor/queue/backlog/lease/park/latency observations | SRE/backend operations | G05-G07, provider permissions | PARTIALLY FIXED source; current hosted operational acceptance NOT VERIFIED
G09 Provider permissions/config | Google Publisher app scope and true product/option/IN/INR readiness; Razorpay live/test modes, webhook/secret/callback settings | Provider account owner | Identified accounts, authorized inspection | NOT VERIFIED
G10 Historical finance review | provider/order provenance, contradictions, refunds/first-purchase/referral/wallet/reporting decisions | Finance owner + DBA | Authorized redacted financial review | BLOCKED — OWNER ACTION REQUIRED; no historical rows inspected
G11 Retention policy/legal approval | approved class-specific lifecycle, legal holds/disclosures/processors/backups and tested implementation/operation | Legal/privacy + finance owner | Policy and dependency inventory | BLOCKED — OWNER ACTION REQUIRED; local review-only controls verified
G12 Supported older clients | actual binary/version list, explicit projection/privacy/lane/history/restore acceptance, upgrade/support policy | Product/release + backend QA | G04-G07 and owner decision | NOT VERIFIED
G13 Standalone financial hold | exact deployed literal/source and SQL holds; negative no-shared-effect checks; any future isolated design separately reviewed | Finance/security owner | G05/G06/G10 | INDEPENDENTLY DATABASE VERIFIED locally; SOURCE VERIFIED — HOSTED ACCEPTANCE PENDING; HOLD MUST REMAIN ON
G14 Production sales authorization | explicit signed owner authorization and verified server/build distribution/sales policy | Product/financial owner | All financial/security/provider gates | BLOCKED — OWNER ACTION REQUIRED; no sales enabled
G15 Intended build/distribution | approved Play versus Razorpay/native/OTA runtime policy and effective profile/config | Release owner | G01/G12/G13/G14 policy decision | NOT VERIFIED for future production artifact; retained AAB is testing only
G16 Final AAB generation | separately authorized new build from frozen manifest/locks, effective config and checksum | Android release engineer | G01/G03/G15 plus signing/version decision | NOT VERIFIED; no post-remediation AAB built
G17 Upload signing certificate | registered Console UPLOAD certificate matches final artifact; app-signing certificate separately documented; signature warnings disposition | Play Console owner | Secure Console read, G16 artifact | NOT VERIFIED; local old signer fingerprint verified only
G18 Google Play versionCode | actual Console code/track precedence and EAS remote state for chosen fresh code | Play Console/release owner | Account inspection, G15/G16 | NOT VERIFIED; old artifact is 17, no version increment
G19 Physical Android/device/accessibility | installed final checksum, target/min SDK/device matrix, 16KB/native PDF/Billing, offline/resume/account/200% text/TalkBack/back/keyboard acceptance | Mobile release QA | G16-G18 and hosted readiness | NOT VERIFIED
G20 Play licensed purchase acceptance | account/track/license instrument evidence and success/decline/slow pending/cancel/late receipt/process death/duplicate/consume/restore evidence under approved isolation | Billing QA + Google account owner | G07-G09/G13/G16-G19; hold-preserving approved test facility | NOT VERIFIED; cannot force standalone shared settlement through the hold
G21 Razorpay acceptance | approved distribution/mode/UPI/callback/webhook/response-loss/status/account/amount/entitlement journey | Payment QA + Razorpay owner | G07-G09/G14/G19, separately authorized tests | NOT VERIFIED; no live provider invoked
G22 Refund/void/recovery acceptance | authoritative refund/dispute/void replay, revocation/accounting once, scheduler recovery and measured latency | Payment QA/finance/SRE | G08/G20/G21, provider acceptance plan | NOT VERIFIED; local synthetic/SQL evidence only
G23 Store/privacy/operations readiness | listing/Data safety/privacy/account-deletion/app-access/app-link/delivery/monitoring/support/rollback evidence and applicable Console production access | Product/privacy/release owner | G10-G12/G17-G22 | NOT VERIFIED
G24 Final production release approval | explicit owner sign-off against complete evidence and exact artifact/deployment revision, no unresolved mandatory blocker | Authorized release owner | ALL mandatory gates above | BLOCKED — OWNER ACTION REQUIRED; NO-GO

No hosted/provider/Console/device gate is claimed passed. Local G02/G03 do not
substitute for them. If a future owner accepts a nonmandatory low-risk issue,
retain the explicit acceptance and supported-platform decision; no such acceptance
was inferred in this audit. A future build alone closes none of the hosted gates.
''')
add('''20. FINAL EVIDENCE-BASED VERDICT AND HANDOFF

PRODUCTION NO-GO.

Thirteen original findings have independent local/database/source evidence within
their stated acceptance boundaries. H03/M02 retain PA-01 recovery incompleteness;
H05's hosted operational issue remains open; M08's approved complete lifecycle is
blocked on owner/legal action. All 17 were reassessed; none is called fully
production-closed solely from prior remediation reports or local test passes.

New defects: one Medium (PA-01), one Low (PA-02), no demonstrated new Critical/High.
A scoped remediation phase is required. Do not fix by clearing uncertain purchase
hints, trusting route success, removing API caps globally, exposing tokens,
reclassifying NULL lanes or weakening the standalone hold.

The current source has materially stronger local evidence than the old AAB.
The retained artifact lacks the listed remediation source revisions and cannot
receive them by OTA. A separately authorized final artifact, hosted/provider/
physical acceptance and owner/legal/release evidence are still required.

Final preservation and cleanup evidence: preservation-final.json and
cleanup-final/environment-removed.json. Existing application source, migrations,
tests, CI/configuration, prior reports and dirty-tree changes were retained.
Only this new report, associated evidence and audit-owned disposable/temporary
artifacts were created. The audit's PostgreSQL environment and credentials were
removed. No deployment, live provider invocation, sale/job activation, AAB/APK
build, version/signing change, financial deletion/reclassification or Git commit/
push/reset/destructive clean was performed.
''')
assert not OUT.exists(),'Refuse to overwrite an existing report'
OUT.write_text('\n'.join(sections),encoding='utf-8')
print(OUT);print('lines',len(OUT.read_text().splitlines()),'bytes',OUT.stat().st_size)
