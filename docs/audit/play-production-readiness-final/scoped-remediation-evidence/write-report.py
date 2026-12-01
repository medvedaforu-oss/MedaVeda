from pathlib import Path
import json,hashlib,re
E=Path(__file__).resolve().parent;R=E.parents[3];O=E.parent/'POST-AUDIT-SCOPED-REMEDIATION-REPORT.txt'
base=json.loads((E/'baseline.json').read_text());changes=json.loads((E/'changes.json').read_text());db=json.loads((E/'database-summary.json').read_text());aab=json.loads((E/'aab-comparison.json').read_text());identity=json.loads((E/'identity.json').read_text());broad=json.loads((E/'broad-final/results.json').read_text());initial=json.loads((E/'broad-initial/results.json').read_text())
assert all(r['exit']==0 for r in broad['results']) and db['integrated_exit']==0
parts=[]
def add(s):parts.append(s.strip()+'\n')
def ref(p,text):
 for n,l in enumerate((R/p).read_text().splitlines(),1):
  if text.lower() in l.lower():return p+':'+str(n)
 raise ValueError((p,text))
add(f'''MEDVEDA — PHASE 6: TARGETED POST-AUDIT REMEDIATION
2026-11-27 UTC | /home/ganeshp8545/AyurPulse
PRODUCTION VERDICT: NO-GO

1. EXECUTIVE SUMMARY

PA-01 LOCALLY VERIFIED — original capped-list failure is corrected using actual
owner-filtered exact order reads and bounded keyset receipt lookup. Known paid
orders reach authoritative fulfillment regardless of unrelated history size.
Unknown receipt matching no longer treats a capped short page as completion.

PA-02 LOCALLY VERIFIED — SOURCE FIXED — BROWSER ACCEPTANCE PENDING.
The web Notes viewer now keys document sessions by noteId/PDF URL, invalidates
retired sessions and rejects their late authorization/iframe callbacks. The
original A->B source/share mismatch is corrected in actual component-state tests.

H03 and M02's reported local recovery incompleteness is resolved within the tested
budgets. Their SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING status remains: local
synthetic transports/JSX cannot certify hosted/native/provider/browser acceptance.
No new RPC, migration, SQL fixture, backend function, grant or policy was needed.
No native viewer/Question Paper change, financial hold removal or release occurred.

Fresh results against current implementation:
 - {len(broad['results'])}/{len(broad['results'])} safe broad commands pass on final permitted run; {broad['nodeTestFiles']} Node files.
 - Initial broad run: {sum(r['exit']==0 for r in initial['results'])}/{len(initial['results'])}; two nested-process EPERM failures and
   one old root-component test-fixture assumption. All original logs retained.
 - 42 new actual repository/billing recovery tests; 15 new actual web component
   state tests pass. Existing lifecycle 53/53 and launch 81/81 pass.
 - Mobile/admin TypeScript, lint, 77 Deno unit tests, 36 payment-state scenarios,
   174 Play authorization boundaries, 101 worker boundaries and 29 manifest
   mutations pass. Runner guards: 18/18 on permitted run; restricted errors kept.
 - Fresh disposable PostgreSQL: {db['migrations']} migrations, {db['registered_suites']} registered SQL suites,
   {db['assertions_total']:,} successful focused ASSERT executions, {db['older_framework_passes']} older framework passes,
   39 worker checks/five eight-session worker races and settlement races pass.
 - {len(changes['modified'])} baseline files intentionally modified; two new regression files. All
   other baseline files and historical reports/evidence preserved. The current
   review manifest is the explicitly authorized exception among audit-directory
   files; no historical report or evidence payload was rewritten.

Production remains NO-GO pending independent hosted/provider/historical financial/
retention/supported-client/final artifact/physical-device and release-owner gates.
The standalone financial hold remains mandatory in source AND SQL.

2. INITIAL REPOSITORY SNAPSHOT AND INSTRUCTIONS

HEAD: dbae295073f6e62a8e4fc3d50e3e8983d34a4bc6 (unchanged).
The candidate includes extensive earlier tracked edits and untracked remediation;
HEAD alone does not identify it. Before editing, captured git-before.txt, head.txt
and SHA-256 for {len(base):,} Git-visible tracked/nonignored untracked files in
scoped-remediation-evidence/baseline.json. Also hashed 3,474 existing files beneath
the final audit directory (including ignored evidence logs) in prior-audit-hashes.

Read POST-REMEDIATION-FULL-PROJECT-AUDIT.txt, specifically original findings,
failures/test quality, PA-01/PA-02 evidence, source-inferred risks, artifact delta,
remediation and gates G01-G24. Copies of target sections are retained under the new
evidence directory. Inspected the independent probes, manifests and result logs,
actual repository/factory/adapter/ports, owner-bound hints, My Purchases/recovery
callers, signing service and native/web viewers. No subagents were used.

Read mobile-app/AGENTS.md and required exact Expo SDK 57 documentation BEFORE
mobile code edits: https://docs.expo.dev/versions/v57.0.0/ . Consulted primary
Supabase order/range documentation and React state/key documentation for the
implementation contracts; no dependency/API upgrade was made. rg remains absent;
used Python/find/grep. No credential/environment database URL was read or reused.

Source provenance: candidate-source-manifest.json contains {len(base)+2:,} current
baseline/new-test file hashes and HEAD, excluding this phase's evidence/report.
Its SHA-256 is {hashlib.sha256((E/'candidate-source-manifest.json').read_bytes()).hexdigest()}.
changes.json contains full before/after hashes; preservation-final.json checks
all other baseline and historical evidence bytes. No Git commit/push/reset/clean.

3. PA-01 ORIGINAL REPRODUCTION — BEFORE FIX

Exact command:
 python3 docs/audit/play-production-readiness-final/scoped-remediation-evidence/run.py original-reproductions node docs/audit/play-production-readiness-final/post-remediation-evidence/independent-probes.cjs
Exit 0 means both DEFECTS and their positive controls reproduced, not correctness.
Original evidence script was executed unchanged and its historical logs untouched.

Actual ordersRepository + billing factory, synthetic transport cap=1,000 and
1,001 owner rows:
 recheck order-0 -> success true, one authoritative fulfillment call.
 recheck existing paid order-1000 omitted by list -> success false/pending true;
 fulfillment call count remains one. Two unpaginated list queries; no provider,
network or financial write. Raw log: original-reproductions/output.log.

The corrected-trigger tests now assert success/proof for 1,001/2,301 histories
under caps 1,000/73/17/1, with EXACT lookup and no unrelated list/native scan.
They execute the current actual repository and factory together. Historical
probe assumptions were not edited to report a pass against the new port API.
''')
add(f'''4. PA-01 ROOT CAUSE, IMPLEMENTATION AND SAFETY

Original: all three recovery call sites searched one successful unpaginated
getOrdersByUser result as if it were complete. API caps silently hid target rows.

Current source anchors:
 {ref('mobile-app/src/repositories/ordersRepository.ts','export async function getPlayOrderById')}
 {ref('mobile-app/src/repositories/ordersRepository.ts','export async function findPlayOrderForReceipt')}
 {ref('mobile-app/src/services/playBillingCore.ts','async function recoveryLookup')}
 {ref('mobile-app/src/services/playBillingCore.ts','async function lookupAttemptForPurchase')}
 {ref('mobile-app/src/services/playBillingCore.ts','async function restorePlayPurchases')}
 {ref('mobile-app/src/services/playBillingCore.ts','async function recheckPlayOrder')}
 {ref('mobile-app/src/services/playBillingService.ts','getPlayOrderById')}
 {ref('mobile-app/src/services/ports.ts','getPlayOrderById')}

Known ID: getPlayOrderById queries id + user_id + provider='play' through existing
RLS and token-free explicit projection. maybeSingle/identity validation ensures
no unrelated history scan is involved. restore's persisted-hint check and recheck
both use this exact read. Paid orders still require get_my_play_fulfillment; paid
status is NEVER proof. Refunded outcome handling remains authoritative server
state; pending/cancelled/failed paths retain their safe recovery semantics.

Receipt with missing hint/order ID: filter owner + Play provider + receipt SKU,
freeze highest matching immutable unique text id, then ORDER BY id ascending with
id > cursor and id <= upper. Timestamp ties are irrelevant. PostgreSQL defines
the ordering/collation; the client does not sort legacy IDs using JS locale.
Validate owner/provider/SKU and each row identity; track seen IDs to reject duplicate
or repeated pages. Move cursor to the LAST ACTUAL returned ID, not a requested
offset/page size. A nonempty short page NEVER ends the scan; only an empty query
or an exact order-hash match ends a normally completed search.

Bounds: request limit 200; at most 2,048 seek pages and 20,000 scanned rows; total
repository search deadline 15 seconds. Core waits are separately bounded and
finally abort the transport context. Upstream cancellation/timeout aborts active
fetch signals; late responses are checked before matching or another page. Session
epoch is checked before/after every query/page, and actual session owner is
rechecked after lookup. A-B-A increments invalidate the old request even when
owner string is again identical. No cross-owner returned row is accepted.

Concurrency: freezing the upper ID excludes an endlessly growing tail. Status
updates cannot move membership because no status filter/cursor is used. Surviving
rows in the fixed interval are sought by immutable ID without offset shifting.
This is NOT a multi-request database snapshot: a new row behind the cursor or
changed membership can appear on the next retry. Therefore even a fully empty
search is NOT definitive receipt absence. Unmatched same-owner receipts, transport
errors, duplicates/malformed pages and safety-budget exhaustion produce explicit
pending/recoverable outcomes; hints are retained. Extremely large/slow histories
can remain incomplete and require retry/support; this is not unlimited scanning.

Factory matches returned order to account/order hash/SKU and product/provider;
backend receipt verification still enforces lane/identity/test marker and commits
proof before success/consume. Known unpaid recheck also requires the native SKU
and exact order/product binding. Token columns and lane provenance are NOT added
to client grants/projections. Legacy NULL lanes are still handled by existing
backend denial/review, never inferred or relabeled by client scanning.

My Purchases auto/manual restore, Payment Failed/status recovery, startup/resume
restore and native/late-receipt callbacks converge on these corrected factory
paths. Ordinary private purchase-history keyset pagination and entitlement-checked
purchase destinations are unchanged. The general exported getOrdersByUser list
is retained for compatibility but has NO current payment-recovery caller.

No API row cap increase, replacement-charge action, sensitive SELECT(*), raw token
exposure, RLS/grant relaxation or standalone hold bypass. Existing authoritative
capabilities suffice, so no new RPC/migration/deployment contract was introduced.

5. PA-01 REGRESSION RESULTS

LOCALLY VERIFIED: 42/42 node:test cases in
 mobile-app/scripts/play-recovery-pagination-selftest.cjs
uses actual ordersRepository, case conversion and billing factory; fake transports
implement filters/order/limit/abort/then/singular reads, not duplicated recovery.

Coverage includes: 1,001 and larger mixed statuses; caps 1/7/17/73/137/1,000;
exact paid proof without list/native lookup; later-page matching; identical
created_at values; terminal empty query after capped short pages; duplicate and
repeated pages; invalid/foreign/provider/SKU rows; transport errors and retries;
concurrent tail/behind-cursor inserts and status updates; missing/foreign exact
orders; paid/pending/cancelled/refunded/failed and revoked fulfillment; consumed/
lost native receipt with owner hint; process death/missing hint; late cancelled
receipt; pending-to-purchased transition; duplicate callback; page timeout, page
and row budgets, external abort ignored by transport, bounded termination;
account/epoch changes during pagination, exact read AND authoritative proof;
A-B-A; no new charge/client consume; unproved/unknown-lane/held responses retain
attempts. Existing 53 lifecycle and 81 launch cases preserve dispatch/cancel races.

Standalone-hold/lane refusal in the new client suite uses synthetic verdicts;
actual handler/SQL hold enforcement is separately verified by current 174 boundary,
57 held-verifier and fresh financial/concurrency SQL suites. No synthetic success
is claimed as a live isolated-test settlement acceptance.

PostgREST integration: NOT VERIFIED. No installed PostgREST binary or known safe
isolated API environment was available. Native PostgreSQL exists and was freshly
verified, but it is not the PostgREST HTTP service. No hosted fallback or application
URL was used. Actual platform row caps/content-range/error behavior still needs
independent API/device acceptance; client algorithm is tested under synthetic caps.

6. PA-02 ORIGINAL REPRODUCTION — BEFORE FIX

The same original independent probe (section 3) loaded the actual web Notes
component with note A and URL A, replaced route params with note B/URL B in the
same mounted hook instance, and observed iframe URL A while Share used note B.
Manual reload was a positive control: authoritative signing for B corrected URL.
Exit 0 and original log retained before editing any mobile code. No browser
visual defect, network request or real signed PDF was used in this reproduction.

7. PA-02 ROOT CAUSE, IMPLEMENTATION AND SAFETY

Original web state used useState(pdfUrl) once in the route component without
resetting source/errors/pending authorizations when document identity changed.
Current source:
 {ref('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx','return <PdfViewerSession')}
 {ref('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx','export function PdfViewerSession')}
 {ref('mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx','const current =')}

The route wrapper now keys PdfViewerSession by JSON-encoded [noteId,pdfUrl].
React document replacement disposes the old state/subscription and creates new
source/error/loading/single-flight refs atomically, consistent with the existing
native document-session pattern. A-B-A and same-note/new-URL create distinct
sessions when identity changes. Invalid/missing B URLs render the B error path,
never A's source/share metadata. iframe title uses current document title.

Each session captures owner AND auth epoch, has an alive flag and generation
counter, cleans its auth subscription and invalidates continuations on unmount.
Reload clears the old iframe source before waiting, uses the existing authoritative
getSecureNoteUrl(noteId), and publishes only while session/generation/owner/epoch
remain current. Old iframe error handlers are generation-bound, so errors from
an old URL/replaced document cannot fail the current one. Account switch and
A-B-A suppress both late success and further work in the obsolete session.

The existing signing service bounds its transport; viewer invalidation prevents
late effects rather than adding a second signing/cache system. This component
owns no Blob, interval or native file resources. No public Storage URL, offline
paid Notes fallback or free-preview policy change. Native Notes viewer and all
Question Paper source remain byte-for-byte unchanged. Browser iframe render/error
observability is still a separately documented limitation, not solved by keys.

8. PA-02 REGRESSION RESULTS

LOCALLY VERIFIED — SOURCE FIXED — BROWSER ACCEPTANCE PENDING.
15/15 node:test cases in mobile-app/scripts/web-notes-document-selftest.cjs execute
actual wrapper/session/component hooks. A generic keyed boundary in the existing
hook harness applies key replacement/cleanup; no document-switch implementation
is duplicated in the test. It is JSX/component-state verification, not native
Yoga, browser PDF rendering or an installed React Navigation journey.

Cases: initial A and consistent title/source/share; same-instance A->B; A->B->A;
same ID/new URL; replacement during authorization; late A success/error; invalid/
missing/insecure/local B URL and absent params; retired iframe error across route
cycles; current-note reload/expired link; entitlement denial with no old/public
fallback; owner switch/A-B-A while loading; unmount during success/error;
subscription cleanup. Existing P2 quality test retains original owner isolation
and server-authorized retry assertions, adapted to the exported document session.

No installed local browser/Chromium/Playwright harness was found, so actual route
reuse and document rendering remain NOT VERIFIED. No browser/device visual
acceptance is inferred from JSX or official React key semantics.

9. UPDATED H03 AND M02 STATUS

H03: LOCALLY VERIFIED for current dispatch/late receipt/cancellation/orphan and
row-capped recovery triggers. SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING.
M02: LOCALLY VERIFIED for current history/destination/restore/recovery journeys,
including omitted paid orders. SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING.

Both original local recovery gaps now have correct-trigger assertions and broad
regression evidence. Existing server entitlement/destination/owner/history checks
are unchanged and freshly database verified. Recovery remains conservatively
pending when no safe lookup/proof completes; this is not failed-payment evidence.
Hosted old-client/provider/native acceptance and PA-01's genuine PostgREST boundary
remain open. Neither H03 nor M02 is marked production-closed from local results.
''')
add('''10. ALL 17 ORIGINAL FINDINGS — CURRENT EXECUTION AND PRESERVATION

Status describes evidence boundary, not production approval. All relevant tests
below ran during THIS phase; prior passes are not substituted for current runs.

H01 DATABASE VERIFIED locally; SOURCE FIXED — HOSTED ACCEPTANCE PENDING.
 Current review manifest validates eight bundles, 32 backend/three client RPC
 call sites, named signatures and JWT policies; 29 mutations/prepared DB contracts
 pass. No RPC/schema/Edge contract changed. Hosted coordination/old clients pending.
H02 DATABASE VERIFIED for held local path. Actual 174 boundary/57 held-verifier
 and financial state/parallel SQL checks pass. Literal source/SQL holds preserved;
 historical finance and hosted parity remain pending. No test entitlement invented.
H03 LOCALLY VERIFIED; SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING.
 53 lifecycle/81 launch plus new 42 recovery cases preserve late/pending/cancel/
 timeout/epoch safety and resolve PA-01. Real native/provider acceptance pending.
H04 DATABASE VERIFIED locally. Fresh full chain/55 suites/races and 18 permitted
 safety guards pass; CI/runner configuration unchanged, actual CI pending.
H05 PARTIALLY FIXED overall. Current 101 boundary/39 actual worker checks and
 five races pass; worker sources/SQL dispatch and lease fences unchanged. Hosted
 jobs, delivery, backlog/cursor progress/provider latency still NOT VERIFIED.
M01 DATABASE VERIFIED locally. Existing token-free grants/projections and digest
 indexes preserved; private/history/privacy/4096-byte token SQL passes. New recovery
 projection stays explicit/token-free; hosted/older select(*) compatibility pending.
M02 LOCALLY VERIFIED; SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING.
 New recovery lookup plus unchanged history/destination/restore/Open/owner/denial
 suites and real destination SQL pass. History semantics are not recovery semantics.
M03 SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING. Current Home state/race/retry
 and ownership tests pass; Home resources/components unchanged.
M04 SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING. Current profile loading/save/
 partial persistence/stat tests pass; profile authority/repository unchanged.
M05 SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING. Current Paper deadline/export/
 cancel/cleanup/session/visibility tests pass. Question Paper/native Notes code
 unchanged; no device/PDF/picker acceptance claimed from these tests.
M06 DATABASE VERIFIED locally; SOURCE FIXED — HOSTED ACCEPTANCE PENDING.
 Current admin policy and upload AAL/MFA fail-closed matrices pass; policy, handler,
 grants and real enrolled-admin/gateway acceptance remain unchanged/pending.
M07 SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING. Current layout/contrast/role
 tests pass; targeted prior accessibility changes preserved. No physical acceptance.
M08 BLOCKED — OWNER ACTION REQUIRED for approved complete retention lifecycle.
 Current review-only/hold ACL and non-destructive SQL passes (24 ASSERT executions).
 No expiry job, policy approval, record deletion or reclassification occurred.
L01 SOURCE FIXED — HOSTED ACCEPTANCE PENDING. Explicit JWT stanza preserved;
 current 15 handler tests, public catalog tests and gateway mutations pass.
L02 LOCALLY VERIFIED source behavior: actual production v1/legacy/unknown-lane
 and held standalone regressions pass; no legacy lane guessing or fallback added.
L03 SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING. Current 36 provider/payment-state
 tests and safe polling/verdict navigation pass; messages unchanged.
L04 SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING. Current selector/Home ownership/
 scope/deduplication/error tests pass; recommendations unchanged.

Protected previous reports/evidence: prior-audit-hashes.json checks 3,474 files.
Only the CURRENT play-remediation-manifest.json was intentionally refreshed under
Step 8 authorization. Other 3,473 historical/report/evidence payloads unchanged.
Baseline preservation: 1,872 files, ten intended modifications, 1,862 unchanged,
zero missing. Existing prior edits inside modified files were extended in the
scoped paths; unrelated work was not reset/replaced. See full task-relative hashes.

11. EXACT CHANGED FILES, SOURCE REFERENCES AND CONTRACTS

Five application files modified:
 ordersRepository: existing explicit projection reused; two recovery methods,
 context checks, bounded keyset scan and identity validation added.
 playBillingCore: all list-based recovery calls replaced; cancellation/session
 lookup context and retryable incomplete handling added; exact SKU/order checks.
 playBillingService/ports: wire/type the two authorized repository capabilities.
 PdfViewerScreen.web: document-keyed wrapper/session, epoch/alive/generation guards,
 current document iframe title and retired-callback suppression.

Existing tests updated only for changed implementation boundaries:
 lifecycle.test.cjs supplies exact/filter ports with owner identities while
 retaining all 53 original assertions/scenarios.
 scripts/p2-quality-selftest.cjs tests the exported document session and supplies
 auth epoch; existing owner hiding/signing retry assertions remain intact.

Release checker adds repository/ports/adapter/web viewer and both new test inputs
 to guarded hashes. Mutation suite adds six drift rejections. Current review
 manifest regenerated; SQL signatures unchanged, no migration/Edge change.
Historical artifact source manifest, prior audit baselines and reports untouched.

Full task-relative before/after SHA-256 (also machine-readable in changes.json):
''')
for item in changes['modified']:
 add(f" {item['path']}\n  before {item['before']}\n  after  {item['after']}")
for name in changes['new_tests']:add(f" NEW {name}\n  SHA-256 {hashlib.sha256((R/name).read_bytes()).hexdigest()}")
add(f'''Current source anchors for supporting changes:
 {ref('mobile-app/scripts/play-billing-tests/lifecycle.test.cjs','getPlayOrderById')}
 {ref('scripts/p2-quality-selftest.cjs','PdfViewerSession')}
 {ref('scripts/check-play-release-contracts.cjs',"'mobile-app/src/repositories/ordersRepository.ts'")}
 {ref('supabase/tests/play-release-contracts-selftest.cjs','recovery/document reviewed input drift')}
 {ref('mobile-app/scripts/play-recovery-pagination-selftest.cjs','for(const [n,cap]')}
 {ref('mobile-app/scripts/web-notes-document-selftest.cjs',"test('initial A")}

12. NEW TESTS, ACTUAL RESULTS AND COMMAND LEDGERS

Evidence root: docs/audit/play-production-readiness-final/scoped-remediation-evidence/
run.py strips application/provider/PG credentials, records exact command arrays,
exit/duration and raw output to a new per-label directory; it propagates child
failure status. Every directory is created with exist_ok=False to prevent log
replacement. Broad runner and database driver retain their own child ledgers.
commands.json indexes all substantive execution results, originals and reruns.

Key commands (repository root; no --full/build/export option):
 python3 scripts/check-readiness-local.py --output docs/audit/play-production-readiness-final/scoped-remediation-evidence/broad-initial
   exit 1: 240/243; two EPERM and one outdated web fixture.
 python3 scripts/check-readiness-local.py --output docs/audit/play-production-readiness-final/scoped-remediation-evidence/broad-final
   exit 0: 243/243; 229 Node entrypoints, on final runtime code and corrected fixture.
 python3 .../scoped-remediation-evidence/run.py recovery-final node mobile-app/scripts/play-recovery-pagination-selftest.cjs
   exit 0: 42/42; same final test file also passes in broad-final.
 python3 .../scoped-remediation-evidence/run.py web-pdf-second node mobile-app/scripts/web-notes-document-selftest.cjs
   exit 0: 15/15; also passes in broad-final.
 python3 .../scoped-remediation-evidence/run.py focused-lifecycle-initial node mobile-app/scripts/play-billing-tests/lifecycle.test.cjs
   exit 0: 53/53; final broad repeats it on final source.
 python3 .../scoped-remediation-evidence/run.py focused-launch node mobile-app/scripts/final-play-launch-selftest.cjs
   exit 0: 81/81; focused summary also exit 0.
 python3 .../scoped-remediation-evidence/run.py p2-quality-corrected node scripts/p2-quality-selftest.cjs
   exit 0: 12/12 including original PDF authorization/owner checks.
 node scripts/check-play-release-contracts.cjs --write
   exit 0: current local-only review manifest refreshed; exact invocations in
   manifest-write/manifest-refresh, no SQL/hosted execution flag changed.
 node supabase/tests/play-release-contracts-selftest.cjs
   exit 0: 29 drift mutations rejected; final broad and DB integration repeat it.
 python3 .../scoped-remediation-evidence/run.py runner-guards-final python3 supabase/tests/play_prepared_runner_test.py
   exit 0: 18/18 with temporary sockets/MOCKED psql, distinct from actual SQL run.
 python3 .../scoped-remediation-evidence/run.py website-catalog node website/scripts/question-paper-catalog-selftest.mjs
 python3 .../scoped-remediation-evidence/run.py website-papers node website/scripts/question-paper-selftest.cjs
   both exit 0; website links also pass in broad.
 python3 .../scoped-remediation-evidence/run.py diff-check git diff --check
   exit 0.

Final broad also runs mobile/admin TypeScript, ESLint, cached checks of all 26 Edge
entrypoints + PDF validator, 77 Deno unit tests, payment-state 36, boundary 174,
held verifier 57, worker boundary 101, restore-screen nine, history/navigation,
Home/profile, Question Paper/PDF/native/quiz/catalog/auth/security/ownership tests.
Counts overlap across wrappers; do not sum them into an invented unique-case total.
No line/branch-coverage percentage, native visual or genuine provider pass claimed.

13. INITIAL FAILURES, RERUNS AND LIMITATIONS

 - Original probes intentionally assert/reproduce old defects and exit 0 BEFORE
   source edits. They are not post-fix correctness checks; new tests assert the
   same triggers now behave correctly through the current implementation.
 - recovery-initial: 33/36 passed, three failed. New budget fixtures accidentally
   used a receipt matching the retained local hint, so production correctly took
   the hint path and never scanned. Fixture now keeps a distinct unresolved hint
   to exercise scanning. No incomplete-scan expectation was weakened. second run
   36/36; six added exact/proof/abort/retry cases yield final 42/42.
 - web-pdf-initial: 14/15; asynchronous UI callback returns void and test inspected
   state before the signing continuation completed. Awaited a harness tick after
   event completion; same source/share/error assertions preserved, 15/15 pass.
 - broad-initial: 240/243. closed-testing and build-inputs report nested Node
   spawnSync EPERM. P2 quality's old harness expected iframe at the route wrapper,
   which now correctly returns a keyed session. Adapted only the existing PDF
   case to the named session/epoch port; all original authorization assertions
   pass, as do new wrapper-key tests. Final permitted broad 243/243.
 - restricted runner guards: exit 1, 18 Unix-socket EPERM setup errors; no SQL.
   Permitted guard rerun 18/18. Disposable database first start also exited 1
   in the restricted socket context after initdb passed. The generic pg_ctl
   failure is retained; its initial server-log payload was not separately archived.
   Reviewed local socket permission allowed start; no automatic approval rejection
   or hosted fallback occurred.
 - An initial apply_patch context mismatch was rejected atomically; no partial
   source write from that failed patch. Subsequent valid scoped patch applied.

No existing tests were changed merely to accept wrong recovery or stale PDFs.
Historical audit errors/reports remain intact; new failures/reruns have separate
logs. Ad-hoc read-only file/tool discovery remains in the session tool transcript;
all substantive verification commands/exits are retained on disk. No test fixture
performs a real charge/refund, hosted query or native build.

Limits: synthetic PostgREST filters/caps and component-state/JSX, not actual HTTP
PostgREST, React Native bridge, browser PDF rendering or Play/provider/merchant
permissions. No supported-old-binary installation, visual/a11y or real CI was run.
Hosted/provider/staging smoke tests were intentionally excluded and never counted
passed. Documentation network reads were limited to primary documentation; no
application/provider endpoint was invoked.
''')
add(f'''14. FRESH DATABASE AND CONCURRENCY VERIFICATION

No SQL/backend contract changed; nevertheless the complete local baseline was
repeated, not cited from Phase 5. New local-only PostgreSQL 17.12 cluster:
 {identity['data_directory']}
 socket {identity['socket']}; port {identity['port']}; database ap_ci_phase6;
 system identifier {identity['system_identifier']}; listen_addresses='' (TCP OFF).
Private root/socket mode 0700; new random local password file mode 0600, never
printed or copied to evidence. Parent env allowlists PATH/HOME/LANG and removes
inherited application/PG redirection/credential variables. psql uses -X/-w,
/dev/null password file and bounded connection/statement/lock settings.

Before any migration/test SQL, compare real database/user/data directory/socket/
port/version/system identifier, disabled TCP and inet_server_addr() IS NULL.
Fresh target DB identity also captured before stub. Prepared read-only preflight
checks exact reviewed body/argument/return/owner/grant/search-path/trigger/column
contracts. No application .env URL or existing hosted/local application DB reused.

verify-db.py replay replay-final: exit 0. Stub, all {db['migrations']} applicable ordered
migrations and seed each exit 0, exact per-file hashes/commands/logs retained.
verify-db.py full integrated-final: exit 0, ALL SUITES PASSED; fresh independent
integrated replay runs seven prepared + 48 direct SQL suites = {db['registered_suites']}.
verify-db.py counted-admin counted-final: exit 0; original tests ran unchanged,
then evidence-only copies retaining every ASSERT counted successful executions
with temporary counters and check_asserts=on. Total {db['assertions_total']:,}; exception traps,
loop executions, older framework checks and Python race checks are distinguished.
''')
for name,count in sorted(db['focused_successful_assertions'].items()):add(f' {name}: {count} successful ASSERT executions')
add(f'''Separate 14 older framework suites: {db['older_framework_passes']} PASS / 0 FAIL.

Actual independent-session results in integrated-final/all-suites.log:
 - Eight Play settlers: one new payment/entitlement, correct replay; cross-owner
   token reuse denied, duplicate charge recorded without another entitlement.
 - 4096-character opaque receipt/void-token deduplication; injected entitlement
   failure atomically rolls back order/payment, same token retry commits once.
 - Eight mixed-lane paid replays and eight held callbacks: no test money/access/
   wallet effects. Immutable lane/unknown provenance and old-signature denial pass.
 - 39 worker checks, four scenario groups, FIVE eight-session races (payment/
   catalog/cursor/compensation claim and refund-dispatch preparation). Expired/stale
   lease completion denied, exhausted crash retries visible/parked, failed page
   cannot advance, refund dispatch fence survives lease replacement.
 - Concurrent admin revision conflict and product insert reserve one SKU/job;
   wallet/discount/late-capture races preserve balances/reservations and no deadlock;
   provider-order creation and parallel Razorpay webhook/client/Play grant once.
 - Actual local handler/SQL integrations (Auth/Storage/providers mocked): signed
   webhook harness 25 checks, content authorization 45 cases, isolated non-Play
   test lane, refund/reversal rollback/idempotency and service-role ACLs pass.

PostgreSQL policies/grants/locks/indexes/transactions are real. Supabase Auth,
Storage, cron/Vault/pg_net and providers remain local stubs/test doubles; no scheduler
setup or actual provider transaction occurred. Modeled backlog throughput is not
hosted latency evidence. Database-summary.json records current counts and original
logs rather than assuming the old baseline.

Cleanup: identity/inventory/pg_ctl stop all exit 0. Only this phase's cluster data,
new password, socket and root directory were removed. cleanup-final/cleanup.json
and environment-removed.json record stopped/absent state; unrelated services were
not changed. No disposable DB or credential from this phase remains running.

15. ADDITIONAL DEFECTS AND OUT-OF-SCOPE RISK REVIEW

No additional unrelated application defect was independently reproduced in this
scoped phase. Fixture errors above are test/harness issues, not new production
findings. During review, text-ID ordering guards were kept in PostgreSQL's
collation domain rather than inventing JavaScript ordering for legacy IDs.

Interactions reviewed: PA-01 uses the existing deadline utility without changing
Splash startup, referral focus loads, Question Paper list rendering, native file/
permission waits or iOS export cleanup. It adds bounded network/row/page work and
explicit incomplete states; large histories beyond budgets need support/retry.
PA-02 changes Notes web identity/state only; it cannot establish reliable iframe
PDF render failure observability and does not alter the native renderer or free
paper export policy. Existing font/a11y improvements remain intact and still need
physical acceptance. No JSON/webhook ingress or scheduler/source refactor occurred.

These source-inferred risks from the audit remain acceptance/review targets, not
new visually observed bugs: unbounded native startup waits, same-account referral
focus overlap, huge paper ScrollViews, PDF engine/iframe observability, native
filesystem/permission behavior, iOS temporary exports, large-font/TalkBack layouts
and hosted ingress limits. No severity was invented without reproduction.

16. EXISTING AAB, SOURCE DELTA AND REBUILD REQUIREMENT

Retained artifact:
 {aab['aab']}
SHA-256: {aab['aab_sha256']} (unchanged).
Recorded package in.medveda.app, version 1.2.3/versionCode 17, testing profile and
OTA disabled remain historical/fresh-Phase-5 artifact evidence. This phase
recomputed checksum and associated source-manifest comparison; did NOT rebuild,
re-sign or freshly rerun all native artifact validators.

Current candidate versus its 316-path associated source manifest: {len(aab['changed'])} paths
changed, {aab['unchanged_count']} unchanged and {len(aab['new_runtime'])} runtime source paths absent from old manifest.
Exact paths: aab-comparison.json; prior artifact provenance itself untouched.
The current PA-01 repository/core/ports/adapter and PA-02 web viewer source differ
from that artifact-associated revision. Earlier H03/M02/Home/profile/Question Paper/
a11y/payment-message/recommendation remediations were already newer as documented
in the independent audit. An unchanged checksum cannot mean those new fixes exist
inside the artifact. Source-manifest comparison is not JavaScript decompilation.

PA-01 requires a future separately authorized AAB to ship Android recovery changes.
PA-02 alone needs a web bundle release/browser acceptance, not an Android rebuild.
Combined client remediations still require a new artifact. No version/signing/
package/native dependency/OTA policy changed here; EAS remote versionCode and
registered upload certificate remain unverified. No AAB/APK/export/prebuild ran.

17. HOSTED/BACKEND DEPLOYMENT REQUIREMENTS

PA-01/PA-02 add NO migration, RPC, SQL fixture, Edge Function or backend deployment.
Existing authorized owner SELECT/filter/order/abort capabilities and the existing
owner-scoped fulfillment RPC are sufficient. Client projection/grants remain
unchanged; no maximum API row limit change is required or recommended.

This does not certify that current hosted prerequisites are already installed.
H01's current ledger/RPC/ACL/hash/JWT/RLS/Storage parity, actual PostgREST behavior,
older supported clients, worker activation/delivery/provider permissions and
historical financial review still require separately authorized read-only evidence
and coordinated deployment/acceptance if discrepancies exist. Do not blindly
apply all local migrations or use dated captures as today's ledger. All holds
and closed-sales policy remain preserved; no rollout authorization is inferred.
''')
add('''18. REMAINING RELEASE GATES G01-G24

Status applies to this candidate only. Roles below identify responsibility, not
proof named owners have accepted/signaled approval. Dependencies and required
evidence are retained; no hosted/provider gate is silently marked passed.

Gate | Evidence required | Responsible role | Dependencies | Current status
G01 Remediation/source freeze | PA-01/PA-02 correct-trigger tests, reviewed exact candidate hashes | Engineering lead | This scoped report | LOCALLY VERIFIED; independent review/acceptance still required
G02 Local SQL integrity | full chain/suites/assertions/roles/settlement and worker races | DBA/backend QA | Frozen candidate/private DB | DATABASE VERIFIED: 103/55/1,022 + 571/39, five worker races
G03 Local mobile/backend tests | tsc/lint/Deno/recovery/PDF/lifecycle/state/guard/mutation ledgers | Release QA | Frozen source | LOCALLY VERIFIED: final 243/243, new 42/15, guards 18; original failures retained
G04 Hosted migration ledger | timestamped intended-project ledger and reviewed missing versions | DBA/backend owner | Separately authorized read-only capture | NOT VERIFIED
G05 Hosted RPC/grants/schema | exact bodies/names/returns/owners/ACL/search paths/indexes/constraints/RLS | DBA/security | G04 + supported versions | NOT VERIFIED
G06 Hosted Edge parity | current full transitive source/deployment/JWT configuration hashes | Backend operations | G04/G05/coordinated rollout | NOT VERIFIED; no PA-01/PA-02 backend deploy introduced
G07 JWT/MFA/Auth/Storage | real valid/expired/anonymous/foreign/admin AAL policy matrix, direct-read denial and signed-link expiry | Security QA/backend owner | G05/G06/enrolled admins | NOT VERIFIED
G08 Scheduler/worker health | intended active jobs, secret-match booleans, delivery/queues/backoff/leases/park/cursor/latency observations | SRE/backend operations | G05-G07/provider permissions | PARTIALLY FIXED; local behavior verified, hosted acceptance NOT VERIFIED
G09 Provider configuration | Google app/service-account/product/BUY/IN/INR eligibility, Razorpay mode/webhook/permissions | Provider account owner | Identified accounts/authorized inspection | NOT VERIFIED
G10 Historical financial review | evidence-based lane/refund/referral/wallet/eligibility/reporting adjudication | Finance owner + DBA | Authorized redacted provider/order review | BLOCKED — OWNER ACTION REQUIRED
G11 Retention approval/lifecycle | approved class-specific periods/holds/disclosures/processors/backups + reviewed implementation/operation | Legal/privacy/finance | Owner decisions/dependency inventory | BLOCKED — OWNER ACTION REQUIRED; REVIEW_ONLY remains non-destructive
G12 Supported older clients | binary/version inventory and projection/lane/history/recovery/upgrade acceptance | Product/release/backend QA | G04-G07 + support policy | NOT VERIFIED
G13 Standalone hold | exact deployed source and SQL hard holds; no shared money/eligibility effects | Finance/security owner | G05/G06/G10 | DATABASE VERIFIED locally; SOURCE FIXED — HOSTED ACCEPTANCE PENDING; HOLD ON
G14 Production sales authority | explicit financial/product owner sign-off and distribution/sales policy | Authorized owner | Financial/security/provider gates | BLOCKED — OWNER ACTION REQUIRED; no sales enabled
G15 Build/distribution policy | approved Play vs Razorpay/native/runtime/OTA effective configuration | Release owner | G01/G12/G13/G14 policy decision | NOT VERIFIED for future artifact; old AAB is testing only
G16 Final AAB | separately authorized frozen-source build/config/locks/checksum/native checks | Android release engineer | G01/G03/G15/signing/version decisions | NOT VERIFIED; PA-01 and earlier fixes require new AAB
G17 Upload signing certificate | registered Console UPLOAD fingerprint match, app-signing certificate separately identified, validator warning disposition | Play Console owner | Secure Console read + G16 | NOT VERIFIED; no signing change
G18 Google Play versionCode | actual Console code/track precedence and EAS remote availability | Play Console/release owner | Account inspection/G15/G16 | NOT VERIFIED; old 17 unchanged
G19 Physical Android/a11y | installed final checksum and device/SDK/16KB/PDF/Billing/offline/200% font/TalkBack/back/keyboard matrix | Mobile release QA | G16-G18/hosted readiness | SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING
G20 Licensed Play purchase | approved hold-preserving isolation/test plan, account/track/instrument and success/pending/cancel/late/duplicate/process-death/consume/restore evidence | Billing QA + Google owner | G07-G09/G13/G16-G19 | NOT VERIFIED; no real provider invoked
G21 Razorpay acceptance | approved distribution/mode/UPI/callback/webhook/status/response-loss/account/amount/entitlement tests | Payment QA + Razorpay owner | G07-G09/G14/G19 + separate authorization | NOT VERIFIED
G22 Refund/void/recovery acceptance | authoritative reversal/entitlement/accounting once, retry and actual scheduler latency evidence | Payment QA/finance/SRE | G08/G20/G21 + provider test plan | NOT VERIFIED; synthetic/SQL evidence only
G23 Store/privacy/operations | listing/Data safety/privacy/deletion/app-access/app-links/delivery/monitoring/support/rollback and applicable Console access | Product/privacy/release owner | G10-G12/G17-G22 | NOT VERIFIED; PA-02 SOURCE FIXED — BROWSER ACCEPTANCE PENDING
G24 Final production approval | explicit signed release decision against exact artifact/deployment revisions and all mandatory evidence | Authorized release owner | All mandatory gates | BLOCKED — OWNER ACTION REQUIRED; NO-GO

No new production Play lane, isolated entitlement scheme, owner policy duration or
historical reclassification is inferred. Do not enable test/shared settlement to
force G20 to pass. A successful AAB build alone satisfies no hosted/provider gate.

19. RECOMMENDED NEXT PHASE

Independently review the frozen scoped candidate and reproduce the corrected
row-cap and document-switch triggers. Exercise actual safe local PostgREST/browser
integration if provided; then obtain separately authorized current hosted read-only
parity/operational evidence and owner decisions for historical finance, retention,
supported versions and hold-preserving provider acceptance. Resolve actual evidence
failures before a separately authorized final build and physical/provider QA.

No additional speculative source refactor is proposed for PA-01/PA-02. Known-order
recovery no longer depends on total history size; unknown receipt scans correctly
remain pending outside budgets. Retain explicit boundaries in support/acceptance.
Do not deploy archived bytes blindly, restore sensitive grants, infer NULL lanes,
clear uncertain hints, initiate replacement charges or remove the financial hold.

20. FINAL VERDICT AND PRESERVATION

PA-01: LOCALLY VERIFIED; SOURCE FIXED — AAB/DEVICE ACCEPTANCE PENDING.
PA-02: LOCALLY VERIFIED; SOURCE FIXED — BROWSER ACCEPTANCE PENDING.
H03/M02 local recovery incompleteness: resolved within the independently reproduced
scope and explicitly bounded safe lookup semantics. Hosted/provider/old-client/
physical acceptance remain unverified. H05/M08 external/owner blockers remain.

PRODUCTION NO-GO.

Ten intended baseline modifications and two new tests are listed with hashes.
All other 1,862 baseline files, previous reports and historical evidence remain
unchanged; current review manifest refreshed only under express Step 8 scope.
No source beyond the two defects and their required wiring/tests/release review
inputs was refactored. Native viewer, Question Paper, SQL migrations, financial
records, CI/deployment/build/version/signing/dependency configuration untouched.

Disposable PostgreSQL infrastructure/credentials created here were stopped and
removed. No hosted DB query/migration, Edge deploy, live provider/purchase/refund,
scheduler/sales activation, standalone hold removal, financial deletion/reclassify,
retention approval/expiry, secret exposure/rotation, AAB/APK build, version increment,
Git commit/push/reset/destructive cleanup occurred. Only primary documentation was
browsed. Final hashes/command index/cleanup/preservation artifacts are adjacent.

Primary documentation consulted before implementation:
 Expo SDK 57: https://docs.expo.dev/versions/v57.0.0/
 Supabase order: https://supabase.com/docs/reference/javascript/order
 Supabase range: https://supabase.com/docs/reference/javascript/range
 React document identity/state: https://react.dev/learn/preserving-and-resetting-state
''')
assert not O.exists(),'Refuse to overwrite an existing report'
O.write_text('\n'.join(parts),encoding='utf-8')
print(O);print('lines',len(O.read_text().splitlines()),'bytes',O.stat().st_size)
