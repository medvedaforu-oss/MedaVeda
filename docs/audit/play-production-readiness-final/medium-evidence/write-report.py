import json,pathlib,hashlib,re,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[4]
E=pathlib.Path(__file__).resolve().parent
D=E.parent

def read_result(name):
 v=json.loads((E/name/'results.json').read_text());return v['results'] if isinstance(v,dict) else v

def ref(path,needle=None):
 lines=(ROOT/path).read_text().splitlines()
 n=next((i+1 for i,line in enumerate(lines) if needle and needle in line),1)
 return f'{path}:{n}'

def refs(pairs):return '\n'.join('  '+ref(*pair) for pair in pairs)
full=read_result('full-acceptance');assert len(full)==2 and all(x['exit']==0 for x in full)
broad=read_result('regression-final');assert len(broad)==239 and all(x['exit']==0 for x in broad)
focused=read_result('focused-acceptance');assert len(focused)==21 and all(x['exit']==0 for x in focused)
assert json.loads((E/'cleanup-final/cleanup.json').read_text())['stopped']
assert len(read_result('home-final'))==3 and all(x['exit']==0 for x in read_result('home-final'))
base=json.loads((E/'baseline.json').read_text());changed=[];same=[];missing=[]
for p,h in base.items():
 f=ROOT/p
 if not f.is_file():missing.append(p)
 elif hashlib.sha256(f.read_bytes()).hexdigest()==h:same.append(p)
 else:changed.append(p)
assert not missing
prior_migrations=[p for p in base if p.startswith('supabase/migrations/')]
assert all(p in same for p in prior_migrations)
protected=['mobile-app/src/services/playBillingCore.ts','supabase/functions/create-standalone-play-order/index.ts','supabase/functions/verify-standalone-play-purchase/index.ts','mobile-app/package.json','mobile-app/package-lock.json','.github/workflows/ci.yml','mobile-app/src/constants/privacyInventory.ts','mobile-app/src/services/secureNotesService.ts']
assert all(p in same for p in protected)
counts=json.loads((E/'assertion-counts-final.json').read_text());assert counts['total']==1022
allpaths=subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=ROOT).decode().split('\0')
added=sorted(p for p in set(allpaths) if p and p not in base and '/medium-evidence/' not in p and pathlib.Path(ROOT/p).is_file())
preservation={'baseline_files':len(base),'unchanged':len(same),'modified':sorted(changed),'missing':missing,'protected_unchanged':protected,'all_prior_migrations_unchanged':len(prior_migrations),'added_non_evidence':added,'changed_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in changed}}
(E/'preservation.json').write_text(json.dumps(preservation,indent=2)+'\n')
manifest_hash=hashlib.sha256((D/'play-remediation-manifest.json').read_bytes()).hexdigest()
report=f'''MEDVEDA — PHASE 3 MEDIUM-SEVERITY BUG REMEDIATION
2026-11-27 UTC | Repository: /home/ganeshp8545/AyurPulse
FINAL PRODUCTION VERDICT: NO-GO

1. OUTCOME AND VERIFICATION BOUNDARY

Completed safely actionable source fixes for M02–M07, verified the pre-existing
M01 privacy/index implementation, and implemented non-destructive M08 review and
hold controls. No approved financial expiry policy was invented or activated.

Per-finding classification (local candidate, never a hosted release receipt):
 M01 ALREADY FIXED — VERIFIED. Real local roles/indexes/current projections pass;
     current hosted parity and supported installed-version acceptance pending.
 M02 SOURCE FIXED — AAB/DEVICE VERIFICATION PENDING. Destination RPC DATABASE VERIFIED.
 M03 SOURCE FIXED — AAB/DEVICE VERIFICATION PENDING. Local state/race tests pass.
 M04 SOURCE FIXED — AAB/DEVICE VERIFICATION PENDING. Local consistency tests pass.
 M05 SOURCE FIXED — AAB/DEVICE VERIFICATION PENDING. Local recovery and SQL access pass.
 M06 FIXED AND DATABASE VERIFIED. SOURCE FIXED — HOSTED VERIFICATION PENDING also
     applies to the Edge handler, shared SQL gates, real Auth and Storage operation.
 M07 SOURCE FIXED — AAB/DEVICE VERIFICATION PENDING. Structural/contrast checks pass;
     native visual acceptance is explicitly unverified.
 M08 BLOCKED — OWNER OR POLICY DECISION REQUIRED for the retention lifecycle.
     Review-only infrastructure is FIXED AND DATABASE VERIFIED; expiry is not fixed.

Final evidence:
 - 103/103 applicable migrations replayed successfully from empty databases.
 - 55 registered principal SQL suites passed in the final integrated runner.
 - 1,022 actual successful PL/pgSQL ASSERT executions across 11 focused suites;
   964 existing assertions preserved, 58 Medium assertions added. Exception traps
   and older framework checks are separate, not inflated into that count.
 - Fourteen older framework suites: 571 PASS, zero FAIL in final acceptance.
 - 39 real worker race/crash-recovery checks; five eight-session worker races;
   existing settlement, wallet, discount, retry and financial-isolation races pass.
 - Broad offline run: 239/239 commands passed, including 225 Node files, mobile
   and admin TypeScript, lint, cached checks of 26 Edge entrypoints plus PDF worker,
   and 63/63 Deno unit tests. No --full build/export option was used.
 - The broad run preceded the final status-button/deadline follow-ups.
 - Final post-review batch: 21/21 commands passed after the final small Razorpay
   status-retry addition and final manifest/SQL additions, including TypeScript,
   lint, purchase/history/restore/Home checks, guards, lifecycle and launch tests.
 - Three final targeted Home/type/lint checks also pass after normalizing empty
   rejection reasons to a visible section failure.
 - Lifecycle 53/53; final launch 81/81; closed-testing wrapper 30/30;
   manifest mutation checks 20/20; runner guards 18/18. Zero skips in these results.

All earlier failures remain failures in their own directories. See section 11.
Source changes do not establish gateway, hosted database, provider, Play Console,
new signed AAB, physical-device, scheduler-delivery or real CI acceptance.

2. INPUTS, SCOPE AND PRESERVATION

Read the consolidated COMPLETE-READ-ONLY-AUDIT-20261127.txt and all three requested
High reports. Inspected current source before editing, including existing private
history/token/digest migrations, providers, entitlement proof and lane hold.
Followed mobile-app/AGENTS.md: read Expo SDK 57 and the versioned legacy filesystem
documentation before coding:
 https://docs.expo.dev/versions/v57.0.0/
 https://docs.expo.dev/versions/v57.0.0/sdk/filesystem-legacy.md
rg was unavailable; used find/grep. No subagents or external messages were used.

Baseline: {len(base)} files hashed; {len(same)} unchanged; {len(changed)} intentionally
modified; zero missing. preservation.json lists exact task-relative changes and
hashes. Git diff against HEAD includes substantial prior work and is not this
phase's change inventory. Every one of the {len(prior_migrations)} prior migration files is
unchanged. H03 playBillingCore, both standalone handlers, prior worker sources,
financial hold/lane migration, native/package/version/CI files and earlier audit
reports remain unchanged. privacyInventory.ts and protected Notes signing remain
unchanged. Earlier changes inside edited UI/test files were retained and tested.

No production/staging access, hosted migration/deployment, live transaction,
scheduler activation, sales enablement, financial record cleanup, secret exposure
or rotation, AAB/APK build, version increment, dependency upgrade, Git commit,
push/reset or destructive repository cleanup occurred.

3. M01 — PAYMENT TOKEN PRIVACY AND INDEX SAFETY

1 Original: owner/admin table SELECT exposed token columns before pending privacy
  DDL; raw B-tree token uniqueness could reject long opaque receipts.
2 Current root cause: original risk is already addressed by candidate column grants
  and digest indexes. Remaining uncertainty is deployment/installed-client parity.
3 Prior remediation: private get_my_purchase_history, explicit mobile/admin order
  projections, token column revocations, digest uniqueness and private void-token
  storage were already present and database-verified. No duplicate migration or
  token relocation was introduced.
4 Fix/evidence: added real owner/anonymous/admin access attacks, private-table and
  raw-column denials, SELECT(*) denial, current projection checks, 4,096-character
  incompressible Play and external-token persistence, authoritative settlement,
  equality/digest lookup, same-order replay, duplicate order/payment/external token
  rejection and durable void-token replay tests. Provider reconciliation tokens
  remain intact and service-readable. No raw tokens were copied into history,
  navigation, reporting, analytics or new logs.
5 Files / references:
{refs([('supabase/tests/medium_security_privacy_checks.sql','begin;'),('supabase/tests/private_purchase_history_checks.sql','begin;'),('supabase/migrations/20261126190100_private_payment_tokens.sql','revoke select'),('supabase/migrations/20261126190200_play_token_digest_indexes.sql','create unique index'),('mobile-app/src/repositories/ordersRepository.ts','const ORDER_FIELDS'),('admin-panel/src/services/orderService.ts','.select(`id'),('docs/audit/play-production-readiness-final/medium-evidence/current-client-projections.sql','begin;')])}
  The three pre-existing implementation files above were inspected, not rewritten.
6 Before/after: candidate behavior already hides tokens and handles long receipts;
  this phase establishes additional executable authorization/compatibility evidence.
7 Tests: medium_security_privacy_checks; private_purchase_history_checks; current
  client projection SQL; existing verification, diagnostics, history and races.
8 Results: all pass in final run; 19 new successful ASSERT executions plus 790 in
  history and separate expected-error traps. Real role projections exit 0.
9 Blockers: no demonstrated remaining local token leak; hosted grants/indexes/RPCs
  and historical supported app binaries have not been inspected or certified.
10 Hosted: separately compare current ledger/ACLs/RLS/index definitions; coordinate
   privacy/history/digest prerequisites with callers. Do not restore token grants.
11 AAB/device: test legitimate purchase/restore/history for every supported binary.
   SELECT(*) on orders/payments intentionally fails closed: arbitrary older clients
   using it cannot be called compatible. Current repository projections pass real
   PostgreSQL permissions. No PostgREST server or installed binary was run here.
12 Owner: establish the supported-version inventory and coordinated update/parity
   release gate before applying privacy DDL; never solve compatibility by exposing
   tokens. Any minimum-supported-version decision is outside this phase.
13 Risks/rollback: digest uniqueness is fixed-size; a digest collision fails closed
   rather than bypassing replay protection. Keep raw reconciliation tokens private.
   Prefer a forward projection/RPC fix; do not restore raw B-tree indexes or grants.

4. M02 — MY PURCHASES AND PURCHASED CONTENT RECOVERY

1 Original: checkout/owned cards promised content access but history rows had no
  destination, refresh or complete pending/failed recovery journey.
2 Root cause: history rows describe accounting; no owner-bound entitlement-to-
  catalog navigation existed. Legacy restore errors/status checks were invisible.
3 Prior fixes retained: every-status private history, owner-pinned pagination,
  accurate badges, bounded owner/context reads and Play restore summaries/support.
4 Implemented: get_my_purchase_destinations derives auth.uid(), re-reads a success
  entitlement and matching paid order when present, validates active catalog
  hierarchy/course, and returns only navigation metadata. Legacy successful
  entitlements with no order remain supported. Chapter/subject/year and bundle
  destinations are supported; each bundle selection revalidates. Protected PDF
  signing remains independently authoritative. No URL/unlocked/access flag from
  history grants content. Missing/deleted/inactive/revoked/foreign content denies.
  Added Open controls, access errors, pull refresh, visible loading/empty/error/
  retry, support and always-available Play restore. Every Play restore refreshes
  pending/failed status too. Razorpay has a safe explicit recent-status retry;
  false/uncertain results do not claim access. The existing bounded, coalesced
  recovery service is reused; no new checkout, settlement implementation or charge.
  Header/actions scroll with history and long order/title text wraps.
5 Files / references:
{refs([('supabase/migrations/20261127130000_purchase_content_destinations.sql','create or replace function'),('mobile-app/src/services/purchaseNavigation.ts','export async function'),('mobile-app/src/screens/purchases/MyPurchasesScreen.tsx','async function openContent'),('supabase/tests/medium_purchase_destinations_checks.sql','begin;'),('mobile-app/scripts/medium-purchases-screen-selftest.cjs','function fixture'),('mobile-app/scripts/medium-purchase-navigation-selftest.cjs','const service='),('mobile-app/scripts/play-billing-tests/restore-summary.cjs','function setup')])}
6 Before/after: a paid receipt ended at history; Open now checks current server
  entitlement and navigates to valid content, or shows recovery/support guidance.
7 Tests: actual screen navigation, duplicate tap, denied access, bundle revalidation,
  account/epoch/blur/unmount, all unresolved/reversed badges, refresh, Razorpay retry;
  malformed/forged routes, SQL ownership/course/catalog checks and restore regression.
8 Results: 8 new screen cases; 8 destination cases; 9 Play restore cases; 25 history
  regressions; 8 counted SQL ASSERTs and expected authorization traps; all pass.
9 Blockers: real provider/installed-client recovery and hosted API parity pending.
10 Hosted: install reviewed destination RPC before this client; preserve privacy,
   entitlement snapshot, lane and H03 dependencies. No insecure fallback on RPC error.
11 AAB/device: confirm content opening, bundle choices, real account switching,
   late receipt/cancellation, pending/rejected payments and refresh on installed app.
12 Owner: supported-client rollout and unresolved/older transaction support process.
   Razorpay recovery retains its existing recent-window/batch limits; support is
   needed beyond them. The standalone hold remains mandatory.
13 Risks/rollback: navigation is not a durable access grant; Notes rechecks signing.
   A revoked entitlement can disappear between navigation and signing and must deny.
   Disable the new Open UI via a reviewed release if necessary; keep RPC ownership,
   private history, H03 recovery and financial safeguards intact.

5. M03 — HOME LOADING AND ERROR STATES

1 Original: years/products/latest/recommended/recent/notification failures could
  display empty or disappear, despite independent resource errors being available.
2 Root cause: ignored errors, soft-empty service defaults and repeated data reads;
  initial versus background loading was not distinguished in section presentation.
3 Prior fixes: account/course/auth-epoch generations and stale-result rejection
  already existed; purchase/progress errors already had some handling.
4 Implemented: compact section feedback and per-section retries, true empty versus
  failure, retained successful data during background refresh, 15s bounded section
  waits, cancellation of abandoned waits, and stale-cache marking. Home uses strict
  notification/recent reads so errors propagate; recent activity is read once and
  year products reuse loaded years. Dependent sections explain unavailable years
  instead of falsely showing no packages/recommendations. Study-profile failure
  has retry. Missing progress/purchase totals render unavailable rather than zero.
5 Files / references:
{refs([('mobile-app/src/hooks/useDashboardResource.ts','export default function'),('mobile-app/src/screens/home/HomeScreen.tsx','const yearsResource'),('mobile-app/src/components/SectionFeedback.tsx','export default function'),('mobile-app/src/services/notificationsService.ts','getUnreadNotificationCount'),('mobile-app/src/utils/recentActivity.ts','getRecentChapters'),('mobile-app/src/components/StudentProfileCard.tsx','progressPercentage: number'),('mobile-app/src/utils/deadline.ts','export function'),('mobile-app/scripts/medium-home-states-selftest.cjs','function fixture'),('mobile-app/scripts/home-context-selftest.cjs','const h = harness')])}
6 Before/after: an outage looked like no content; each affected section now explains
  refresh failure and can retry while successful sibling content remains visible.
7 Tests: complete/partial failure, dependent failure, independent retry, empty data,
  slow refresh, same-context failure retaining data, course/account A-B-A, logout,
  stale responses and unmount. Existing ownership and progress tests remain.
8 Results: five new Home scenario groups and existing actual Home context/race
  suite pass; TypeScript/lint and relevant regression checks pass.
9 Blockers: native layout and hosted/network acceptance pending.
10 Hosted: no new configuration or RPC for these section-state changes.
11 AAB/device: see DEVICE-ACCEPTANCE.txt for partial/stale/empty/large-font states.
12 Owner: no new product-policy decision required; release/device gates remain.
13 Risks/rollback: deadline abandons waits, not every underlying uncancellable port;
   generation guards prevent late UI writes. Offline catalog fallback is labelled
   stale. Reverting state presentation would reintroduce misleading empty results.

6. M04 — PROFILE DATA CONSISTENCY

1 Original: silent fetch failures, unavailable statistics shown as zero, partially
  initialized forms and separate Auth/profile name writes could disagree.
2 Root cause: no authoritative initial-load gate or account generation in editing;
  success feedback did not distinguish uncertain or partially persisted writes.
3 Prior fixes retained: owner checks, phone-only server RPC/rate limit, profile
  security triggers, bounded profile read and duplicate-save guard.
4 Implemented: account/auth-epoch/focus-safe profile resource, deadline/error/retry,
  stale-result masking, read-only loading/error editor and complete initialization.
  profiles.name is authoritative; Auth name metadata is a signup snapshot and is
  no longer independently rewritten during edits. A session-bound in-memory display
  name is populated only by profile fetch/confirmed profile write and clears on
  owner change. Auth remains authoritative for identity/email; profiles.phone is
  authoritative for contact phone, changed only by change_my_phone. Verification
  flags/course/year security mechanisms remain unchanged.
  Name updates require an actual returned profile ID, not silent zero-row success;
  writes/phone RPC have transport deadlines. Name and phone remain separate writes.
  Explicit phone refusal reports name saved/phone unchanged; unknown outcomes lock
  editing until saved details are reloaded. No cross-service atomicity is claimed.
  Existing phone removal is refused with support guidance, not silently ignored.
  Statistics loading/error states no longer show zero cards on failed reads; stats
  have a bounded read deadline and account/late-result protection.
5 Files / references:
{refs([('mobile-app/src/hooks/useAccountProfile.ts','export default function'),('mobile-app/src/screens/profile/ProfileScreen.tsx','const profileResource'),('mobile-app/src/screens/profile/EditProfileScreen.tsx','function ProfileForm'),('mobile-app/src/repositories/usersRepository.ts','export async function setUserDoc'),('mobile-app/src/services/usersService.ts','export async function fetchUserProfile'),('mobile-app/src/services/authState.ts','setCurrentProfileName'),('mobile-app/src/hooks/useQuizStats.ts','const timer = setTimeout'),('mobile-app/scripts/profile-save-selftest.cjs','function fixture'),('mobile-app/scripts/medium-profile-loading-selftest.cjs','const h=harness')])}
6 Before/after: a failed initial read could expose incomplete editable fields and
  a save could misreport consistency; editing now requires complete data and save
  feedback states which part committed or needs authoritative reload.
7 Tests: load failure/retry, retained refresh, account switch/late response/unmount;
  database name initialization, duplicate save, uncertain save/reload/retry,
  partial phone refusal and account change during save. Existing Auth/course/stats
  suites and profile RLS checks remain integrated.
8 Results: five profile-loading groups and six save scenario groups pass; course
  selection/confirmation regressions, TypeScript, lint and statistics tests pass.
9 Blockers: installed account-switch/save/device/network acceptance pending.
10 Hosted: no new profile schema/RPC; preserve existing phone/course/name RLS and
   triggers. Existing names are not backfilled or rewritten by this phase.
11 AAB/device: verify keyboard, loading/retry, name display after save, partial phone
   refusal, ambiguous network response and switching accounts mid-save.
12 Owner: document profiles.name authority for any external consumer still treating
   mutable Auth metadata as a live profile mirror. No metadata backfill authorized.
13 Risks/rollback: Auth metadata may contain an older signup name by design. Database
   profile name drives the edited app; other consumers need separate review. A
   cancelled/failed network write can have committed; reload/support is required,
   not automatic rollback or blind retry. No atomicity across the two writes exists.

7. M05 — QUESTION PAPER DOWNLOAD RELIABILITY

1 Original: signing/resource/download/render/export could stall without bounded
  recovery; cancel existed internally but was not exposed.
2 Root cause: unbounded network/native waits and incomplete cancellation/late-file
  cleanup; viewer focus is temporarily lost during Android's picker handoff.
3 Prior fixes retained: free published-only visibility, session/RLS signing, MIME/
  size/signature validation, destination cleanup and picker-independent export
  owner/course/auth-epoch authority. Paid Notes use a separate secured subsystem.
4 Implemented: 15s signing/catalog/lookup deadlines with transport AbortSignals;
  20s resource fallback; 45s native/web download including body waits; native
  cancellable download task; 30s preview fallback; bounded 15/30s file operations;
  explicit 120s picker fallback. Cancel is exposed, retries remain available after
  failure, duplicate exports are blocked and stale completions are rejected.
  Picker exclusivity persists until the actual OS picker settles, even after its
  waiting UI times out. Late-created/late-written destinations are cleaned up.
  Incomplete temporary files are removed on exit/cancellation and again when a
  late native download completes. Folder-picker backgrounding does not invalidate
  legitimate export authority; account/course/navigation/unmount/cancel does.
  Reader recovery toolbar scrolls and reserves room for the PDF.
5 Files / references:
{refs([('mobile-app/src/features/question-papers/service.ts','export async function getPaperUrl'),('mobile-app/src/features/question-papers/usePaperResource.ts','export default function'),('mobile-app/src/features/question-papers/usePaperPdf.ts','async function download'),('mobile-app/src/features/question-papers/download.native.ts','export async function'),('mobile-app/src/features/question-papers/download.web.ts','export async function'),('mobile-app/src/features/question-papers/usePaperWebPreview.ts','export default function'),('mobile-app/src/features/question-papers/PaperReaderToolbar.tsx','export default function'),('mobile-app/src/features/question-papers/screens/QuestionPaperPdfScreen.native.tsx','onLoadComplete'),('mobile-app/src/features/question-papers/screens/QuestionPaperPdfScreen.web.tsx','usePaperWebPreview(pdf.value'),('mobile-app/scripts/medium-paper-deadlines-selftest.cjs','function fixture'),('supabase/tests/medium_question_paper_sessions_checks.sql','begin;')])}
6 Before/after: stalled operations could leave a spinner/busy action indefinitely;
  bounded waits now produce cancellation/retry/support messages and late results
  cannot create an unauthorized export or replace a newer resource.
7 Tests: actual download/sign/picker/file-write deadlines, cancellation, late
  cleanup, duplicate picker protection, success/denial, preview timeout/retry/load;
  integrated picker background/resume/account/course/unmount/cancel/storage errors;
  existing web preview, routing, session and export authorization suites.
8 Results: 8 deadline/export cases plus 3 preview and 4 shared deadline edge cases; 9 integrated picker cases;
  existing native/web download/lifecycle/routing tests pass. Real full-schema
  question-paper access/session/subject-delete SQL suites pass in final integration.
9 Blockers: native cancellation, file-provider latency and viewer rendering on
  installed devices remain unverified. Timers require a running JavaScript thread.
10 Hosted: no access policy loosened; retain existing question-paper-access Auth/
   RLS and storage validation, with separately authorized hosted parity checks.
11 AAB/device: interrupted network, offline/expired link, picker cancel/timeout,
   account change while backgrounded, revoked directory permission, full disk,
   back/unmount and retry. Browser/iOS export also need platform acceptance.
12 Owner: no new paid access or payment decision; follow release/device gates.
13 Risks/rollback: native cancellation is best effort; uncancellable picker/file
   calls may settle later and are guarded/cleaned. iOS menu files retain the existing
   OS cache lifetime because the menu reads asynchronously. Reverting deadlines
   reopens hangs; never relax RLS or reuse a paid Notes URL for a paper export.

8. M06 — ADMIN PDF UPLOAD MFA

1 Original: upload treated null/malformed require_mfa policy as false, unlike the
  stricter protected push sender.
2 Root cause: optional/truthy policy checks in Edge and a missing-row-false shared
  SQL MFA helper; existing upload attachment paths rely on am_i_admin().
3 Prior controls retained: verified bearer, admin membership, AAL2 when configured,
  service-only Notes uploads, quarantine validator and restricted attachment RPC.
4 Implemented: Edge rejects missing/malformed/invalid policy and query failures
  before parsing/limiting/storage/quarantine effects, and rejects missing/unknown
  assurance. Explicit MFA-off AAL1 and MFA-on AAL2 remain supported. Generic errors
  disclose no policy values. Shared am_i_admin requires an established policy row;
  even AAL2 cannot substitute for missing policy. Service policy reader fails with
  a generic authorization error when absent. This protects note attachment and
  other existing administrative SQL paths without changing the actual MFA switch.
5 Files / references:
{refs([('supabase/functions/upload-note-pdf/index.ts','settingsError || !settings'),('supabase/migrations/20261127132000_admin_policy_fail_closed.sql','create or replace function'),('supabase/tests/medium-upload-auth-selftest.cjs','async function run'),('supabase/tests/medium_admin_policy_checks.sql','begin;')])}
6 Before/after: missing policy could implicitly disable MFA; now it denies both
  upload paths and related shared admin authorization, with explicit retry/error.
7 Tests: unauthenticated/non-admin/admin lookup error, policy lookup error, missing
  row/property, null/string/numeric/array/object values, absent/invalid/AAL1/AAL2,
  MFA on/off, both denied upload paths, authorized quarantine and multipart upload,
  plus real SQL positive/negative gates and missing-policy attachment denial.
8 Results: 39 actual-handler cases pass; 7 successful SQL ASSERTs plus expected
  service/attachment denial traps pass; all prior admin/authorization suites pass.
9 Blockers: current hosted policy, deployed handler/helper parity and real enrolled
  admin Auth/Storage acceptance remain pending.
10 Hosted: separately verify exactly one id=true policy row with a boolean value,
   existing enrolled factors and JWT assurance; deploy the reviewed source/DDL in
   a coordinated release. Repair missing policy only through the existing approved
   admin MFA runbook. Do not guess require_mfa=false or change the owner switch here.
11 AAB/device: admin browser/MFA session and actual PDF/quarantine acceptance;
   no mobile build is needed solely for this backend fix.
12 Owner: authorize hosted parity and enrolled-admin acceptance; enabling/disabling
   MFA is an independent security decision, not performed in this phase.
13 Risks/rollback: missing policy now causes a visible admin outage by design.
   Restore a reviewed policy/configuration, not fail-open code. Preserve existing
   ACLs, RLS, service-role boundaries and server validation in any forward correction.

9. M07 — RESPONSIVENESS AND ACCESSIBILITY

1 Original: non-scroll Play checkout, fixed posters and raised navigation could
  crowd small screens/large fonts; fixed top padding needed safe-area acceptance.
2 Root cause: fixed dimensions/insets, clipped dynamic text and low-contrast white
  text on orange action surfaces in several authentication/recovery/quiz controls.
3 Prior fixes retained: scrollable study lists, minimum-height controls, labels,
  wrapped quiz navigation, auth validation and dark MedVeda visual identity.
4 Implemented: scrollable safe-inset Play/payment recovery screens and purchase
  header; profile/edit insets; wrapping purchase identifiers and profile hero;
  unavailable totals; font-aware poster width and expandable cover/badge; ordinary
  Store tab at large fonts/short viewport; scrollable bounded confirmation dialog
  and PDF recovery toolbar; 48dp header/retry/paper controls; button roles/labels;
  dark action text on orange for reproducibly improved contrast. No full redesign.
5 Files / references:
{refs([('mobile-app/src/screens/payment/PlayOrderSummaryScreen.tsx','return <ScrollView'),('mobile-app/src/screens/payment/PaymentSuccessScreen.tsx','<ScrollView'),('mobile-app/src/screens/payment/PaymentFailedScreen.tsx','<ScrollView'),('mobile-app/src/components/ProductPosterCard.tsx','const cardWidth'),('mobile-app/src/components/BottomNav.tsx','fontScale < 1.5'),('mobile-app/src/components/ConfirmationDialog.tsx','<ScrollView'),('mobile-app/src/components/HomeHeader.tsx','menuButton:'),('mobile-app/src/components/StudentProfileCard.tsx','progressPercentage === null'),('mobile-app/src/components/LoadError.tsx','accessibilityLabel='),('mobile-app/src/components/ErrorBoundary.tsx','buttonText:'),('mobile-app/src/screens/auth/LoginScreen.tsx','buttonText:'),('mobile-app/src/screens/auth/ForgotPasswordScreen.tsx','buttonText:'),('mobile-app/src/screens/auth/ResetPasswordScreen.tsx','buttonText:'),('mobile-app/src/screens/quiz/QuizInfoScreen.tsx','startText:'),('mobile-app/src/screens/quiz/QuizScreen.tsx','buttonText:'),('mobile-app/src/features/question-papers/PaperLayout.tsx','button:'),('mobile-app/scripts/medium-layout-accessibility-selftest.cjs','const luminance')])}
  Profile, editing, Home, purchase and paper screen references also appear above.
6 Before/after: fixed recovery layouts could overflow and white/orange text failed
  the action-text contrast check; content now scrolls/wraps and the checked pairs
  meet at least 4.5:1. Existing branding/colors remain.
7 Tests: 320/360dp x 100/150/200% font source contracts, full titles, scrollable
  recovery screens, nine actual action-style contrast pairs, existing accessibility
  and content/navigation suites. These do not simulate Yoga/TalkBack/device pixels.
8 Results: 15 new contrast/layout contracts pass; existing accessibility suites,
  TypeScript and lint pass. No screenshot, emulator render or physical-device
  visual verification was performed or claimed.
9 Blockers: complete installed-device visual/keyboard/safe-area/screen-reader
  acceptance remains mandatory and cannot be replaced with these source tests.
10 Hosted: no new layout configuration; normal source/AAB rollout gates apply.
11 AAB/device: medium-evidence/DEVICE-ACCEPTANCE.txt lists screen-by-screen cases,
   landscape/cutout/gesture navigation, keyboard, font/display scaling and focus.
12 Owner: authorize the later signed AAB/device acceptance and resolve any measured
   residual issue before release. No AAB/APK was built during this work.
13 Risks/rollback: large-font posters consume more horizontal space; normal-font
   appearance is preserved. More vertical scrolling is intentional. Device tests
   must confirm focus/hit areas and loading/error readability; do not disable
   font scaling, remove recovery actions or revert contrast as a workaround.

10. M08 — FINANCIAL RETENTION

1 Original: an up-to-eight-years retention/anonymisation promise lacked a
  demonstrated complete financial expiry operation.
2 Root cause: no approved class-specific policy, dependency-aware expiry mechanism,
  complete processor/backup lifecycle or formal legal-hold decision evidence.
3 Prior work: account erasure retains/unlinks selected financial rows; analytics,
  identity retention and wallet expiry have separate mechanisms. Those are not
  proof of a complete financial retention policy and were not changed here.
4 Implemented: explicit-past-date REVIEW_ONLY reporting across 20 financial table
  families; aggregate age/unresolved/dependency counts, no IDs/tokens; global
  append-only hold/release events and function-only review journal; service-only
  ACLs/pinned paths; eligible_for_deletion is ALWAYS zero and policy NOT_APPROVED.
  Hold release never authorizes deletion. No cleanup function, policy duration or
  automatic job exists. Existing financial data and disclosures remain unchanged.
5 Files / references:
{refs([('supabase/migrations/20261127131000_financial_retention_review_only.sql','create table'),('supabase/tests/medium_financial_retention_checks.sql','begin;'),('docs/audit/play-production-readiness-final/FINANCIAL-RETENTION-PROPOSAL.txt','MEDVEDA')])}
6 Before/after: no review/audit tooling existed; operators now have aggregate
  review/hold evidence while all actual deletion eligibility remains blocked.
7 Tests: role/execute/journal permissions, missing/future date rejection, all 20
  inventories, no sensitive fields, hold/release history, unchanged order/payment/
  purchase fingerprints and zero eligibility even after release.
8 Results: 24 successful SQL ASSERTs plus expected-error traps pass. Existing
  financial, wallet, refund/reversal and lane-isolation regression suites pass.
9 Blockers: owner/legal-approved policy and actual processor/backups inventory.
   New advisory holds do not claim to intercept existing account-erasure or wallet/
   identity mechanisms. Any future destructive workflow needs atomic hold checks.
10 Hosted: source-only proposal and unapplied review infrastructure; separately
   authorize hosted inventory and approved migration. No deletion job to activate.
11 AAB/device: no build needed for this reporting feature; disclosures and account
   deletion claims need separate owner/legal review and acceptance.
12 Owner/legal decisions: proposal separates accountable owners, support/provider/
   replay needs, legal bases/clocks/periods/exceptions, hold intake/release approvals,
   historical records, disclosures, exports and backups. No legal period is asserted
   by this phase and no financial record removal is authorized.
13 Risks/rollback: reports are advisory, not legally approved candidates; database
   owners can alter journals, so this is application ACL auditability, not WORM.
   Future expiry needs a reviewed dependency graph and transactional hold/recheck.
   Preserve decision history; prefer revoking reporting access over dropping tables.

11. EXECUTION EVIDENCE, FAILURES AND EXACT COMMANDS

All commands ran from repository root. Each evidence results.json retains exact
child argument arrays, exits, duration and corresponding raw log; migrations also
retain source hashes. commands.json indexes these ledgers. Important top-level
commands (none use production/staging or inherited app credentials):
 python3 scripts/check-readiness-local.py --output docs/audit/play-production-readiness-final/medium-evidence/regression-final
   exit 0: 239 commands. Optional --full was NOT used.
 python3 docs/audit/play-production-readiness-final/medium-evidence/run-focused-acceptance.py
   exit 0: 21 commands after final screen/SQL review and shared deadline rejection hardening.
 python3 docs/audit/play-production-readiness-final/medium-evidence/verify-db.py replay replay-final ap_ci_medium_final
   exit 0: identity, database identity, stub, 103 migrations and seed.
 python3 docs/audit/play-production-readiness-final/medium-evidence/verify-db.py full full-acceptance
   exit 0: fresh chain, prepared preflight, 55 SQL suites, real races/integration.
 python3 docs/audit/play-production-readiness-final/medium-evidence/verify-db.py medium medium-final ap_ci_medium_final
   exit 0: original history plus four Medium SQL suites.
 python3 docs/audit/play-production-readiness-final/medium-evidence/verify-db.py counted-admin counted-acceptance ap_ci_medium_final
   exit 0: 11 instrumented copies, original ASSERTs retained; 1,022 actual successes.
 python3 docs/audit/play-production-readiness-final/medium-evidence/verify-db.py projections compatibility-final ap_ci_medium_final
   exit 0: real authenticated-role current mobile/admin projection permissions.
 python3 docs/audit/play-production-readiness-final/medium-evidence/verify-db.py remaining remaining-final
   exit 0: fresh replay, historical-boundary repeatability/fingerprints/service ACL.

Earlier actual failures, never converted into successes:
 - init-initial: initdb passed; start exited 1 due sandbox Unix-socket denial.
   replay-initial exited before SQL: psql identity exit 2/driver assertion exit 1.
   Exact private-socket start/connection later received automatic approval.
 - regression-initial: 233 commands, 209 passed / 24 failed. Included new import/
   fixture expectations, four lint errors, stale manifest and nested-process EPERM.
 - regression-second: 233 commands, 228 passed / 5 failed: unknown-to-ReactNode
   condition typing, obsolete all-busy toolbar expectation (Cancel is actionable),
   manifest drift and two nested-process sandbox failures.
 - regression-third: 239 commands, 236 passed / 3 failed: manifest test still
   expected two client RPCs; closed-testing/build-input fixture subprocess EPERM.
   Final count is three client RPCs with added signature/security mutation cases.
 - medium-initial/corrected/diagnostic: synthetic fixture UUID typo, invalid
   purchase-status fixture and missing admin email. Fixed fixtures; no permission,
   uniqueness or entitlement check was weakened to make them pass.
 - full-initial exit 1: f8 assumed direct service INSERT on every table, contrary
   to the new function-only retention journal; manifest test expected two RPCs.
   f8 now explicitly verifies journal INSERT denial plus allowed review function.
 - full-final exit 2: a runner registration edit made while its shell was still
   reading it invalidated that run (shell read/syntax error). This was an execution
   mistake, not passing evidence. The stable full-acceptance rerun is authoritative.
 - question-final: existing access suite passed; raw legacy sessions script failed
   due its specialized fixture being absent and left task-only storage setup;
   subsequent delete fixture hit those synthetic duplicate receipts. No production
   defect is claimed. Replayed a pristine task database and supplied the documented
   full-schema session fixture inside a rollback wrapper. All three then passed;
   final integrated runner registers all three and passes them on pristine seed.
 - One additional Question Paper execution was NOT EXECUTED when automatic approval
   review failed because workspace credits were unavailable. The failure explicitly
   was not a finding that the action was unsafe. Review later succeeded and the
   requested task-local checks and cleanup completed. No approval was bypassed.

No remaining failing/skipped check is concealed. Historical specialized minimal-
schema provisioning helpers, hosted smoke/preflight, live provider operations,
real CI, native build and installed-device acceptance were not claimed executed.
The appropriate full-schema question-paper suites ran here. JS/native transport
ports and Auth/Storage/provider APIs in unit/integration harnesses are synthetic;
PostgreSQL roles, grants, constraints, triggers, locks and races actually executed.

12. DATABASE IDENTITY, CLEANUP AND RELEASE CONTRACT

Only task-created private cluster /tmp/medveda-medium-u7c9taeh was used; PostgreSQL
17.12, private directory/socket mode 0700, port 55441, listen_addresses='' (no TCP),
system identifier 7712817186606428172. A new random local-only initdb password file
was mode 0600 and never printed or packaged. Inherited PG*/application credentials
were removed; -X/-w, bounded connect/statement/lock settings and exact identity
checks preceded migration or test execution. A filename was not treated as proof.

Databases ap_ci_medium, ap_ci_medium_acceptance, ap_ci_medium_final and only the
integrated helpers' clones existed inside this cluster. Support Supabase Auth/
Storage schemas and cron behavior are local stubs; no hosted scheduler ran.
Cleanup stopped this exact verified cluster and removed its data directory and
credential file. cleanup-final/cleanup.json records removal and unrelated-services
unchanged. No task database remains reachable. Sanitized evidence remains.

Final local review manifest SHA-256:
 {manifest_hash}
It hashes the candidate chain and seven Edge dependency graphs, 31 backend named
RPC calls and three client RPC calls, including purchased-content navigation.
LOCAL_REVIEW_ONLY/sql_execution_verified=false remains intentional: separate SQL
logs supply local execution evidence, never deployment attestation. Do not reapply
old function definitions over newer security/lane gates during a hosted rollout.

13. H01–H05 REGRESSION STATUS AND MANDATORY RELEASE GATES

 H01 FIXED AND DATABASE VERIFIED locally; HOSTED VERIFICATION PENDING.
     Full schema/RPC/client/privacy/index contract preserved; destination and shared
     admin policy additions tested. Supported binary/gateway parity still required.
 H02 FIXED AND DATABASE VERIFIED for the held current path; hosted and historical
     financial adjudication remain pending. No old unknown-lane data was inferred,
     corrected or certified. Standalone financial hold remains fully enabled.
 H03 SOURCE FIXED — AAB/DEVICE VERIFICATION PENDING. Core lifecycle bytes unchanged;
     53 lifecycle / 81 launch cases pass, including late return/cancellation races.
 H04 FIXED AND DATABASE VERIFIED locally: 103 migrations, 55 registered suites,
     assertions/races, guards and mutations pass. Real CI/hosted acceptance pending.
 H05 PARTIALLY FIXED overall. Previous worker fixes and 39 SQL race/crash checks
     preserved; hosted scheduler activity, secret agreement, provider latency,
     backlog and real delivery/recovery windows remain unverified.

NO-GO remains mandatory until independently satisfied:
 - Current hosted ledger, function bundles/JWT, ACL/RLS/index/admin policy and
   coordinated supported-client parity, followed by separately authorized rollout.
 - Worker/scheduler/provider acceptance and operational backlog/reconciliation gates.
 - Historical financial/test-lane adjudication and retention owner/legal decisions.
 - Independently authorized new signed AAB and installed-device/provider acceptance,
   including every case in DEVICE-ACCEPTANCE.txt and the original mandatory gates.
No source-only test, report or disposable database authorizes production sales.

14. EXACT TASK-RELATIVE FILE INVENTORY

Every entry below uses a real file/line; detailed before/after SHA-256 values are
in medium-evidence/preservation.json. Source references in each finding identify
its substantive implementation. Existing prior changes in these files were kept.
'''
report+='\nModified baseline files:\n'+'\n'.join('  '+ref(p) for p in sorted(changed))+'\n'
report+='\nAdded source/test/document files (evidence artifacts listed separately):\n'+'\n'.join('  '+ref(p) for p in added if p!=str((D/'MEDIUM-BUG-FIX-REPORT.txt').relative_to(ROOT)))+'\n'
report+='\nEvidence: docs/audit/play-production-readiness-final/medium-evidence/\n'
(D/'MEDIUM-BUG-FIX-REPORT.txt').write_text(report)
print('WROTE report:',len(report.splitlines()),'lines')
