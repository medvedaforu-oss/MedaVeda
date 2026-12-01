from pathlib import Path
from hosted_readonly import OUT,utc
import json

BASE=OUT.parent
def load(name):return json.loads((OUT/name).read_text())
migrations=load('migration-parity-matrix.json');edge=load('edge-function-parity-matrix.json')
gates=load('release-gates-g01-g24.json')['gates']
missing=[r for r in migrations['rows'] if r['classification']=='Missing']
edge_lines=[]
for row in edge['functions']:
    meta=row['hosted_metadata'];stamp=__import__('datetime').datetime.fromtimestamp(meta['updated_at']/1000,__import__('datetime').timezone.utc).isoformat()
    edge_lines.append(f"{row['function']} | revision {meta['version']} | {stamp} | JWT {str(meta['verify_jwt']).lower()} | DRIFT\n  Local bundle SHA-256: {row['local_bundle_sha256']}\n  Downloaded complete archive SHA-256: {row['hosted_archive_sha256']}")
text=f'''MEDVEDA — PHASE 8: HOSTED SUPABASE READ-ONLY PARITY AND DEPLOYMENT READINESS AUDIT
Report generated UTC: {utc()}
Repository: /home/ganeshp8545/AyurPulse
Authorized hosted project: MedVeda / xbvenkfmesugrbjuufyw / PRODUCTION
HOSTED PARITY: DRIFT
CONTROLLED DEPLOYMENT READINESS: BLOCKED
PRODUCTION RELEASE: NO-GO

1. EXECUTIVE SUMMARY

Current production metadata and downloaded source do not match the independently
verified Phase 7 candidate. This is fresh owner-authorized hosted evidence, not a
conclusion inferred from the November 24/26 archives.

Confirmed material observations:
 - Hosted ledger: 94 entries versus 103 local migrations. Exactly nine versions
   are absent; no hosted-only versions. Every local migration hash matches Phase
   7 replay and the current release-contract manifest.
 - Current hosted public-function contracts versus retained verified local
   catalog: 159 match after CRLF normalization, ten differ, eight are absent.
   Six of 35 current manifest caller occurrences target missing signatures; six
   others target changed bodies. No payment/worker RPC was executed.
 - All eight requested Edge bundles have actual source drift. All eight gateway
   verify_jwt flags match. A matching name, timestamp or flag is not source parity.
 - Both deployed standalone handlers lack the literal financial hold. Installed
   lane-less creator/settler implementations remain service-callable and lead to
   shared financial logic; there is no hosted play_order_lane column/guard.
 - The hosted production verifier lacks the current independent commitment proof
   before consume and checks duplicate disposition after its consume path.
 - Authenticated SELECT still includes orders.purchase_token,
   orders.external_transaction_token and payments.purchase_token. Owner/admin RLS
   remains, but it does not provide the intended column privacy. No customer token
   or individual customer financial row was selected.
 - Hosted new_orders_enabled=true at both security-switch observations. This
   audit did not enable sales. The desired closed-sales boundary is NOT currently
   established by that setting; a separate authorized containment action is needed.
 - Admin require_mfa=false; SQL policy reader and deployed PDF-upload handler
   retain missing-policy fail-open behavior. Explicit MFA-off is distinguished
   from the missing-policy defect; no session/enrollment acceptance was performed.
 - Four Play schedules are inactive. Compensation is active/enabled. Catalog has
   two failed entries last updated October 27; recovery cursor last updated
   October 15. Empty payment queues and HTTP 200/processed=0 are not reconciliation
   acceptance. Safe Vault secret agreement was permission-denied, not bypassed.

The Edge secret-name inventory does not include PLAY_STANDALONE_TEST_ENABLED or
PLAY_STANDALONE_TEST_USER_IDS. This mitigates the standalone path under its
documented environment gate, but is not the independent source/SQL hold required
by Phase 7. It does not restore production verifier lane/proof controls. No live
exploit, purchase, financial contamination or historical provenance is claimed.

No hosted changes or application fixes were made. All 1,939 Phase 7 candidate
entries match. No source freeze, rollout, activation, build or release approval
is implied. G04-G08/G12-G14 are materially blocked by observed hosted drift;
provider, historical finance, retention, artifact, browser/device and owner gates
remain separate. The proposal below cannot be executed under Phase 8 authority.

2. AUTHORIZED ENVIRONMENT AND INSPECTION SCOPE

The user explicitly identified MedVeda, project xbvenkfmesugrbjuufyw, PRODUCTION,
and authorized existing CLI-account/Management API/read-only PostgreSQL/Dashboard
inspection. Authorization arrived after local preparation and before credential
use or any hosted request. authorization.json records scope and exclusions.

User authorization expressly excluded PostgREST synthetic-session GET checks and
individual customer financial records. Also excluded: hosted writes/migrations/
deployments/function invocations/scheduler changes/provider calls/payments/refunds/
credential changes/hold removal/sales enablement. All exclusions were preserved.

Access actually used:
 - Existing CLI-account credential held in process memory for Management API GET
   profile/project/config/source/name metadata. No credential value, profile email,
   key, JWT or connection string is printed or retained. Profile identity is
   fingerprinted in permitted-account-identity.json. No new account/session/token.
 - Exact-project GET returned id xbvenkfmesugrbjuufyw, name MedVeda,
   ACTIVE_HEALTHY, region ap-northeast-2, creation 2026-07-16T12:02:48.489171Z.
   The target was taken from owner authorization, not cached CLI linkage.
 - Supabase CLI executable was not on PATH; no installation was attempted.
   Authorized Management API was sufficient. No Dashboard or direct psql login
   was needed. Existing .pgpass contents and cached pooler URL were not used.
 - Dedicated /v1/projects/xbvenkfmesugrbjuufyw/database/query/read-only endpoint.
   Identity preflight: current/session user supabase_read_only_user, database
   postgres, PostgreSQL 17.6, transaction_read_only=on, rolsuper=false,
   rolcreaterole=false, rolcreatedb=false, rolbypassrls=true.
 - BYPASSRLS is explicitly recorded: this account cannot establish ordinary-user
   RLS acceptance. Queries were fixed metadata SELECTs or authorized operational
   aggregates, inside BEGIN READ ONLY with short statement/lock timeouts and
   ROLLBACK. No customer financial identifiers, receipts, amounts or balances were
   returned. Cursor lease time/window metadata was operational, without page token.

Authenticated GET 200 and read-only SQL 201 establish the account's exercised
read permissions, not an organizational Owner role or complete token-scope audit.
No permissions were expanded. The Vault decrypt permission denials were retained.
Management SQL uses HTTP POST as a read protocol, never a mutating SQL endpoint.

Hosted observations span 2026-11-27T16:37:06Z through 16:54:40Z. Source downloads
and individual catalog/aggregate captures are timestamped separately. Final
observations still show 94 migrations, sales=true, MFA=false, read_only=on.
Initial/final Edge inventory metadata is unchanged. This is a bracketed review,
not an atomic multi-service snapshot; the active compensation schedule naturally
continues independently of this audit. No audit action triggered it.

3. EXACT LOCAL CANDIDATE IDENTITY

HEAD: dbae295073f6e62a8e4fc3d50e3e8983d34a4bc6.
HEAD alone does not identify the candidate: extensive existing tracked/untracked
remediation is preserved.

Phase 7 candidate: phase-7-evidence/candidate-source-manifest.json
Expected and actual SHA-256:
 d96f8cd08f2117f872f5c1d3c91d5b443f449803d0e2fc080ad516be39b907e8
Captured by Phase 7: 2026-11-27T16:15:38.824670+00:00.
Fresh comparison: 1,939 MATCH, zero DRIFT, zero MISSING; HEAD matches.
This is a review snapshot, NOT an owner-authorized source freeze. The new hosted
authorization did not approve a freeze or any source change.

Release-contract manifest: play-remediation-manifest.json
SHA-256: f3d8d984c0b635d4d8a00513595cb92ceca3bb78cfcce727fe80d77588ca3f8a
Status remains LOCAL_REVIEW_ONLY; it was not regenerated. Fresh non-writing
checker exit 0: eight dependency bundles/JWT policies and 32 exact named backend
RPC call occurrences. It does not execute SQL. Three client RPC occurrences are
also retained in the manifest/caller matrix. Historical sql_execution_verified
metadata was not rewritten to imply fresh Phase 8 execution.

Read the three requested reports and associated manifests/replay/preflight/
catalog/artifact evidence, concentrating on security, financial invariants,
deployment prerequisites, source deltas and G01-G24. Their hashes are in
reviewed-evidence-hashes.json; prior findings were comparison inputs, not current
hosted facts. Phase 7's fresh 103-migration/55-suite SQL and broader regressions
are inherited only for the unchanged source; they were not rerun in Phase 8.

The retained Phase 5 local PostgreSQL catalog provides 177 public functions,
70 relations, 201 indexes and 67 policies. Phases 6/7 changed no backend SQL and
all 103 backing migration hashes match; it is therefore useful local contract
evidence, explicitly labelled as retained local evidence, not a new local replay.
Its dumps do not include every column/default/constraint/trigger; exhaustive
equality of unrelated objects in those classes remains NOT VERIFIED. Hosted
metadata for all of those classes was nevertheless captured, and critical
contracts were compared to exact current migration/preflight source.

Applicable mobile-app/AGENTS.md was read. No mobile code was written, so its
before-code Expo-doc requirement was not triggered. No subagents were used.

4. HOSTED MIGRATION COMPARISON

hosted-ledger.json captures all 94 versions/names and statement counts/digests,
without retaining potentially sensitive migration statements. The local chain
has 103 verified files, all source/replay/manifest hashes matching.

Exact missing versions, in the locally verified order:
'''
for r in missing:text+=f" {Path(r['file']).name}\n  SHA-256 {r['sha256']}\n"
text+='''
No hosted-only version was found. All 103 local rows, exact hashes, ledger data
and classifications are in migration-parity-matrix.json. Classification totals:
 - Present and consistent: zero whole-migration implementations certified.
 - Present but definition drift detected: zero historical-ledger tampering claims.
 - Ledger present, implementation verification unavailable: 94.
 - Missing: nine.
 - Hosted-only migration: zero.
 - Unknown/conflicting evidence: zero additional ledger rows; scope limitations
   are recorded per row rather than invented migration states.

This conservative ledger classification does not mean no implementation was
inspected. Current object-level implementation comparisons are extensive below.
For 83 of the 94 present migrations, local statement serialization also matches
the stored statement-payload MD5 under an explicitly recorded whitespace/final-
semicolon serialization. This supplements, but does not replace, effective
definition verification. MD5 is a ledger comparison aid, not release provenance;
local source identity is SHA-256. The other 11 payload serializations were not
proved equivalent and are not labelled corrupt. Superseding missing migrations
explain current contract drift; that alone is not evidence older ledger entries
were altered. No history repair, replay or migration application occurred.

Critical added/replaced effects are actually absent or stale: private history
and destination RPCs absent; token column revocations absent; token digest/hash
indexes absent; lane column/constraint/trigger and seven-argument settlement
absent; worker retry functions stale; explicit-test analytics exclusion stale;
review-only retention tables/RPCs absent; admin fail-closed replacements absent.

5. SCHEMA AND RPC PARITY MATRIX

Primary evidence: hosted-functions/relations/columns/constraints/indexes/triggers/
policies/schema-acls.json; schema-rpc-parity-matrix-normalized.json;
caller-rpc-contract-matrix.json; current hashed migrations and Phase 7 preflight.

Contract | Hosted observation | Result / current-caller implication
orders.play_order_lane | Column absent; guard/check/trigger absent | DRIFT; current Edge projections/creators/verifiers cannot work against this schema.
create_play_order(uuid,text,text) | Missing | Current two Edge creators' named p_order_lane call cannot resolve.
settle_play_purchase(uuid,text,text,text,text,timestamptz,text) | Missing | Current two verifiers' explicit-lane settlement cannot resolve.
create_play_order(uuid,text) | Present, service EXECUTE, real creation body | DRIFT; expected denial wrapper is not installed.
settle_play_purchase(uuid,text,text,text,text,timestamptz) | Present, service EXECUTE, shared settlement body | DRIFT; expected denial wrapper is not installed.
settle_play_purchase_lane_internal(...) | Absent | Guarded private delegation/ACL contract absent.
get_my_purchase_history(text) | Missing | Current and artifact-associated v17 history source cannot call required private API.
get_my_purchase_destinations(text) | Missing | Current Open-content navigation cannot obtain required owner-authorized routes.
get_my_play_fulfillment(text) | Installed contract matches local | Preserves existing proof API at metadata level; no HTTP/device acceptance inferred.
play_entitlement_committed / play_duplicate_recorded | Installed contracts available | Deployed old verifiers do not apply current proof/duplicate ordering.
claim_play_payment_jobs / claim_play_price_sync / requeue_stale_play_price_sync / retry_play_price_sync | Old bodies | Crash exhaustion/candidate identity/stale retry contracts not current.
finish_razorpay_compensation(text,uuid,text) | Old body, same arity | Current lease/finalization semantics absent despite syntactic RPC compatibility.
get_admin_analytics(text) | Old body counts paid shared orders without explicit test-lane exclusion | Isolation parity fails; no historical classification is inferred.
financial_retention_* / record_financial_retention_review | Two tables and two review RPCs absent | No hosted candidate review-only inventory contract.
admin_mfa_required / am_i_admin | Old definitions, search_path=public | Missing singleton policy coalesces to false; expected fail-closed body/search path differs.

Function comparisons: 157 exact definition-byte matches; two additional matches
after CRLF normalization (normalize_phone and sync_profile_phone_normalized).
Those two line-ending differences are not new functional defects. Ten substantive
function definitions differ and eight expected functions are absent. All names,
types, argument names/defaults, returns, owner, EXECUTE privileges, SECURITY
DEFINER, proconfig/search_path and definition/body hashes are captured. Installed
public functions are compared to their retained local metadata, not guessed from
filenames. The 35 manifest caller occurrences classify as 23 matching bodies,
six missing signatures and six changed-body occurrences; repeated call sites
are not counted as distinct missing functions.

Legacy payment overloads remain callable by service_role, not anon/authenticated.
Their bodies are real implementations, not the required lane-required refusals.
No legacy RPC was executed. Service-only visibility limits the attack surface;
old Edge handlers are the exposed privileged callers. The current candidate must
not be deployed against the old schema as a functional intermediate state.

Tables: 66 retained local relation contracts match; orders/payments table grants
differ; financial_retention_hold_events and financial_retention_reviews are absent.
All 63 hosted public base tables have RLS enabled. Five RLS-off public objects
are views: admin_play_billing_status, payment_queue_metrics,
play_recovery_metrics, play_void_sweep_metrics and wallet_credit_terms. View
visibility is not inferred from a base-table RLS count. Their grants/definitions
must remain part of privileged-view acceptance.

All 67 retained policy texts/roles match after normalizing API PostgreSQL array
serialization. This does not make their dependencies safe: the same am_i_admin()
policy expression calls an older, differently configured MFA implementation.
No policy predicate was exercised under a real user session.

Index comparison: 193 match, five absent, three substantively differ. Missing:
orders_play_token_lookup, payments_play_token_lookup, play_void_token_lookup and
the two new retention-table primary-key indexes. The existing two Play token
unique indexes still index raw tokens; play_void_tokens_pkey is on purchase_token
instead of the generated SHA-256 column. The external-token digest unique index
already exists and is valid; its extensions.digest qualification is a catalog
rendering difference, not new drift. Do not rebuild it blindly.

Hosted raw-token columns are SELECT-readable by authenticated, and not anon;
service_role can read them as intended. orders_select_own_or_admin and payment
owner/admin policies still constrain ordinary rows. Intended column privacy is
nevertheless absent. Direct reads, select(*) and token denial were NOT attempted.
The current mobile ORDER_FIELDS projection is token-free and does not request
play_order_lane; the current privileged Edge projections do request that column.
Removing sensitive SELECT grants later can break older wildcard clients, which
requires an explicit supported-version plan rather than restoring token access.

All captured public/storage indexes are metadata-only observations. Critical
types/defaults, generated digest/PK, lane constraint and trigger absence were
checked against the exact source additions. Full unrelated column/constraint/
trigger equality is not asserted without a complete local expected catalog.
No financial DML, signing, settlement, claim/finish or retention RPC was called.

6. EDGE FUNCTION PARITY MATRIX

Columns: function | deployed revision | API updated_at UTC | verify_jwt | parity.
The timestamp is Management API revision metadata, not proof of a deployment or
entrypoint identity by itself. Complete entrypoint/import-map paths and module
hashes are in edge-function-parity-matrix.json and deployed-source-*.json.

'''+ '\n'.join(edge_lines)+'''

Actual evidence is downloaded code, not only configuration. Complete ESZIP
archives were parsed locally as data, never evaluated. Each archive's parsed
byte count equals its complete download length. Embedded archive checksums are
disabled; fresh SHA-256 values fingerprint downloads without claiming signed
build provenance. Original TypeScript sources are available in source maps and
were compared with reviewed first-party path hashes. Compiled-module hashes and
source-map hashes are retained for transitive modules, including dependency/VFS
inventory. Shared modules are assessed separately in each function's archive.

Archive SHA-256 and local bundle SHA-256 hash different representations. They
must not be compared directly. Per-module original hashes establish actual
drift; matching flags or one matching module never establishes bundle parity.
For googlePlay.ts in three initially extracted bundles (production verifier,
payment worker, catalog worker), a conservative redactor also masked literal PEM
marker text before original-source hashing. Their exact original raw hash is
therefore NOT VERIFIED; their pre-redaction compiled/source-map hashes remain
available. Other modules already prove those bundles differ. No missing original
hash was replaced with a claimed match. Later complete extraction records raw
original hashes before redaction. Exact remote dependency/lock build equivalence
is not certified by the repository's first-party manifest.

Observed behavioral differences:
 - create-play-order: old two-argument RPC; current sales-gate/Notes-choice shared
   modules absent; old supabaseAdmin dependency. Global switch closure alone is
   not sufficient containment for every old endpoint that never imports the gate.
 - create-standalone-play-order and verify-standalone-play-purchase: no literal
   STANDALONE_ISOLATION_HOLD; old shared lane-less financial RPCs. Deployed tester
   gate exists, and its two environment names are absent from the secret inventory.
 - verify-play-purchase: no persisted lane check or independent exact commitment
   reread/proof before consume. It consumes after settlement.ok and checks
   settlement.duplicate later. Current proof/duplicate isolation is missing.
 - play-payment-worker: older body/shared modules; no current strict boundary
   validation/proof module parity. Both source and SQL retry/fence contract drift.
 - sync-play-catalog: older worker result/lease/budget contract; candidate-preserving
   SQL changes missing. Approval environment name is absent; do not add approvals
   or invoke catalog work to make this audit pass.
 - razorpay-compensation-worker: same required dedicated-secret gate, but old
   claim/lease identity validation; corresponding finish RPC body also stale.
 - question-paper-access: handler differs in Bearer-header validation (startsWith
   versus anchored, case-insensitive single-token shape). getUser/nonanonymous/RLS
   checks remain. This is source drift, not evidence of an observed Auth bypass.

Required environment names, per current transitive bundle, are in the matrix.
Common SUPABASE_URL/SERVICE_ROLE_KEY and relevant GOOGLE_PLAY_PACKAGE_NAME /
GOOGLE_PLAY_SERVICE_ACCOUNT_JSON names are present; values were not inspected or
printed. Presence does not establish correctness, provider permissions or expiry.
Optional/feature-gated names must not all be treated as mandatory missing secrets:
standalone tester names, Play-choice opt-in names, PLAY_CATALOG_WRITE_APPROVALS
and UCB_SENTRY_DSN are absent. PLAY_CATALOG_REGIONS_VERSION is present.
Compensation ENABLED/AFTER/WORKER_SECRET and Razorpay credential names are present;
digest equality with the literal true confirms compensation enabled. The cutoff
value and actual provider credential validity remain unverified.

Other deployment inventory: 26 hosted functions, 26 local entrypoints, but the
sets differ. Local-only: attach-external-token, create-order-play-choice,
report-external-transaction. Deployed-only: diagnose-play-service-account,
diagnose-play-pricing, diagnose-play-matrix. The latter three source archives
were inspected; they require verified admin + AAL2 in handler code (service-account
diagnostic has gateway JWT off). Some diagnostics can call Google if invoked;
none was invoked here. Their retention/operational ownership needs review; no
unconditional public credential disclosure was demonstrated.

Deployed upload-note-pdf revision 7 (JWT false) was additionally downloaded. Its
handler skips MFA when settings are missing, unlike current fail-closed source.
It still verifies Auth/admin and throws on settings query errors. Existing
14 other deployed functions have metadata inventoried but transitive source
parity is NOT VERIFIED; they are explicitly listed in the matrix, not assumed
current. No function was invoked, uploaded, deleted or redeployed.

7. AUTH, MFA AND STORAGE CONFIGURATION FINDINGS

Metadata captures: auth-config.json, auth-signing-metadata.json,
postgrest-config.json, hosted-security-switches.json, hosted-buckets.json and
hosted-policies.json. Secret-bearing Auth/PostgREST fields were omitted in memory.

Auth signing metadata: ES256 key in_use; HS256 key previously_used. No signing
secret/private key/JWT was requested into evidence. Gateway verify_jwt matches
the eight reviewed local policies (five true, three dedicated-secret workers
false). Compatibility of real issued ES256 sessions with gateway/runtime
validation is NOT VERIFIED; no key rotation or JWT-policy relaxation is proposed.

JWT expiry 3,600 seconds; refresh-token rotation enabled; reuse interval 10;
session timebox/inactivity timeout both 0; single-session-per-user false.
Anonymous users disabled; signup enabled; email enabled/confirmation required;
phone provider disabled. TOTP enrollment/verification enabled, maximum factors 10;
phone MFA disabled. These are configuration observations, not an enrollment test.

Password minimum eight and four required character groups agree with local
declared password policy. HIBP disabled, CAPTCHA disabled, password-change
reauthentication false; no different owner-approved baseline for those switches
was provided, so they are policy decisions, not invented drift severities.
Redirect allowlist/site metadata was captured without signing/reset flows.

Admin singleton exists with require_mfa=false. Its current explicit boolean is
not malformed. However admin_mfa_required() currently coalesces a missing singleton
to false; am_i_admin() and upload-note-pdf depend on old behavior. Missing-policy
handling fails the candidate security contract even while the row currently
exists. Metadata cannot establish real AAL, enrolled-admin access or browser
upload acceptance. Those remain separate, authorized runtime gates.

Buckets: thumbnails public; notes, note-quarantine, nonplay-test-notes and
question-papers private. Visibility agrees with local contract. All 67 policy
texts match retained source-local policy evidence after representation
normalization. Paid Notes are service-signed; direct student paid Storage reads
have no grant from client route flags. The notes_service_reads_only restriction
allows admin-gated direct reads, and restrictive server-only insert/update/delete
policies prevent broad notes_admin_write from alone authorizing direct writes.
Quarantine and nonplay-test storage remain restrictive. Question Paper direct
read/update/delete guards remain restrictive; admin insert is am_i_admin-gated
and requires immutable UUID.pdf naming. Old MFA dependency remains material.

Free-preview policy/entitlement helpers and Question Paper public catalog metadata
are available, but no signed URL, download, raw object read, upload or runtime
preview journey was attempted. Actual link expiry, paid/free authorization,
browser rendering and admin-upload behavior are NOT VERIFIED by bucket metadata.

8. WORKER AND SCHEDULER OPERATIONAL EVIDENCE — H05

job | active | schedule | endpoint suffix | phase/header evidence
play-catalog-sync | false | * * * * * | sync-play-catalog | catalog header present, Vault reference present
play-consume | false | * * * * * | play-payment-worker | consume, payment header present, Vault reference present
play-reconcile | false | * * * * * | play-payment-worker | reconcile, payment header present, Vault reference present
play-voids | false | * * * * * | play-payment-worker | voids, payment header present, Vault reference present
razorpay-compensation | true | * * * * * | razorpay-compensation-worker | empty-body sweep source, compensation header present, Vault reference present
All extracted Edge URLs point to the authorized xbvenkfmesugrbjuufyw project.
Cron command SQL and header values were never output. Header presence alone does
not prove a nonempty/matching secret or successful delivery.

Catalog/payment Vault references use uppercase PLAY_* names. Compensation job
references lower-case razorpay_compensation_worker_secret, while the Edge variable
is RAZORPAY_COMPENSATION_WORKER_SECRET; this naming difference is not itself a
value mismatch. Edge secret names are present. Read-only secret digest agreement
attempts returned permission denied when accessing decrypted Vault material.
MATCH remains NOT VERIFIED for all three, not false. No broader role, credential
or unrestricted query endpoint was used to get around the denial. Vault-name
metadata is readable; the earlier uppercase-only name inventory did not test
the compensation job's lower-case name. No secret value/digest is retained.

Existing retained job history (not a promised retention window):
 - Catalog: 737 SQL successes, zero SQL failures, October 18 16:55 through
   October 19 05:11 UTC; longest SQL duration 0.067418 seconds. It is inactive now.
 - Consume/reconcile/voids: zero retained runs. Absence is not proof they have
   never run outside retained history. No current operational acceptance.
 - Compensation: 1,794 SQL successes, zero SQL failures in the captured retained
   history, November 26 10:48 through November 27 16:41 UTC; longest SQL duration
   0.096346 seconds. SQL success measures enqueue execution, not refund completion.
 - Latest 100 retained pg_net responses sampled in the last day are HTTP 200,
   no timeout/error, JSON ok=true and processed=0. Example existing request IDs
   2532 and 2531 at 16:41 and 16:40 UTC. No raw body/headers were retained.
   These were narrow shared-response samples, not reliably joined per-job/provider
   outcomes. They are consistent with no-work responses; they do not certify
   successful compensation or payment reconciliation. No request was triggered.

Queue/backlog/lease observations:
 - play_payment_jobs, payment_jobs and payment_compensations: zero rows in their
   authorized grouped aggregate captures; hence no captured parked/leased/due rows
   in those queues. This is not proof of no lost external receipts or no work
   outside queues/cutoffs. Individual customer financial rows were not inspected.
 - play_price_sync: two failed entries, max attempts three, two with due timestamp,
   no expired leases, no successful last_synced_at; oldest update
   2026-10-27T18:42:57.283597Z (over 30 days old). A due timestamp on failed work
   does not make it automatically claimable. No retry/activation was attempted.
 - Recovery cursor: updated 2026-10-15T19:01:59.656449Z, attempts zero, no lease,
   page token absent, next attempt the same time. Window 1792004519656 through
   1792090919656 ms remains recorded; no fresh progress or void coverage is proved.
 - Candidate retry fences cap claims at twelve attempts, park exhausted expired
   work and preserve candidate identity. Installed claim functions still lack
   those current fences. Compensation finish lease semantics also differ.

No UCB-prefixed schedules exist; report-external-transaction is not deployed and
UCB_REPORT_CRON_SECRET is not in the Edge secret inventory. Six local phase
dependencies (reports/refunds/consume/reconcile/compensate/events) therefore have
no verified hosted scheduling surface. Whether UCB is required depends on the
unapproved distribution/provider decision; no activation is inferred.

Other active jobs: purge-analytics-events-12m (30 3 * * *),
purge-payment-sessions-30d (40 3 * * *), release-wallet-credits (*/15 * * * *),
first-purchase-identity-retention (0 * * * *). They were inventoried, not invoked,
disabled or rewritten. Their presence is not retention-owner/legal acceptance.
H05 remains OPEN: no measured end-to-end provider latency, backlog capacity,
lease recovery or authoritative successful financial reconciliation evidence.

9. REAL POSTGREST READ-ONLY ACCEPTANCE

NOT VERIFIED — explicitly NOT AUTHORIZED by the owner for this phase. No existing
synthetic session was used, refreshed or obtained; no accounts/orders/fixtures
were created. No Data API GET/RPC acceptance was performed.

Management metadata only establishes max_rows=1000, exposed schemas
public,graphql_public, extra search path public,extensions. It does not establish
actual HTTP caps, Content-Range, singular zero/multiple-row behavior or old-client
compatibility. Required future GET-only checks remain: exact owner-bound ID;
explicit token-free ORDER_FIELDS; owner/provider/SKU filters; stable id keyset
with fixed upper bound; nonempty short pages followed through empty exhaustion;
missing/foreign order denial; token-column denial after approved migration;
supported older projections. Suitable existing non-financial synthetic fixtures
and separately authorized existing sessions are prerequisites. No signing/payment
function may substitute for these checks.

10. HOSTED FINANCIAL HOLD AND HISTORICAL FINANCE BOUNDARY

HOLD PARITY FAILS. Deployed standalone creator/verifier lack literal hold, and
hosted database has only the real lane-less creator/settler. No immutable lane
column/guard prevents new shared settlement by provenance. Feature-gate names
absent in the returned secret inventory mitigate the standalone tester branch,
but do not establish independent source/SQL protection or current production
test-marker/receipt controls. Standalone hold was not removed by this audit;
the audited hosted state already lacks the required implementation.

Authoritative fulfillment RPC metadata is present. However production verifier
source consumes after settlement.ok without the current independent exact
commitment reread/proof and before its duplicate check. Worker source is also
stale. Receipt consumption ordering is a confirmed source difference, not an
executed provider exploit. Existing refund/financial implementations were not
run. A service-only old RPC is still operationally relevant when reachable from
an old authenticated Edge handler.

No individual order/payment/referral/wallet/first-purchase identity was inspected.
No historical payment origin, license-test status, customer entitlement or financial
contamination amount was inferred. Since hosted has no lane column, migration
will leave old rows NULL. NULL must remain unknown; never backfill a guessed
production/test lane to regain settlement. Recorded authoritative fulfillment may
remain readable without re-settling legacy commitments; unresolved receipts must
stay pending/supportable, not replaced by another charge.

Separate historical financial review requires named finance/DBA/provider owners,
explicit record/date scope and minimization, redacted authoritative provider/order
evidence, case-by-case contradictions, test/unknown provenance, first-purchase
eligibility, referrals/wallet grants/spend, reversals and disclosure/hold treatment.
It needs its own read authorization and separately approved disposition process.
No refund, relabel, deletion, guessed provenance or accounting repair is authorized
by this report. Review-only retention must remain REVIEW_ONLY/NOT_APPROVED/zero
deletion eligibility after any later deployment; it is not a legal retention policy.

11. SUPPORTED-CLIENT COMPATIBILITY RISKS

Current candidate:
 - Token-free exact order reads can use existing public columns, but hosted
   PostgREST ownership/singular/keyset behavior is unverified.
 - Private history/destination RPCs are absent; My Purchases/history/Open contract
   is not deployable as a complete current application journey.
 - Current Edge code needs absent play_order_lane and explicit-lane RPCs; it must
   not be presented as functional before schema coordination. A consciously
   accepted fail-closed maintenance intermediate is different from compatibility.

Retained artifact-associated versionCode 17:
 Path: build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab
 Fresh SHA-256: a96195c247bb9c727c9f1d8f461e0fae3721737880ae114e6412b20cdd2b4e94
 Associated source manifest SHA-256:
 46018a7513fa1068a02abdd9ab1c93b3891a4cbddc1dd09b4cb0be83b4c52dc3
 316 recorded paths: 272 match, 44 differ, zero missing; four current runtime
 files were absent from the old manifest. This reproduces Phase 7's source delta,
 without rebuilding, decompiling or claiming installed-binary acceptance.

The artifact-associated purchasesRepository.ts hash exactly matches current
source e257d02c35a67842588a103ebc2d02af22ce8b82cc507994f8962626bb54f84c:
its history branch calls get_my_purchase_history, which hosted lacks. This is an
artifact-associated source compatibility risk, not an observed device failure.
Old ordersRepository has Phase 6 pre-fix hash 30375fc184d3d73f3e961745ab4e07a07a9d3b537d31a6ba9a912d78ba868549;
it lacks the bounded exact/receipt recovery correction. Phase 6 records the
preexisting token-free projection was reused. v17 is not labelled a proven
orders.select(*) client merely because its source hash differs.

Other installed versions: population/binaries unavailable. Older orders/payments
select(*) clients can fail after sensitive-column revocation; purchases.select(*)
is a different table and must not be conflated with token-bearing projections.
Old lane-less Edge creators/settlers will refuse after the SQL denial wrappers
install, so schema/Edge change must be coordinated during closed-sales maintenance.
Legacy NULL-lane orders need truthful pending/support behavior; no inferred lane.
Current hold responses must remain pending/denied instead of granting success.

Owner decisions: enumerate supported installed versions, minimum-version and
support/recovery policy, distribution/OTA capability and whether browser is in
scope. No forced update, version-policy change, build or release occurred. An
unchanged old checksum cannot contain the 44 revised source files, and source
association alone is not full bundled-byte proof.

12. NEWLY OBSERVED HOSTED DEFECTS / SEVERITY

These are newly verified hosted manifestations of earlier local risks, not new
application fixes or claims that local Phase 7 regressions failed.

P8-C01 — CRITICAL RELEASE BLOCKER: financial lane/hold/proof controls absent.
 Evidence: both deployed standalone handlers have no literal hold; old shared
 creator/settler service RPCs callable; production verifier lacks current proof
 and duplicate-before-consume order; lane column/guard absent. Consequence:
 reviewed finance isolation cannot be relied upon in hosted code. Standalone
 feature names absent is a mitigation, not restored controls. No exploitation,
 tester membership, live settlement or historical contamination was established.
 Owner: finance/security/backend. Requires separately authorized containment,
 coordinated reviewed rollout, then independent negative/runtime acceptance.

P8-H01 — HIGH: hosted new-order switch is ON during a NO-GO posture.
 Evidence: singleton new_orders_enabled=true at initial/final capture. Some old
 Play creator source also lacks current sales-gate module. Closing this single
 switch must not be assumed to contain every old path. No sales-enablement write
 occurred here. Owner must separately authorize effective closed-sales/hold
 containment; this audit cannot silently disable or alter production.

P8-H02 — HIGH: raw provider-token column privacy not deployed.
 Evidence: authenticated column privileges true on the three sensitive columns;
 table-level SELECT remains. RLS owner/admin predicates still apply, so no global
 unauthenticated disclosure is asserted. Owner: DBA/security; deploy reviewed
 column grants with supported-client plan. Do not regain compatibility by exposing
 tokens or test token privacy with real customer receipts.

P8-H03 — HIGH: nine missing migrations/eight stale mandatory Edge bundles.
 Evidence: exact current ledger/source matrices; absent history/destination and
 lane-aware RPCs; stale SQL retry/MFA/analytics. Six current manifest caller
 occurrences cannot resolve and six target changed bodies. Requires schema/Edge
 coordination, not blind migration replay or a source-only redeploy.

P8-H04 — HIGH: admin missing-policy fail-closed contract absent in DB/upload.
 Current explicit MFA-off is an owner policy choice; missing policy is a separate
 latent failure condition. Metadata/source establish old coalesce/optional-row
 behavior. No policy row was removed, admin session created or upload attempted.

P8-H05 — HIGH RELEASE BLOCKER / H05 OPEN: Play recovery schedules inactive and
 worker fences stale; catalog failed work/cursor stale. Empty queues do not close
 operational acceptance. Compensation active/no-work HTTP successes do not prove
 financial completion, safe secret agreement or provider latency. No activation.

P8-M01 — MEDIUM: missing review-only retention surfaces and stale admin analytics
 isolation; complete retention/legal/historical finance review remains blocked.
 No individual historical revenue classification or deletion eligibility inferred.

P8-L01 — LOW SOURCE DRIFT: Question Paper Bearer-shape guard differs. Existing
 getUser/nonanonymous/RLS boundaries remain; no runtime authorization bypass shown.

Additional evidence limitations, not invented defects: ES256 gateway runtime
acceptance; secret-value agreement denied; exact raw original googlePlay hashes
for three redacted modules; complete unrelated schema equality; other function
source parity; installed-client/browser/device/provider and backup acceptance.
No new local Critical/High vulnerability was reproduced by this metadata audit.

13. EXACT DEPLOYMENT REQUIREMENTS — PROPOSAL ONLY

Do not blindly apply all 103 migrations. The exact absent filenames and SHA-256
values are listed in section 4; migration-parity-matrix.json is the executable
plan's input inventory, not authorization or a generated migration command.

Required dependency order is the locally verified nine-file order:
 private_purchase_history -> private_payment_tokens -> play_token_digest_indexes
 -> play_order_lane_isolation -> worker_crash_retry_fences
 -> explicit_test_analytics_isolation -> purchase_content_destinations
 -> financial_retention_review_only -> admin_policy_fail_closed.
Existing 94 versions must not be replayed/repaired based only on metadata gaps.
Resolve the 11 unmatched ledger statement serializations and any relevant object
anomaly with DBA review before assuming historical equivalence. No ledger repair
is implied if the differences are harmless serialization.

Affected Edge bundles: all eight in section 6 plus separately reviewed
upload-note-pdf fail-closed source. Do not deploy the three absent local choice/UCB
endpoints merely to equalize names; their intended distribution/provider scope
is an owner decision. Review the three deployed-only diagnostics similarly.

Lock/index impact from reviewed SQL, not a production timing test:
 - History/destination/admin/analytics/worker changes replace/add functions and
   catalog grants. They can invalidate/serialize concurrent callers; old RPC
   meaning changes even when the arity survives.
 - Token privacy changes table/column grants. Existing older wildcard queries can
   start failing immediately; new lane column intentionally remains server-only.
 - Digest migration drops/recreates two unique indexes, adds non-concurrent hash
   lookup indexes, adds a stored generated SHA-256 column on play_void_tokens and
   replaces its primary key. Treat as a lock/write-availability maintenance step,
   with rewrite/index-validation risk and duplicate/dependency prerequisites.
   Do not invent a concurrent replacement or delete conflicting finance rows.
 - Lane migration adds a column/check/trigger and renames the prior settlement
   into an internal-only function, revoking service direct access. Old arities
   become denial wrappers. Existing rows stay NULL; no financial backfill.
 - Retention migration adds two RLS-protected review tables and service-controlled
   review functions only. No expiry, deletion or legal duration is authorized.
 - Six later migrations pin local lock_timeout=5s; the first three do not include
   that local timeout. Approve bounded execution/lock budgets for the whole plan.

Observed size metadata: orders heap 24,576 / total 196,608 bytes, estimated rows
27; payments heap 8,192 / total 106,496, estimated rows 14; play_void_tokens heap
0 / total 16,384, estimate -1 (unknown). These are catalog estimates, not exact
customer counts or proof that locks will be negligible under concurrency. No
production write-load/lock rehearsal was performed. A short owner-approved
maintenance window is required for the incompatible old/new contracts; its
duration must follow rehearsal and live concurrency assessment.

Before executable approval: exact source freeze; named DBA/SRE/security/finance/
release owners; approved supported-client plan; current schema/revision recheck;
verified restorable backup/PITR and isolated restore rehearsal; secure capture of
existing grants/definitions/Edge revisions; restore/provider reconciliation plan;
acceptable lock/time budgets; maintenance/support communication and in-flight
callback/recovery handling. Backup/restoration readiness was not inspected or
proved in Phase 8. Never capture a backup containing financial data into this
read-only audit's evidence directory.

14. PROPOSED COORDINATED DEPLOYMENT SEQUENCE — DO NOT EXECUTE

0. Owner reviews observed blockers and approves a distinct containment/deployment
   scope. Until that happens, production remains NO-GO and this report authorizes
   no write. First establish effective closed-sales containment and an independent
   standalone hold. Current hosted state already lacks the hold; this cannot be
   described as merely preserving an existing hosted implementation.
1. Recheck exact project/source/revisions, take/verify authorized backup and
   rehearse the exact nine-file transaction/lock/old-client sequence on an approved
   isolated restore. Resolve policy/ledger/dependency conflicts before production.
2. In the approved maintenance window, close sales through all effective paths;
   do not rely only on new_orders_enabled because old creator code omits the
   current gate. Keep standalone feature gates disabled and establish reviewed
   literal-hold creator/verifier behavior before schema work. If owner selects
   the candidate handlers as containment before the lane schema, acknowledge a
   fail-closed intermediate: queries requiring the absent lane field fail before
   settlement/consume. Such deliberate unavailability requires owner acceptance,
   preserve-receipt/support handling and isolated rehearsal; it is not functional
   client acceptance. Do not enable tester variables to work around this.
3. Protect in-flight verifiers/recovery from old shared-settlement paths during
   the transition. A separately approved fail-closed verifier maintenance posture
   may be needed until schema completes; allow truthful pending/receipt retention.
   Do not let a stale production verifier settle/consume during schema changes.
   Existing committed fulfillment reads should remain available where safe.
   Preserve the hold and do not interrupt already captured provider obligations
   without an approved reconciliation/support plan.
4. Owner applies only the exact nine absent migrations in the proven order,
   checking version/effect/ACL/index/trigger state after each transaction and
   obeying agreed lock budgets. No NULL-lane guessing, raw-token grant restoration,
   financial row cleanup or ledger patching. No worker invocation as a smoke test.
5. Verify schema/legacy-denial/internal-owner ACL contracts before exposing the
   new financial callers. Old lane-less handlers after lane migration intentionally
   refuse; sales remain closed through that incompatible intermediate.
6. Deploy exact candidate bundles under separate authority: retain early standalone
   hard-hold bundles; coordinate production creator/verifier as a pair after their
   lane schema; worker/catal og/compensation bundles after their SQL fence contracts;
   Question Paper and upload after MFA policy contract. The word 'catalog' here
   denotes sync-play-catalog; no provider catalog work is run by deployment checks.
   Pin existing intended JWT flags (user endpoints true, dedicated workers false,
   upload handler false with Auth/admin checks). Do not turn off gateway verification
   to paper over unverified signing/session compatibility.
7. Obtain independent post-deployment metadata/source-hash parity, token-free
   projection/denied raw-column/owner/RLS/legacy-arity denial acceptance, financial
   hold negative acceptance and actual approved-session gateway/MFA/Storage tests.
   PostgREST synthetic GET acceptance requires separate approval and existing
   suitable accounts/sessions/non-financial fixtures; none is granted here.
8. Separately authorize operational activation/observation only after provider
   permissions, exact worker code/RPCs, secret agreement, cutoff scope, failed/parked
   work review, lease/cursor/backoff and monitoring ownership are verified. Four
   Play jobs remain inactive in this audit. Active compensation also requires an
   explicit maintenance/in-flight decision; do not blindly activate or disable it.
   No UCB job is added until its distribution obligation and dependencies are approved.
9. Observe correlated cron -> request ID -> Edge phase/result -> durable queue/
   cursor -> authoritative provider/commitment outcomes over an owner-agreed
   interval and load. HTTP 200 or processed=0 does not close this step. No blanket
   twelve-attempt retry/park reset or replay of pre-cutoff finance.
10. Complete separately authorized old/new installed-client, browser PDF, device,
   provider, historical finance/retention and final artifact/store gates. Keep
   sales closed and the standalone hold effective throughout. Production sales or
   release requires a new exact-candidate owner decision after mandatory evidence.

This is a conditional dependency sequence, not an approved shell runbook. Exact
containment implementation, downtime and in-flight decisions must be reviewed
against the current deployed state. No unreviewed bridge RPC or source fix was
invented to create an apparently seamless transition.

15. ROLLBACK AND ABORT STRATEGY

Abort before changes if identity/source/revision hashes differ, source freeze
is missing, effective sales/hold containment is unproved, supported-old-client
decision or backup/restore evidence is missing, required roles/extension/index
dependencies conflict, or rehearsal cannot preserve pending receipts/accounting.

During a separately authorized rollout, stop on lock-budget expiry, invalid index,
unexpected duplicate/dependency, partial migration, owner/ACL/search-path mismatch,
missing denial wrapper, any hold/privacy/proof regression, unexpected customer or
provider side effect, unexpected worker activity, stale source hash or failed
acceptance. Do not skip a failing migration, repair the ledger or relax grants.
Keep sales closed/hold effective and use the approved operational response plan.

A failed transaction may roll back its own uncommitted DDL; completed migrations
are not automatically reversible. Restoring old Edge code after lane SQL can
reintroduce incompatible RPCs or missing proofs/holds. Token SELECT revocations
must not be undone merely to support wildcard clients. Dropping lane protections,
digest uniqueness, dispatch fences or review records is not a safe rollback.

Once financial transactions/provider effects occur, database restoration alone
can lose or duplicate obligations and does not undo provider consumption/refunds.
Prefer a separately reviewed forward fix with durable reconciliation. Restore/PITR
is a coordinated finance/provider recovery procedure, not an automatic response
to a failed smoke test. No irreversible payment operation or rollback was tested.

16. UPDATED RELEASE GATES G01-G24

Previous statuses below are Phase 7 boundaries, not retroactive claims about
unobserved hosted state. Each row separates metadata/source inspection from real
operational/provider/browser/device acceptance. Responsible owners are proposed
roles; no named person's acceptance was supplied.

'''
for g in gates:
    text+=f"{g['gate']} {g['name']}\n Previous status: {g['previous_status']}\n Current observed evidence: {g['current_observed_evidence']}\n Updated status: {g['updated_status']}\n Exact remaining blocker: {g['remaining_blocker']}\n Responsible owner: {g['responsible_owner']}\n Required authorization: {g['required_authorization']}\n Next action: {g['next_action']}\n Dependencies: {g['dependencies']}\n Acceptance boundary: {g['acceptance_boundary']}\n\n"
text+='''17. COMMANDS, TIMESTAMPS, EXIT CODES AND REDACTED EVIDENCE

All hosted requests have individual *-request.json records with UTC start/end,
method, exact scoped path, HTTP result and query SHA-256 where applicable. SQL
text is in *-sql.json except secret-agreement queries, whose retained templates
have digest parameters redacted. No cron command text, credential or raw error
response was printed. Source is parsed locally as data, never evaluated.

Representative exact local commands (relative to repository root):
 python3 docs/audit/play-production-readiness-final/phase-8-evidence/hosted_readonly.py identity
 python3 docs/audit/play-production-readiness-final/phase-8-evidence/hosted_readonly.py identity-permitted
 python3 docs/audit/play-production-readiness-final/phase-8-evidence/hosted_readonly.py sql-preflight
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_metadata.py
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_operations.py
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_edge_sources.py
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_secret_presence.py
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_delivery_details.py
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_job_references.py
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_flag_agreement.py
 python3 -u docs/audit/play-production-readiness-final/phase-8-evidence/capture_postflight.py
 node scripts/check-play-release-contracts.cjs
 python3 docs/audit/play-production-readiness-final/phase-8-evidence/compare_local_hosted.py
 python3 docs/audit/play-production-readiness-final/phase-8-evidence/normalize_metadata_comparison.py
 python3 docs/audit/play-production-readiness-final/phase-8-evidence/compare_edge_contracts.py

command-ledger.json records request results and command exit evidence, including
script revisions/known initial limitations. Collection scripts are audit evidence,
not reusable deployment automation; blindly rerunning them will refuse overwrites.

Failures/limitations retained rather than hidden:
 - rg was unavailable, exit 127; searches used Python/sed afterward.
 - Initial sandbox identity GET returned transport URLError; script exit 2. The
   permitted network rerun returned profile/project GET 200, script exit 0.
 - Initial job-metadata query returned HTTP 400 due the SQL-special-form spelling;
   corrected schema-qualified functions succeeded with HTTP 201. No mutations.
 - Initial source extraction omitted relative first-party paths. Some downloads
   were capped at 20,000,000 bytes, producing parse failures. Those earlier hashes
   fingerprint partial captures, NOT complete archives. Complete corrected
   captures with full byte accounting supersede them. A later shorter Question
   Paper path normalization was also needed. All final eight bundles are parsed.
 - Initial Vault comparisons failed; corrected parameter/name handling still
   returned permission denied. Agreement remains NOT VERIFIED; no broader access.
 - Initial comparison marked policy role-array serialization and one digest
   schema qualification as drift; the normalized comparison supersedes those
   artifacts. Two CRLF-only function differences are also not semantic defects.
 - A narrowly targeted attempt to interrupt an already-finished audit downloader
   found no matching process (pkill exit 1); no other process was targeted.
 - The first report validator counted numbered deployment steps as section
   headings. Its failed output is retained; the corrected uppercase-heading
   check and full revalidation are in report-validation-rechecked.json. This
   was an audit-validator correction, not an application or hosted change.
 - No automatic approval review rejection occurred. Network escalation permitted
   the already owner-authorized read-only requests; no unrestricted DB fallback.

local-contract-check.json records actual command timestamps/exit 0. The original
hash-preservation/local reading commands are preserved in the tool transcript;
where no exact wall timestamp was captured initially, none is fabricated.
api-request-ledger and final evidence hashes distinguish observation time from
report generation. PostgreSQL 17.6 hosted versus Phase 7's local 17.12 is recorded;
no upgrade or compatibility guarantee is inferred from minor-version difference.

Primary references consulted to select read-only interfaces/parse source:
 https://supabase.com/docs/reference/api/v1-read-only-query
 https://supabase.com/docs/reference/api/v1-list-all-functions
 https://supabase.com/docs/reference/api/v1-get-a-function-body
 https://supabase.com/docs/reference/api/v1-get-auth-service-config
 https://supabase.com/docs/reference/api/v1-get-project-signing-keys
 https://supabase.com/docs/reference/api/v1-get-postgrest-service-config
 https://supabase.com/docs/reference/api/v1-list-all-secrets
 https://raw.githubusercontent.com/denoland/eszip/v0.105.0/src/v2.rs
The documented read-only query role/endpoint and source archive layout informed
the inspection mechanism, not a claim of runtime payment acceptance. No provider
API was contacted and no external source was sent repository credentials.

18. SOURCE PRESERVATION EVIDENCE

Before any new evidence output, baseline.json hashed 6,258 preexisting files:
all existing Git-visible tracked/nonignored untracked inputs plus every existing
file in the final audit directory, including ignored prior evidence. git-before.txt
retains the complete preexisting dirty-tree status. No cleanup/reset/checkout/
commit/push or prior-report rewrite occurred.

preservation-final.json rehashes every baseline entry, compares HEAD and original
status entries, and verifies additions stay under the new report/evidence paths.
The final source/result counts and hashes are machine-readable there; closure
requires zero changed/missing preexisting files. Candidate-comparison.json retains
all 1,939 expected/current hashes. Retained artifact identity also matches Phase 7.
evidence-sha256.json inventories new audit payloads; completion.json fingerprints
that inventory and this report without recursive self-hashing.

Only the new PHASE-8-HOSTED-READ-ONLY-PARITY-AUDIT.txt and phase-8-evidence/ were
created in repository scope. Audit-owned collector scripts/bytecode contain no
runtime credential values. Existing application, tests, migrations, config,
dependency locks, reports, artifacts and all prior working-tree changes are
preserved. No local test database/browser/server was created, and no credential
file was created/rotated. Read-only request processes have finished.

19. REMAINING OWNER DECISIONS

 - Name accountable production DBA/SRE/security/finance/release owners and review
   the observed sales-on / missing-hold posture promptly under a separate effective
   containment authorization. Do not read this audit as sales or hold acceptance.
 - Approve the exact source freeze/platform/distribution scope; hosted read-only
   authorization did not grant a freeze. Choose supported old versions and their
   upgrade/pending/support behavior without restoring sensitive grants.
 - Approve backup/restore evidence, maintenance/downtime, exact nine-file order,
   fail-closed intermediate states and in-flight payment/recovery obligations.
 - Decide explicit admin MFA policy and real enrolled-account/gateway/Storage
   acceptance; decide owner baselines for session/HIBP/CAPTCHA settings.
 - Resolve safe worker secret agreement without escalating this audit's account;
   separately approve compensation cutoff/maintenance and any Play/UCB scheduling.
 - Authorize PostgREST GET acceptance separately, with suitable existing synthetic
   sessions/non-financial fixtures. It is not authorized by Phase 8 approval.
 - Approve scoped historical finance and legal retention review, followed by an
   explicit disposition process; no guessed NULL lanes or financial deletion.
 - Approve hold-preserving provider acceptance, final artifact/build/signing/
   version decisions, actual browser PDF and physical-device/store acceptance,
   and finally exact-candidate release only after mandatory gates.

20. FINAL VERDICTS

HOSTED PARITY: DRIFT
CONTROLLED DEPLOYMENT READINESS: BLOCKED
PRODUCTION RELEASE: NO-GO

Hosted metadata/source inspection was completed within authorized scope, with
explicitly documented permission/evidence limits. Exact deployment drift is
material and cannot be closed by local Phase 7 passes. The proposed sequence is
ready to inform owner/DBA review but is not a READY deployment verdict: effective
containment, source freeze, compatibility, backups/rehearsal, lock/in-flight
decisions and independent acceptance remain blockers.

No hosted write/migration/schema repair/Edge invocation or deployment/scheduler
activation/provider call/payment/refund/financial or retention modification/
sales enablement/hold removal/credential change/build/version increment/signing
change/Git mutation occurred. Observing an existing active job or sales=true does
not mean this audit enabled it. Preserve the standalone hold requirement and
closed-sales objective in every separately authorized next phase.
'''
text=text.replace('worker/catal og/compensation','worker/catalog/compensation')
path=BASE/'PHASE-8-HOSTED-READ-ONLY-PARITY-AUDIT.txt'
if path.exists():raise SystemExit('Refusing report overwrite')
path.write_text(text)
print(json.dumps({'report':str(path),'bytes':len(text.encode()),'sections':20,'release_gates':len(gates)}))
