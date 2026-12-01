from pathlib import Path
import json,hashlib,datetime
R=Path(__file__).resolve().parents[4]
E=Path(__file__).resolve().parent
TARGET=R/'docs/audit/play-production-readiness-final/PHASE-7-INDEPENDENT-TARGETED-VERIFICATION.txt'
assert not TARGET.exists(), 'Never overwrite audit evidence'
def sha(p): return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
baseline=json.loads((E/'baseline.json').read_text())
candidate=json.loads((E/'candidate-source-manifest.json').read_text())
db=json.loads((E/'database-summary.json').read_text())
identity=json.loads((E/'identity.json').read_text())
aab=json.loads((E/'aab-source-comparison.json').read_text())
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
text=f'''MEDVEDA — PHASE 7: INDEPENDENT TARGETED VERIFICATION AND LOCAL RELEASE CANDIDATE REVIEW
Report generated: {now}
Repository: /home/ganeshp8545/AyurPulse
LOCAL ENGINEERING VERIFICATION: CONDITIONAL
PRODUCTION RELEASE: NO-GO

1. EXECUTIVE SUMMARY

The scoped PA-01 and PA-02 corrections are independently supported at source and
local behavior level. H03 and M02's previously reproduced local recovery gaps
can be closed for this exact candidate within the documented recovery budgets.
No new application defect was reproduced. No application, existing test, migration,
configuration, dependency, historical report or historical evidence was changed.

This candidate is ready to be the subject of a separately authorized HOSTED
READ-ONLY parity review. That is an evidence-gathering next phase, not approval
to deploy, build, activate jobs, enable sales, remove the financial hold or release.
G01 source freeze still requires an owner decision. A subsequent source change
invalidates the affected hashes and requires appropriately scoped reverification.

Fresh evidence from this phase:
 - Broad runner: 241/243 commands initially pass; the two nested-process EPERM
   failures pass unchanged on permitted reruns. Coverage is 243/243 ACROSS RUNS,
   not a claimed clean first run. 229 Node entrypoint files.
 - Existing recovery 42/42; existing web PDF 15/15; lifecycle 53/53; Deno 77/77.
 - Additional independent actual-module recovery probes: 39/39 final; additional
   independent PDF/state/policy probes: 15/15; real ReactDOM browser checks: 10/10.
 - Disposable PostgreSQL: 103 migrations, 55 registered SQL suites, 1,022
   successful focused ASSERT executions, 571 older framework passes; settlement
   and worker races pass. Separate new SQL probe: 5,053 successful checks, mostly
   repeated keyset duplicate checks over 1,257 synthetic rows at four page sizes.
 - Real PostgREST pagination/caps: NOT VERIFIED. Actual browser PDF page rendering:
   NOT VERIFIED. The retained Chromium headless shell has no PDF plugins and the
   attempted PDF iframe was blank. Browser DOM checks are not PDF acceptance.
 - All {len(baseline['files']):,} baseline files unchanged; all 1,874 Phase 6 candidate
   manifest entries unchanged. Audit-owned database/TLS credentials and services
   removed; source and prior dirty-tree changes preserved.

CONDITIONAL refers to the unverified integration/acceptance boundaries, supported
client decisions and absence of an authorized final source freeze. No outstanding
application failure was identified in the local checks actually exercised.
Production remains NO-GO for the mandatory hosted/provider/historical finance/
retention/final artifact/device/browser/owner gates below.

2. EXACT AUDITED SOURCE SNAPSHOT

HEAD: {baseline['head']}
The working tree already contains extensive tracked and untracked remediation.
HEAD alone is not the candidate. No commit, push, reset, checkout or clean ran.
Baseline capture UTC: {baseline['utc']}
Baseline: phase-7-evidence/baseline.json
Baseline SHA-256: {sha(E/'baseline.json')}
Baseline file entries: {len(baseline['files']):,}; each records path, bytes and SHA-256.
Includes every existing Git-visible tracked/nonignored untracked file and every
preexisting file in this final-audit directory, including ignored raw evidence.
Missing tracked files, if any, are also represented by the retained Git status;
the preservation check found no baseline file missing or modified.

Candidate source snapshot: phase-7-evidence/candidate-source-manifest.json
Candidate capture UTC: {candidate['captured_at_utc']}
Candidate entries: {len(candidate['files']):,}
Candidate manifest SHA-256: {sha(E/'candidate-source-manifest.json')}
This records Git-visible source/review inputs and prior candidate manifest paths,
excluding this phase's report/evidence. It is a timestamped review snapshot, not
an owner-authorized freeze or a signed release manifest. Generated dependencies,
native caches and arbitrary ignored build trees are not release-source provenance.
The retained ignored AAB is independently hashed in section 12.

Current release-contract manifest:
 docs/audit/play-production-readiness-final/play-remediation-manifest.json
 SHA-256: {sha(R/'docs/audit/play-production-readiness-final/play-remediation-manifest.json')}
 Status remains LOCAL_REVIEW_ONLY; it was checked, not regenerated. Its embedded
 sql_execution_verified=false is historical review metadata; fresh SQL execution
 is separately evidenced here and the manifest was preserved byte-for-byte.

Read mobile-app/AGENTS.md: exact Expo 57 documentation is required before writing
code in that application scope. No mobile application/test code was written.
No applicable repository-root or ancestor AGENTS.md was found. No subagents used.
rg is unavailable (initial exit 127); subsequent searches used Python/find/grep.

Read both requested reports in full and inspected their original reproduction
probe, baselines, candidate/source/change manifests, raw initial/final test logs,
SQL counters, runner, database summaries and artifact comparison. Prior reports
were hypotheses to verify, not substitutes for this phase's current results.
reviewed-prior-evidence.json retains key reference hashes. The old defect probe
uses the removed list port and old wrapper shape; it is not a valid post-fix
correctness oracle. New probes target the same triggers through current modules.

3. PA-01 INDEPENDENT VERIFICATION

Status: LOCALLY VERIFIED — exact-order/capped-list root trigger corrected.
HTTP PostgREST, native/provider and deployed-schema acceptance remain open.

Implementation inspected:
 ordersRepository.ts:39 getPlayOrderById, :58 findPlayOrderForReceipt;
 playBillingCore.ts:38 recoveryLookup, :270 lookupAttemptForPurchase,
 :564 restorePlayPurchases, :648 recheckPlayOrder;
 playBillingService.ts:8 and :14 adapter; ports.ts:22-23 contract.
Full line-numbered relevant sources are retained in source-review-index.txt.

Known order ID: exact id + user_id + provider='play' maybeSingle query, existing
RLS, explicit token-free projection and abort signal. Validate returned identity
and owner/provider; no unrelated list/native scan is needed for a paid order.
Only get_my_play_fulfillment can establish existing paid access; order.status='paid'
alone does not. The exact projection was independently executed as authenticated
against the fully migrated PostgreSQL schema and is readable without token grants.

Unknown receipt: authenticated account hash/SKU/order hash, owner/provider/SKU SQL
filters, descending id boundary, then ascending immutable unique text id keyset
with id > last actual returned id and id <= frozen upper. Timestamps are not the
cursor. A nonempty short page never establishes completion; an empty query is
required for a normally exhausted search. SQL's collation, not JavaScript string
ordering, controls the cursor. Seen IDs reject repeats and duplicates, malformed
and cross-owner/provider/SKU rows fail conservatively.

Bounds: page request 200, at most 2,048 seek pages, 20,000 rows, 15-second search
deadline, additional bounded core waits and transport abort on completion/failure.
Session epochs are checked around each query/page and the actual current session
is reread after lookup. A-B-A invalidates stale work even when user ID is equal
again. Timed-out/aborted late responses cannot match or issue another page.

This is not a database snapshot across HTTP requests. Tail insertion is excluded
by the fixed upper bound; an insertion behind the cursor can be found on a fresh
retry. Status updates do not shift membership because status is not a filter.
Even normally exhausted no-match remains receipt uncertainty, not proof of no
charge. Histories outside the page/row/time budget can repeatedly remain pending
and need support; no unlimited-search or guaranteed eventual automatic recovery
claim is made. A retry restarts the bounded search; it does not resume a stored
cursor past the budget.

Independent probe implementation:
 independent-recovery-final.cjs loads actual repository, case conversion and
 billing factory via the existing TypeScript loader. It defines a new transport,
 clock, account, native and verifier fixture rather than importing the 42-test
 suite's setup or replacing the production lookup functions. No network/native
 provider operation occurs. Unsolicited charge/client-consume functions throw.

Exercised current behavior:
 - 1,257-row owner histories, caps 1/3/127/1,000: first demonstrate actual old
   list omission, then exact omitted-paid-order success with one exact read and
   one authoritative proof, zero unrelated scans or verification POSTs.
 - Caps 3/97/1,000: later-page receipt binding with missing/different hints,
   identical timestamps and owner/provider/SKU filtering. Held verdict remains
   pending with no entitlement success, and unresolved hint remains intact.
 - Server-specific ID ordering intentionally different from JS ordering, terminal
   empty pages after short capped pages; actual PostgreSQL keyset limits 1/17/
   127/200 traverse 1,257 identical-time rows without duplicates or omissions.
 - Repeated/duplicate pages, malformed payloads, wrong owner/provider/SKU and
   transport faults: pending + recoverable error; no settlement or hint loss.
 - Concurrent insert behind cursor, growing tail, status change; next fresh
   search finds the previously behind-cursor insertion.
 - Page, row and timeout budgets terminate with pending/recoverable outcome,
   preserve ambiguous hints and clean timers. Final probes explicitly assert
   query counts to ensure the budget branches are reached.
 - Account change and A-B-A at exact lookup, page, proof and verification response:
   no stale success event, cross-owner access or entitlement result.
 - Missing/foreign/provider-mismatched order; wrong native account and SKU;
   pending/cancelled/paid/refunded/failed states; revoked/unproved fulfillment;
   consumed/lost receipt, foreign account-bound hint, missing hint/process restart;
   late cancelled receipt, duplicate update and retry without another charge.

The current 42 recovery tests independently run unchanged in the broad suite;
they additionally exercise caps 7/17/23/29/31/37/73/137, external abort ignored by
transport, stale exact/proof epochs, pending-to-purchased callbacks and lane/hold
verdicts. Existing 53 lifecycle cases cover real-factory cancellation, native
dispatch timeout/late return, storage failure and checkout restart paths.

No raw receipt token enters the new client projection or emitted events. Tokens
are used privately for verification/coalescing and posted only to the fixed
authenticated verifier endpoint. Client lane grants were not added. Server/SQL
deny foreign product/order/provider, wrong/unknown lane and test/production misuse.
RLS/column grants and held no-shared-financial-effect assertions ran on PostgreSQL.

No duplicate settlement/entitlement grant occurred in local multi-session races;
no client receipt consumption is performed. Standalone handler and SQL holds
prevent new shared settlement/consume. Production verifier/worker proof-before-
consume controls remain. Exactly-once external HTTP delivery is not claimed:
provider consumption/retry behavior still requires approved provider acceptance.

4. PA-02 INDEPENDENT VERIFICATION

Status: LOCALLY VERIFIED for identity/session correctness.
Actual ReactDOM integration additionally verified; full-app/browser PDF acceptance
remains NOT VERIFIED.

PdfViewerScreen.web.tsx:13 returns a PdfViewerSession keyed by JSON [noteId,pdfUrl].
Replacement disposes the old session and initializes source/errors/busy/ref state
for the new identity. Same ID with changed URL and A-B-A create new sessions.
Session captures owner+epoch, alive flag and generation. Auth callbacks clear
source and invalidate work; cleanup unsubscribes and marks the session dead.
Reload first removes iframe source, single-flights getSecureNoteUrl(current note),
and publishes only for the current owner/epoch/generation/live session. Old iframe
error callbacks also carry a generation check. Share ID and iframe title are
derived from the current session props.

15 independent component-state/policy tests execute actual wrapper/session code
with a separate hook runtime that throws on writes to retired state. Passed:
A->B, A->B->A, same ID/new URL, late prior authorization success and failure,
invalid/missing/insecure/local replacement URLs, manual reload/single flight,
expired-link retry, entitlement denial, account switch/signout/A-B-A and unmount
during either resolution path. Source/title/share identity stays consistent;
no retired async operation writes current or unmounted state.

The production secureNotesService also runs in the independent policy probe:
PAID_NOTES_OFFLINE_ALLOWED=false, paid offline access is refused, a caller's
freePreview boolean cannot bypass authoritative preview metadata, and a genuine
free preview can still request a signed URL. Current signing remains online and
bounded; no public storage URL/cache fallback or native paid-note policy changed.
Existing 15 web PDF tests also pass unchanged.

An existing browser path was found beyond PATH/project dependency roots:
 retained Chromium headless shell, version 158.0.8127.88;
 existing Playwright in the installed VS Code Java extension.
local-capabilities.json records binary hash, paths and version. No installation.
browser-pdf-final.cjs serves only an audit-owned loopback HTTPS fixture page,
current TSX component and synthetic PDFs. It loads the installed React 19 and
ReactDOM libraries directly; no application web bundle/release build is produced.
All external requests are blocked. Auth/signing/RN/navigation/share controls are
explicit test ports; real React keys, effects, DOM and browser history are used.

10/10 browser integration checks pass: initial identity, history A-B-A, same-ID
URL replacement, late success/error, invalid replacement, manual expired-source
recovery, entitlement denial, account A-B-A and unmount cleanup. Page errors=0;
external requests=0. These are more than mocked component tests, but they are
not a full React Navigation/Auth/Storage/product sharing journey.

PDF rendering was actually attempted using locally served application/pdf bytes.
The retained headless shell reported no PDF plugins; iframe body was empty and
the screenshot shows no rendered PDF page. Thus visual PDF identity, real signed-
link expiry/HTTP error observability, browser PDF engine and supported browser
acceptance remain NOT VERIFIED. No browser PDF rendering pass is inferred from
iframe.src, load events, network response or DOM assertions.

5. H03 AND M02 CLOSURE / RECOVERY ENTRYPOINT TRACE

H03 LOCAL recovery gap: CLOSED within tested bounds.
M02 LOCAL recovery gap: CLOSED within tested bounds.
Both remain SOURCE FIXED — AAB/DEVICE/HOSTED/PROVIDER ACCEPTANCE PENDING.

Entrypoint | Current route through corrected contract | Evidence / boundary
My Purchases focus and Restore button | MyPurchasesScreen:115 -> lazy playBillingService.restorePlayPurchases -> exact saved-hint check + keyed receipt scan | Actual screen/restore tests and independent factory probes; history stays separate.
Restore Purchases retry | restoreRun effect reruns same restore, surfaces pending/failed/recoverableErrors and refreshes history | No replacement-charge action; owner/epoch UI guards retained.
Payment Failed (Play) | PaymentFailedScreen:82/:150 refuses Razorpay polling for Play; Check My Purchases -> same restore | This is a navigation handoff, not a direct Play recheck call. State/copy tests pass.
Payment Failed (Razorpay) | recoverPayment fixed verifier URL + expected owner | No orders list dependency; distinct provider path unchanged.
Late native callback | ensurePlayBilling:411 -> handlePurchase -> lookupAttemptForPurchase -> valid owner hint OR findPlayOrderForReceipt | Late/cancel/pending/duplicate/session tests execute actual factory.
Late requestPurchase result | startPlayPurchase:486 return continuation -> same handlePurchase | Timeout does not cancel native payment; lifecycle tests retain late owner binding.
Checkout restart | createPlayOrder:190/startPlayPurchase:449 reject durable unresolved attempt; summary routes My Purchases/Restore | Ambiguous hint blocks a replacement checkout; definitive unpaid/terminal cleanup preserved.
Startup/resume/account restore | AppNavigator:152 -> lazy restorePlayPurchases on owner availability/active | Adapter supplies exact/keyset ports; restore scoped by owner and epoch.
Pending/order recheck API | recheckPlayOrder:648 -> getPlayOrderById, proof if paid, exact native binding otherwise | Export remains wired although no current screen imports it directly; exercised independently.
Account-bound durable restoration | medveda:play-attempt:<owner> -> owner/epoch checked reads, exact paid/refunded recheck, authoritative terminal clear | Foreign hints are not read/cleared for the other account; A-B-A rejects old work.

Repository-wide caller search found getOrdersByUser only at its exported
definition. No current payment recovery caller depends on that incomplete list.
General getOrderById and private purchase-history paging have different purposes;
neither is used as a complete Play receipt inventory. Current supported Play
restoration is build-gated to the standalone testing distribution. A general
production Play build/older installed client recovery is not implied.

6. ALL 17 ORIGINAL FINDINGS

Status is local evidence boundary, not production acceptance. Roles are proposed
accountable functions; named owners and sign-offs are still needed.

H01 Schema/RPC/Edge compatibility — DATABASE VERIFIED LOCALLY; hosted pending.
 Current manifest checks 8 transitive bundles, 32 backend/3 client named RPC calls,
 6 critical SQL contracts; 29 deliberate mutations deny drift. Fresh prepared DB
 preflight checks body/argument/return/owner/ACL/search path/column/trigger state.
 Blocker: identified hosted ledger/bundles/signatures and supported older clients.
 Owner: backend lead/DBA/release owner.
H02 Standalone shared financial contamination — HOLD VERIFIED LOCALLY IN SOURCE/DB.
 Literal holds in both handlers and SQL creation/settlement remain effective,
 including paid replay, NULL/cross-lane denial and parallel held callbacks.
 174 authorization/57 held-verifier tests and full-row independent fingerprint
 comparisons pass. No isolated Play test-entitlement store exists.
 Blocker: hosted hold parity, historical finance adjudication, approved isolation.
 Owner: financial/security owner + backend lead.
H03 Native lifecycle/late recovery — LOCAL GAP CLOSED; artifact/device pending.
 53 lifecycle + 42 recovery + 39 independent recovery tests support dispatch,
 cancellation, late receipts, capped lookup, owner binding and conservative retry.
 Blocker: new authorized AAB, hosted/native/provider acceptance. Owner: mobile QA.
H04 SQL registration/runner safety — DATABASE VERIFIED LOCALLY.
 103 migrations/55 registered suites, real races and 18 unchanged guard tests pass.
 Guards reject unsafe targets/redirection/stale manifest before SQL.
 Blocker: actual CI execution/hosted rollout compatibility. Owner: backend QA/CI.
H05 Worker operational reliability — PARTIALLY FIXED; hosted operational issue open.
 101 worker boundary cases, 39 real worker checks and five eight-session races
 preserve leases/backoff/crash parks/cursors/refund dispatch; local hold remains.
 Blocker: job state/delivery/secrets/backlog/progress/provider latency observation.
 Owner: SRE/backend operations.
M01 Token privacy/digest uniqueness — DATABASE VERIFIED LOCALLY; hosted pending.
 Actual current projection, cross-account RLS, raw-column denial, 4,096-character
 opaque tokens, digest uniqueness and concurrent reuse denial pass.
 Blocker: deployed grants/indexes/PostgREST/old select(*) clients. Owner: DBA/security.
M02 History/access/recovery — LOCAL GAP CLOSED; artifact/hosted pending.
 Token-free history, owner-authorized destinations and restore UI tests plus
 private history/destination SQL and corrected capped recovery pass.
 Blocker: installed app navigation/restore + deployed RPCs. Owner: mobile/backend QA.
M03 Home failures/retries — SOURCE VERIFIED; AAB/device pending.
 Actual Home/resource loading/error/empty/retry/account-race tests pass unchanged.
 Blocker: device/network/a11y acceptance. Owner: mobile QA.
M04 Profile authority/loading/partial save — SOURCE VERIFIED; AAB/device pending.
 Current resource/repository/save/stat tests pass; authoritative profile name and
 partial/uncertain-save handling preserved. Blocker: hosted Auth/device journeys.
 Owner: mobile QA/backend identity owner.
M05 Question Paper/PDF deadlines/export — SOURCE VERIFIED; device/browser pending.
 Current Paper deadline/export/cancel/cleanup/session/UI tests and SQL pass;
 no Question Paper/native Notes code changed in scoped remediation or this audit.
 Blocker: actual PDF engine/picker/disk/download/online authorization acceptance.
 Owner: mobile/web QA.
M06 Admin MFA fail-closed — DATABASE/SOURCE VERIFIED LOCALLY; hosted pending.
 Missing/malformed policy denies in SQL and upload handler; AAL/admin matrices
 run unchanged. Blocker: real enrollment/gateway/Storage/browser. Owner: security.
M07 Layout/accessibility — SOURCE VERIFIED; physical acceptance pending.
 Current layout/contrast/roles/touch-bound source/JSX checks pass; no weakening.
 Blocker: 320/360dp, landscape/cutouts/200% text/TalkBack/keyboard/touch acceptance.
 Owner: mobile accessibility QA.
M08 Complete retention lifecycle — BLOCKED — OWNER/LEGAL ACTION REQUIRED.
 24 current focused ASSERT executions and independent review-only assertions
 pass. REVIEW_ONLY/NOT_APPROVED/eligible_for_deletion=0 remains non-destructive.
 Blocker: approved lifecycle/disclosures/processors/backups/legal holds/operation.
 Owner: legal/privacy/finance. Full original finding is not closed.
L01 Question Paper JWT config — SOURCE/DB VERIFIED; hosted pending.
 Explicit verify_jwt=true, actual handler/public catalog tests and manifest
 mutations pass. Blocker: deployed gateway/key/session compatibility and expiry.
 Owner: backend/security QA.
L02 Unreachable standalone v1 branch — LOCALLY VERIFIED.
 Dead fallback remains removed; legitimate explicit-production v1 and committed
 legacy/worker recovery remain, with unknown provenance denied for new settlement.
 Blocker: hosted/older provider-client combinations. Owner: billing backend QA.
L03 Payment status/copy — SOURCE VERIFIED; AAB/device pending.
 36 current Play/Razorpay state cases and verdict/navigation tests pass; uncertain
 outcomes retain order/support/restore context. Blocker: installed/provider journey.
 Owner: mobile/payment QA.
L04 Recommendations/ownership — SOURCE VERIFIED; AAB/device pending.
 Current ownership/scope/deduplication/Home-error/race tests pass. Bounded sampling
 can legitimately return no suggestions; it is not entitlement authority.
 Blocker: installed/data-scale acceptance. Owner: mobile/product QA.

7. SECURITY AND FINANCIAL REGRESSION ASSESSMENT / TEST QUALITY

Scoped change manifest independently matches ten baseline modifications and two
new regression files. Five modified application modules are the repository,
billing factory, ports, adapter and web viewer. Other changes are lifecycle/P2
test adaptation, manifest checker/mutations and the current review manifest.
All 1,874 Phase 6 final candidate entries match current bytes; no subsequent
backend/SQL/config/privacy/native/Paper change is hidden in this audit.
scoped-delta-verified.json records task-relative changed hashes;
current-diff-against-head.txt is explicitly the broader dirty-tree diff against
HEAD, not falsely presented as an exact Phase 6-only patch. Pre-Phase-6 complete
file bodies are not reconstructed from hashes; the retained old probes/raw logs
and current source establish the original trigger and correction.

Protected invariant | Current independent evidence
Standalone hold | Literal true in creator/verifier; SQL returns hold before shared mutation/delegation; real parallel held callbacks and full-row fingerprints unchanged.
Lane isolation / legacy NULL | Immutable trigger, explicit server lane, old-arity denial, NULL unknown and wrong-lane refusal; actual SQL/handler boundary checks pass. No client lane guess/backfill.
Authoritative proof | Paid list/status is not access. get_my_play_fulfillment plus server exact identity/commitment required. Independent revoked proof denies; SQL paid-without-proof denies.
Receipt consumption ordering | No finishTransaction in client recovery. Production handler/worker commitment precedes consume; duplicate disposition grants/consumes no new access; standalone holds remain ahead of settlement/consume.
Referral/wallet isolation | Financial suites and independent held full-row comparison; multi-session wallet/discount/callback races preserve one grant/reservation/eligibility behavior.
Token privacy/digest uniqueness | Explicit projection; real role denials for raw columns; fixed digest keys, long opaque receipts and cross-user replay races pass. No token appears in new event/assertion output.
Worker leases/retry fences | Real concurrency and malformed-boundary suites reject stale/expired leases, park exhausted work, preserve cursor/backoff and catalog identity.
Refund dispatch protection | Durable dispatch fence survives lease replacement; ambiguous refund reconciliation uses stable marker/readback; original compensation tests pass with provider doubles.
Owner purchase history | Private history SQL 790 successful looped assertions; foreign/anonymous/missing-identity denials, safe projection and destination tests pass.
Admin MFA | Missing/malformed policy denied; AAL1/off and AAL2/on explicit cases preserved; grants and service handler sequencing pass locally.
Paid Notes / free previews | Independent actual secureNotesService refuses paid offline and requires authoritative free-preview metadata; signing restrictions retained.
Question Paper export | Existing real-module byte/deadline/abort/blob/permission/session tests plus SQL/gateway contracts pass unchanged; actual engine/device/browser export still pending.
Retention review only | Existing and independent SQL return REVIEW_ONLY/NOT_APPROVED/zero deletion eligibility; no scheduler or destructive expiry introduced.

New tests execute actual modules rather than reimplementing lookup/viewer logic.
Transport and native mocks model caps/signals/filter/order and assert forbidden
charge/consume calls. However they replace PostgREST/RLS/provider transports;
security truth comes from the separate handler and real SQL tests, not a mock
which happens to honor an owner filter. Component fixtures emulate hook/key
contracts; real ReactDOM browser evidence is separately labelled.

The lifecycle port migration supplies explicit owners/exact/filter methods while
retaining current scenario assertions. The P2 test moves from root wrapper to
exported session and retains original owner-hiding/server-retry assertions. New
wrapper tests cover the key boundary. No existing test was edited here. Manifest
tests mutate in memory and assert drift rejection, not merely successful parsing.

Unreachable standalone post-hold settlement remains intentionally unreachable.
No synthetic successful verifier response in a client fixture is claimed as a
working isolated held-server purchase. No line/branch coverage, cryptographic
gateway, native render or exactly-once provider-delivery claim is inferred.

8. ACTUAL LOCAL TEST RESULTS, FAILURES AND RERUNS

Evidence root: docs/audit/play-production-readiness-final/phase-7-evidence/
run.py creates new per-run directories, allowlists environment variables, sets
EXPO_NO_DOTENV/CI, retains exact argv/exit/duration/raw output and propagates exit.
commands.json indexes substantive runs; broad-initial/results.json holds every
one of the 243 commands. Database child ledgers retain individual SQL/migration
commands and hashes. Counts below overlap; they must not be summed as unique tests.

Current safe broad command (no --full/build/export):
 python3 scripts/check-readiness-local.py --output .../phase-7-evidence/broad-initial
 driver exit 1; 241/243 commands pass, 229 Node files.
 Failure 1: mobile-app/scripts/closed-testing-selftest.cjs nested Node spawnSync
 EPERM. Failure 2: play-billing-tests/build-inputs.cjs same sandbox restriction.
 Both rerun unchanged with approved local process permission, exits 0. Wrapper
 closed-testing reports 30/30 suites. Final coverage 243/243 across initial and
 two permitted reruns; no full clean rerun is asserted. No source/test correction.

Fresh initial broad successes:
 - mobile tsc, admin app/node tsc, ESLint;
 - cached Deno checks of all 26 Edge index entrypoints plus PDF validator worker;
 - Deno bundle 77 passed/0 failed, including 15 Question Paper handler cases;
 - recovery 42/42, web Notes PDF 15/15, billing lifecycle 53/53;
 - final-launch 81 assertions; P2 quality 12 tests;
 - payment-state 36; Play authorization boundary 174; held verifier 57;
 - worker boundaries 101; manifest compatibility mutations 29;
 - My Purchases screen/navigation/history/restore, question paper UI/download/
   lifecycle/deadline, auth, profile/Home/ownership, sharing and admin tests;
 - five Deno payment/backlog/environment/refund/recovery commands;
 - retained-artifact validator selftest (synthetic fixtures, not an AAB build);
 - website links; heuristic secret scan: 1,956 current Git-visible files/archive
   inputs, 0 candidates. That scan ran before later audit artifacts were added.

Additional fresh runs:
 - independent recovery final: node .../independent-recovery-final.cjs, exit 0,
   39/39. Initial .../independent-recovery.cjs exit 1, 36/39. Three budget fixtures
   mistakenly matched the stored hint, so actual code correctly skipped scanning.
   Kept initial file/log unchanged; separate final probe uses a DIFFERENT hint
   and asserts page/row query thresholds. No app/existing test edit or weakened
   safety expectation. This is an audit-fixture error, not an application finding.
 - independent PDF: node .../independent-pdf.cjs, exit 0, 15/15.
 - browser initial: loopback listen EPERM, exit 1; temporary TLS files removed.
   Permitted browser attempt: 4 checks pass then timeout (exit 1). Its second
   stale-response case erroneously navigated B->B with the identical key, so it
   had not replaced the session. Preserved file/log/screenshot. Separate final
   probe actually replaces B->C: 10/10, exit 0. Real PDF remains NOT VERIFIED.
 - runner guards initial: exit 1, 18 socket-setup EPERM errors, no SQL. Permitted
   unchanged rerun: exit 0, 18/18, synthetic psql/subprocess ports.
 - node scripts/check-play-release-contracts.cjs: exit 0; 8 bundles/32 backend
   named calls; no --write, no hosted action. Real DB preflight separately passes.
 - website question-paper-catalog-selftest.mjs and question-paper-selftest.cjs:
   exit 0 each; hierarchy/navigation/security/DAL source checks, no real certificate
   ownership or installed-app handoff acceptance inferred.
 - git diff --check: exit 0.

No Deno/TypeScript/lint/application regression remained after environmental
reruns. Previous baseline numbers are confirmed from this phase's logs, not copied
as results. No statistical long-run flakiness conclusion is made from one rerun.

Intentionally excluded: hosted/staging/provider smoke scripts, AAB/APK/web release
builds/exports, real installed devices, SMTP/FCM delivery, live Auth/Storage and
production workflows. Broad DB-dependent exclusions are listed by the runner;
registered SQL/handler cases ran separately where included by run-all.sh. An
excluded historical helper is not silently counted as a broad pass.

9. INDEPENDENT DISPOSABLE DATABASE VERIFICATION

PostgreSQL {identity['version']}
Cluster root: {Path(identity['data_directory']).parent}
Socket: {identity['socket']} ; port {identity['port']}
Database: ap_ci_phase7 ; cluster system identifier {identity['system_identifier']}
listen_addresses='' (TCP disabled); inet_server_addr() NULL; private root/socket
mode 0700. Fresh random local initdb password file mode 0600, never printed or
retained in evidence. Parent environment allowlists PATH/HOME/LANG and removes
application/PG credentials/services/hostaddr redirection. psql -X/-w, no password
file fallback, bounded connect/statement/lock timeouts.

Identity verified BEFORE migrations: exact data directory, socket, port, user,
version/system identifier, disabled TCP; target database identity also captured
before support stub. Driver rechecks the same identity before every mode. The
integrated runner creates/clones disposable ap_ci_* databases only in this instance.
No hosted database, existing app database or application .env URL was used.

Initial initdb exit 0; socket start exit 1 EPERM; initial identity psql exit 2/
driver exit 1 EPERM. Same audit-owned cluster started and queried after approved
local socket permission, with identity checks unchanged. Original failures kept.
No automatic approval rejection occurred, and no hosted fallback was attempted.

Replay-permitted: support stub exit 0, all {db['migrations']} timestamped migrations
in lexical chain order exit 0, seed exit 0. Per-migration raw logs and SHA-256 in
replay-permitted/migrations.json. No failed migration skipped, edited or repaired.
Integrated-permitted: unchanged supabase/tests/run-all.sh exit 0, ALL SUITES PASSED.
It independently replays the full chain into its own fresh local synthetic DB.
Registered SQL: 7 prepared + 48 direct = {db['registered_sql_suites']} current suites.

Focused original suites ran unchanged. Eleven new audit-only instrumented copies
retain every ASSERT and increment a temporary counter AFTER success, with
plpgsql.check_asserts=on and rollback. Actual successful executions:
'''
for name,count in sorted(db['assertion_executions'].items()):text+=f' {name}: {count}\n'
text+=f''' TOTAL: {db['assertions_total']:,}; separate older framework: {db['older_suites']}
 suites, {db['older_framework_passes']} PASS/0 FAIL. Loop executions are not unique
 vulnerability classes. Instrumented copies do not replace unchanged original runs.

Additional independent-database.sql runs on pristine replay with synthetic data
and transaction rollback: exact authenticated projection, omitted order, missing/
foreign/account-switch denial, paid-without-proof refusal, private token/settlement
ACLs, 1,257 identical-time orders at limits 1/17/127/200, financial hold/cross-lane
no-change fingerprint and review-only retention. Exit 0; 5,053 successful checks,
of which 5,028 are repeated per-row duplicate checks. Two initial environment
ASSERT preconditions are additional to that explicit counter. This proves real
PostgreSQL ordering/RLS/projection behavior, not HTTP/PostgREST row caps.

Fresh actual-session concurrency/integration outcomes:
 - Eight parallel Play settlers: one new payment/grant; retries idempotent;
   cross-account receipt reuse denied; duplicate charge grants no extra access.
 - Opaque 4,096-character tokens/durable void deduplication; injected entitlement
   persistence failure rolls back payment/order, same-token retry commits once.
 - Eight mixed-lane paid replays and eight held callbacks: wrong lane denied;
   no standalone shared payment/entitlement/wallet effect.
 - 39 worker checks; five races with eight sessions each: payment/catalog/void
   cursor/compensation claims and compensation prepare/dispatch. Expired/stale
   leases, exhausted crashes, failed-page cursor and enduring refund fence pass.
 - Concurrent product/admin revision, wallet/discount, provider-order creation,
   Razorpay webhook/client and Play settlement checks pass without observed deadlock.
 - Actual local handler/SQL/HMAC integration, refund rollback/revocation and
   isolated non-Play tests pass with Auth/Storage/provider doubles; webhook
   harness reports 25 checks. Modeled backlog timing is not observed throughput.

Real DB policies/grants/indexes/locks/transactions were exercised. Auth/Storage/
cron/Vault/pg_net are local stubs; cron schedule support is a no-op. No scheduler
setup/activation, real provider call, financial record deletion or hosted mutation.
database-summary.json and integrated-permitted/all-suites.log contain current
counts and outcomes, including all warnings and exits.

10. BROWSER AND POSTGREST LIMITATIONS

PostgREST HTTP pagination semantics/configured max_rows: NOT VERIFIED.
No PostgREST binary or known safe isolated API environment found. Local Docker
image discovery via explicit /var/run/docker.sock was permission denied; no
unknown container/remote daemon was used or elevated, no hosted API substituted.
Synthetic caps and real PostgreSQL keyset SQL are complementary but cannot prove
PostgREST serialization, ordering/collation exposure, max_rows=1/1000 behavior,
Content-Range, singular response errors, JWT/RLS gateway or actual abort handling.

Browser component integration: 10 actual ReactDOM checks passed with synthetic
navigation/Auth/signing/share ports. Component-state: 15 new plus 15 existing pass.
PDF rendering: attempted, unavailable in retained plugin-less headless shell.
Current full Expo Web navigation/application bundle, installed browsers, actual
signed-note PDFs/expiry, share invocation, private Storage and export are NOT
VERIFIED. Blank local synthetic PDF display is not reported as a new product
defect; this browser environment lacks the renderer needed to decide it.

Physical/native/device acceptance, Play/Razorpay provider acceptance, real CI,
supported older binaries and hosted operational latency remain NOT VERIFIED.
Source-inferred earlier risks (startup native waits, referral overlap, large Paper
lists, iframe error observability, filesystem/permission waits, iOS export cleanup,
large-font/TalkBack layout and hosted ingress limits) remain review/acceptance
targets. No severity or visual reproduction is invented for them.

11. NEWLY REPRODUCED DEFECTS

No additional application/security/financial defect independently reproduced.
Original PA-01 Medium and PA-02 Low triggers are corrected in this candidate at
the tested local boundaries. They are not called fully production-accepted.
The newly retained failures are sandbox restrictions, two audit-fixture mistakes
(budget hint binding; browser same-key replacement) and PDF renderer unavailability,
not demonstrated application vulnerabilities. No application fix performed.

Any later reproduced defect must receive severity, root cause, exact reproduction,
impact and recommended correction in a new evidence record, without rewriting
this report's historical outcomes. No absence-of-all-defects claim is made.

12. RETAINED AAB VERSUS CURRENT CANDIDATE / RELEASE PLANNING

Retained AAB: {aab['artifact']}
Fresh SHA-256: {aab['artifact_sha256']}
Associated source manifest: {aab['recorded_source_manifest']}
Associated source manifest SHA-256: {aab['recorded_source_manifest_sha256']}
Recorded source capture: {aab['recorded_source_capture']}
Recorded version 1.2.3 / versionCode 17, package in.medveda.app, standalone testing
profile and OTA disabled. The version/package/native/signature inspection is
retained Phase 5 artifact evidence; this phase freshly hashes artifact and source
comparison, and does not pretend to rebuild/decompile/revalidate all native bits.

Against the 316-path artifact-associated manifest:
 {len(aab['changed'])} changed, {len(aab['unchanged'])} unchanged, {len(aab['missing'])} missing;
 {len(aab['new_runtime'])} current runtime files absent from the old manifest.
Exact paths and before/current hashes: aab-source-comparison.json. The five scoped
production modules differ from the artifact revision, in addition to earlier
H03/M02/Home/profile/Paper/a11y/copy/recommendation fixes. An unchanged old checksum
cannot contain these new revisions. Source association is not full byte-level
decompilation proving every old bundled JavaScript branch.

Reviewed package/lockfiles (mobile/admin/tooling, Deno lock), app.json,
app.config.js, eas.json, .easignore, native IAP preinstall hook/config and release
contracts. Current app/package version remains 1.2.3. Expo 57, React 19.2.3,
React Native 0.86.3 and expo-iap 3.4.4 remain pinned as currently resolved inputs;
lock hashes are in candidate manifest. No dependency update/advisory network
refresh occurred; no current vulnerability clearance is inferred.

EAS appVersionSource=remote. play-billing-testing is store AAB, preview environment,
remote credentials, autoIncrement=false, exact standalone metadata/runtime and
OTA disabled. Production/internal-testing choose Razorpay, staging disables
payments, and isolated non-Play/live-test profiles remain separate. There is no
reviewed production-Play profile. Default IAP autolinking is excluded; cloud-only
EAS preinstall includes it for the approved testing profile. That mutating hook
was only fixture-tested, never run on this workspace. Screenshot distribution is
not an approved production payment profile.

Environment contract: EXPO_PUBLIC_SUPABASE_URL/ANON_KEY are public bundled config;
MEDVEDA_PAYMENT_PROVIDER/BUILD_TARGET/DISTRIBUTION and profile select build policy;
server independently enforces sales/tester/lane gates. Service-role/provider/
scheduler secrets must remain server-side. GOOGLE_SERVICES_JSON is a build-file
contract, not copied credentials. Optional OTA public certificate logic and
separate runtime values are preserved; actual future signer/remote versionCode/
Console credentials are not verified. No secret contents were read into the report.

Required future delivery surface (planning only):
 - NEW ANDROID AAB: PA-01 shared repository/core/ports/adapter, H03/M02 and earlier
   mobile/Home/profile/Paper/layout/payment/recommendation changes. Old standalone
   AAB cannot receive these via OTA. Distribution, fresh versionCode/signature
   and exact approved candidate must be separately authorized before building.
 - NEW WEB BUNDLE: PA-02 web viewer and applicable shared web/client changes.
   Browser harness transpilation is only an audit fixture, not a release bundle.
 - HOSTED DATABASE MIGRATIONS: PA-01/PA-02 add none. Earlier candidate includes
   nine untracked migrations (private history, private tokens, token digests,
   lane isolation, worker fences, test analytics isolation, content destinations,
   retention review-only and admin fail-closed). Do not assume all nine are
   currently missing: compare today's authorized hosted ledger/definitions first.
 - EDGE DEPLOYMENT: PA-01/PA-02 add none. Earlier affected reviewed transitive
   bundles: create-play-order, create-standalone-play-order, verify-play-purchase,
   verify-standalone-play-purchase, play-payment-worker, sync-play-catalog,
   razorpay-compensation-worker, question-paper-access. Compare deployed hashes
   and exact JWT policies before planning coordinated rollout.
 - CONFIGURATION/SCHEDULERS: no PA-01/PA-02 change. Earlier JWT/worker/Vault/header/
   distribution/OTA/sales/minimum-client contracts require read-only parity then
   separately authorized operations/acceptance. Source files are not activation
   evidence; H05 remains open. Hold and closed-sales boundaries stay effective.

No build/version increment/signing change/final source freeze/release approval.

13. UPDATED RELEASE GATES G01–G24

Each entry: status; actual evidence; remaining blocker and required next action;
responsible role; dependencies; acceptance environment. A role is not a named
person's accepted assignment. No hosted/provider/device gate is promoted by mocks.

G01 Source/remediation/freeze — LOCAL REMEDIATION VERIFIED; FREEZE PENDING.
 Evidence: independent 39/15 + browser DOM 10; current candidate hash in section 2.
 Blocker/action: owner must authorize exact source freeze/platform scope and
 preserve manifest; reverification after changes. Owner: engineering/release lead.
 Dependencies: this report, PA-01/PA-02 scope. Acceptance: LOCAL + OWNER.
G02 Local SQL integrity — PASS for this snapshot.
 Evidence: fresh 103/55/1,022, independent owner/projection/hold/keyset SQL and races.
 Blocker/action: no open local SQL failure; rerun affected checks after source drift.
 Owner: DBA/backend QA. Dependencies: G01 candidate identity. Acceptance: LOCAL DB.
G03 Local source/regression — PASS ACROSS RUNS within stated boundaries.
 Evidence: 243 commands across 241 initial passes + 2 unchanged permitted reruns;
 tsc/lint/Deno/recovery/lifecycle/manifest/state/admin/Paper/worker pass.
 Blocker/action: preserve environmental errors; no local failure left, integration
 limits remain separate. Owner: release QA. Dependencies: G01. Acceptance: LOCAL.
G04 Hosted migration ledger — NOT VERIFIED.
 Evidence: local 103-chain hashes only. Blocker/action: authorized identified
 read-only ledger capture; calculate true missing/drift, no migration execution.
 Owner: backend owner/DBA. Dependencies: G01, scoped read-only authorization.
 Acceptance: HOSTED READ-ONLY.
G05 Hosted schema/RPC/grants — NOT VERIFIED.
 Evidence: local exact preflight/RLS/ACL/projection passes. Blocker/action: compare
 installed bodies/args/returns/owners/ACL/search paths/triggers/indexes/RLS, plus
 owner-bound PostgREST caps/projection compatibility under separate safe scope.
 Owner: DBA/security. Dependencies: G04/G12. Acceptance: HOSTED + POSTGREST.
G06 Hosted Edge parity — NOT VERIFIED.
 Evidence: 8 local guarded bundle hashes/JWT policies. Blocker/action: capture
 deployed transitive revisions/config, reconcile exact candidate, plan coordination.
 Owner: backend operations. Dependencies: G04/G05. Acceptance: HOSTED READ-ONLY.
G07 JWT/MFA/Auth/Storage — NOT VERIFIED hosted.
 Evidence: actual local handler/DB matrices; paid-note/preview policy probes.
 Blocker/action: real gateway key/session/enrollment/AAL/missing-policy/private
 Storage/URL expiry acceptance after metadata parity. No permission relaxation.
 Owner: security/backend QA. Dependencies: G05/G06; enrolled authorized accounts.
 Acceptance: HOSTED + BROWSER/DEVICE controlled acceptance.
G08 Schedulers/health — PARTIALLY FIXED SOURCE; HOSTED NOT VERIFIED.
 Evidence: 101 boundaries + 39 worker checks/five real races; local config contracts.
 Blocker/action: inspect intended jobs/redacted secret agreement and observe
 cron->pg_net->Edge outcomes/backlog/lease/park/cursor/latency for agreed period;
 activation requires separate authority. Owner: SRE/backend ops.
 Dependencies: G05-G07/G09. Acceptance: HOSTED OPERATIONAL + PROVIDER.
G09 Provider configuration — NOT VERIFIED.
 Evidence: local validation/provider doubles only. Blocker/action: authorized
 Publisher app scope/product/BUY/IN/INR readiness; Razorpay modes/webhook settings.
 Owner: provider account owner. Dependencies: identified accounts/inspection scope.
 Acceptance: PROVIDER (separate phase).
G10 Historical finance — BLOCKED, OWNER ACTION REQUIRED.
 Evidence: local isolation/legacy-unknown controls only; no hosted finance inspected.
 Blocker/action: redacted provider/order provenance and individual contradictions,
 refund/referral/wallet/first-purchase treatment; never guessed NULL-lane backfill.
 Owner: finance + DBA. Dependencies: separately authorized financial review.
 Acceptance: HOSTED + PROVIDER + FINANCIAL OWNER.
G11 Retention lifecycle — BLOCKED, OWNER/LEGAL ACTION REQUIRED.
 Evidence: 24 original focused ASSERTs + independent REVIEW_ONLY/zero deletion.
 Blocker/action: approved classes/durations/holds/disclosures/processors/backups
 and tested operation. Owner: privacy/legal/finance. Dependencies: policy inventory,
 G10 where relevant. Acceptance: OWNER/LEGAL + HOSTED OPERATIONAL.
G12 Supported older clients — NOT VERIFIED.
 Evidence: local denied legacy arities/current safe projections/history/proofs.
 Blocker/action: name supported installed binaries, test actual old select(*)/
 lane/restore/history compatibility; decide minimum-update/support policy.
 Owner: product/release/backend QA. Dependencies: G04-G07, owner version policy.
 Acceptance: HOSTED + DEVICE/OLDER BINARY.
G13 Standalone financial hold — PASS LOCAL; HOSTED PENDING, MUST REMAIN ON.
 Evidence: literal/SQL hold, unchanged financial fingerprints, parallel denials.
 Blocker/action: verify deployed source + SQL hold parity; any future isolated
 entitlement design requires separate review. Owner: finance/security/backend.
 Dependencies: G05/G06/G10. Acceptance: LOCAL + HOSTED; no bypass acceptance.
G14 Sales authorization — BLOCKED, OWNER ACTION REQUIRED.
 Evidence: no sales enabled; standalone hold preserved. Blocker/action: explicit
 signed authorization against distribution/server policy after mandatory gates.
 Owner: product/financial release owner. Dependencies: all financial/security/
 provider gates. Acceptance: OWNER + HOSTED POLICY.
G15 Intended distribution/build policy — NOT APPROVED for future production.
 Evidence: testing AAB policy and Razorpay/default/disabled staging reviewed.
 Blocker/action: choose supported distribution/provider/OTA/runtime policy and
 effective environment. Owner: release owner. Dependencies: G01/G12-G14.
 Acceptance: LOCAL CONFIG + OWNER/PROVIDER policy.
G16 Final AAB — NOT VERIFIED / NOT BUILT.
 Evidence: retained versionCode17 differs at 44 source paths + 4 new runtime files.
 Blocker/action: separately authorize new build from frozen locks/source/effective
 config, retain checksum/native validation. Owner: Android release engineer.
 Dependencies: G01/G03/G15/G17-G18 decisions. Acceptance: LOCAL ARTIFACT + EAS.
G17 Upload/app signing — NOT VERIFIED for candidate.
 Evidence: prior local old-artifact fingerprint only. Blocker/action: securely
 compare registered upload certificate with final artifact; document app signer.
 Owner: Play Console owner. Dependencies: secure Console inspection/G16 artifact.
 Acceptance: PROVIDER CONSOLE + ARTIFACT.
G18 versionCode availability — NOT VERIFIED.
 Evidence: old artifact recorded 17, source app version unchanged 1.2.3/remote EAS.
 Blocker/action: verify Console track precedence and remote EAS code, choose fresh
 code only with build authority. Owner: release/Console owner.
 Dependencies: G15/G16 plan. Acceptance: PROVIDER CONSOLE + EAS.
G19 Physical Android/accessibility — NOT VERIFIED.
 Evidence: source/JSX regressions only; no installed final artifact.
 Blocker/action: final-checksum device matrix, SDK/16KB/PDF/Billing, process death/
 offline/resume/account/large text/TalkBack/back/keyboard. Owner: mobile QA.
 Dependencies: G16-G18/hosted readiness. Acceptance: DEVICE.
G20 Play licensed purchase — NOT VERIFIED.
 Evidence: synthetic factory/provider and real SQL only, hold effective.
 Blocker/action: separately approved hold-preserving isolated test facility and
 track/license/account/device journey incl decline/pending/late/duplicate/restore.
 Owner: billing QA/Google account owner. Dependencies: G07-G09/G13/G16-G19.
 Acceptance: PROVIDER + DEVICE + HOSTED; do not force shared settlement past hold.
G21 Razorpay acceptance — NOT VERIFIED.
 Evidence: local provider doubles/HMAC/SQL recovery only.
 Blocker/action: approved distribution/mode/UPI/callback/webhook/response-loss/
 owner/amount/entitlement journey. Owner: payment QA/provider owner.
 Dependencies: G07-G09/G14/G19 + test authorization. Acceptance: PROVIDER + DEVICE.
G22 Refund/void/recovery operations — NOT VERIFIED externally.
 Evidence: real SQL revocation/worker fences and synthetic provider retries pass.
 Blocker/action: approved authoritative provider reversal/replay/reconciliation,
 accounting once, scheduler recovery and measured latency. Owner: finance/QA/SRE.
 Dependencies: G08/G20/G21. Acceptance: PROVIDER + HOSTED + DEVICE as applicable.
G23 Store/privacy/operations/web — NOT VERIFIED.
 Evidence: local legal/link/config/source checks; browser component DOM 10 only.
 Blocker/action: listing/Data safety/privacy/deletion/app access/App Links/delivery/
 monitoring/support/rollback, supported browser actual Notes/Paper PDF/export and
 full navigation. Owner: product/privacy/release/web QA.
 Dependencies: G10-G12/G17-G22 + supported-web decision. Acceptance: OWNER + CONSOLE
 + HOSTED + BROWSER/DEVICE.
G24 Final production approval — BLOCKED, NO-GO.
 Evidence: numerous mandatory external gates remain unverified; no owner sign-off.
 Blocker/action: authorized owner approval against exact artifact/deployment/source
 and complete mandatory evidence. Owner: authorized release owner.
 Dependencies: ALL mandatory G01-G23. Acceptance: OWNER after all environments.

14. HOSTED VERIFICATION PREREQUISITES / NEXT READ-ONLY SCOPE

Proceed only after separate explicit authorization identifying the intended
project/environment, read-only account/tool, permitted metadata and redaction.
This report does not authorize any hosted connection. Retain candidate hash and
current local manifest as comparison inputs; name accountable reviewers and the
supported client/browser/distribution policy. Source is ready for that review;
missing production approvals do not prevent collecting read-only parity evidence.

Next hosted read-only capture should be narrowly scoped to:
 1. Verify project identity/time; transaction read-only where applicable; migration
    ledger and exact installed schema/RPC signatures/named args/returns/definitions/
    owners/ACLs/search paths/constraints/triggers/RLS/column grants/digest indexes.
    Compare to reviewed 103-chain and critical manifest, identify actual drift.
 2. Capture deployed Edge revisions/transitive bundle hashes and verify_jwt config
    for the eight affected bundles, plus relevant Auth/gateway/MFA policy metadata
    and private Storage policy/bucket metadata. Never print token/key/secret values.
 3. Inspect intended Play catalog/consume/reconcile/voids, compensation and UCB
    scheduler metadata, active flags/schedules/endpoints/phase, redacted header
    presence and secret-match booleans, existing delivery/request IDs/metrics,
    queue/backoff/lease/park/cursor/backlog state. Do not activate or invoke jobs.
 4. Under specifically authorized safe owner/API test scope, inspect PostgREST
    configured max_rows and exact/filter/keyset GET semantics with explicit
    token-free projections and existing synthetic accounts. Keep capped short
    pages distinct from exhaustion, verify role boundaries and singular results.
    Do not manufacture hosted financial fixtures during a read-only phase.
 5. Separate observations from dated deployment archives. Record only actual
    current missing versions/bundle/config drift and propose coordinated rollout;
    never replay a migration archive or run creator/settler/worker/cron RPCs.

Do not invoke signing/payment/provider functions to stand in for read-only schema
inspection: they can mutate rate limits/logs/queues or call providers. Real Auth/
Storage/browser acceptance, provider permissions/transactions/refunds, historical
financial review, supported old binaries and operational observation belong to
separately authorized follow-up scopes. Future controlled browser acceptance
must use a browser with an actual PDF renderer and the current application journey.

15. SOURCE PRESERVATION EVIDENCE

preservation-final.json independently rehashes all {len(baseline['files']):,} original files:
unchanged {len(baseline['files']):,}, changed 0, missing 0. HEAD unchanged. Every original
working-tree status entry remains; only audit-owned additions are present.
phase6-final-manifest-comparison.json: 1,874 prior final candidate hashes compared,
differences 0. Baseline old reports/evidence, current review manifest, source,
existing tests, migrations, CI, locks/configs and prior changes are all preserved.
Retained AAB checksum matches prior evidence. No Git mutation or destructive clean.

Only new phase-7-evidence/ files and this report were created in repository scope.
Initial probes/logs remain; final corrected probes have distinct filenames.
Candidate manifest is new, not a rewrite of any historical/current manifest.
git-before.txt/git-after.txt retain status. evidence-sha256.json inventories final
audit payloads; report hash and inventory hash are separately in completion.json.
No raw credentials/provider token/account secret is included in report/evidence.

16. DISPOSABLE INFRASTRUCTURE CLEANUP

PostgreSQL cleanup: identity/inventory/pg_ctl fast stop exit 0. Removed only this
audit's database cluster data, random password, socket/server log and empty root.
cleanup-final/cleanup.json + environment-removed.json confirm stopped and absent.
Other local services/databases/infrastructure not changed.

Each browser attempt closes its loopback HTTPS server/context/browser and removes
its newly created /tmp TLS certificate/private key directory, including failed
attempts. Browser cleanup.json files retain this evidence. These ephemeral test
TLS files are unrelated to application release signing, which was untouched.
No retained Chromium/Playwright/source artifact removed or modified.
No audit-owned database, credential, listener or browser remains active.

17. FINAL LOCAL ENGINEERING READINESS VERDICT

LOCAL ENGINEERING VERIFICATION: CONDITIONAL

PA-01 and PA-02 source/session corrections independently verified. H03/M02 local
recovery gaps closed for this exact bounded implementation. Current source is
ready for separately authorized hosted read-only parity review. No newly
reproduced application defect blocks that review.

Conditions/open boundaries: actual PostgREST max_rows/HTTP behavior, supported
browser PDF rendering/full-app navigation and signed-link expiry, physical
native/provider acceptance, old clients and owner-authorized source freeze. Local
G02/G03 passes and browser DOM checks cannot substitute for these. No final
release-candidate freeze or release authorization is granted by this report.

18. FINAL PRODUCTION VERDICT

PRODUCTION RELEASE: NO-GO

Hosted parity, gateway/security/storage, H05 operations, provider configuration/
acceptance, historical finance, approved retention, supported client policy,
intended distribution, final AAB/web bundle, signing/versionCode, physical/browser
acceptance, store/privacy/operations and authorized owner's exact-candidate
approval remain mandatory. Standalone financial hold remains effective and
mandatory. No build/deployment/hosted mutation/provider call/purchase/refund/
scheduler activation/financial deletion or reclassification/version/signing
change occurred. This audit closes only the explicitly evidenced local gates.
'''
TARGET.write_text(text)
print(str(TARGET));print('Report bytes',TARGET.stat().st_size)
