# Consolidated deployment preparation — NOT AUTHORIZED

Target Supabase `xbvenkfmesugrbjuufyw`; Android `in.medveda.app`. Saved baseline96entries, confirmed in accepted30Nov REF03 parity evidence. Current local104migration files; eight absent versions. Two shared history/destination migrations are already installed in saved evidence and must not be reapplied. No hosted check/write occurred here.

## A. Merchant-independent backend/security dispositions

| File | SHA256 | Purpose | Dependencies/order | Public-release disposition | Protected impact |
| --- | --- | --- | --- | --- | --- |
| 20261126190100_private_payment_tokens.sql | c711ed1f474628a9decd741d7b82ab4c18f3ddcec678ec838275191b00112868 | Token-column privacy | No REF03 dependency; compatible projections/old-client review required; apply after lane if lane column must remain selectable. | Security gate requires explicit disposition; not blanket optional. | Column ACLs; no financial rows/formulas. |
| 20261126190200_play_token_digest_indexes.sql | 0c5b045228e1cc4cb57c68aeb5667b5e16db580da459bd64fba9b9cedc3d5aa5 | Opaque receipt/token digest indexes | Required before lane-aware production Play; not needed for reduced REF03. | Mandatory prepared Play prerequisite. | Strong orders/payments/void-index locks; both providers may wait. |
| 20261127090000_play_order_lane_isolation.sql | bb2ffdcfc206cee2ef2879d26b9378775b8da9df7c0af26173590ccc07862451 | Play provenance/lane creation and settlement wrappers | After digest; after supported-client/receipt transition; not reduced REF03 dependency. | Mandatory prepared Play prerequisite. | Shared order guards; old2/6argument calls denied; protected settlement wrapper. |
| 20261127120000_worker_crash_retry_fences.sql | 0f4d16ac95947f8845b64412585dbd18e06c7d1f48da2947badda1129868a275 | Crash/exhausted-claim retry fences | Existing queue/catalog schema; separate mixed Play/compensation review. | Reliability gate: explicit recovery disposition required. | Protected compensation predicate and worker claim/retry behavior; no automatic bundling. |
| 20261127121000_explicit_test_analytics_isolation.sql | dcc42f0bc570306260ea2fa369acf69693eb413fdfadd4d3cea0665306fd95be | Explicit test-order analytics isolation | Requires lane column; separate from frozen2migration request. | Required for complete explicit-test analytics acceptance; defer only with documented owner disposition. | Admin reporting selection; no prices/balances/settlement formulas. |
| 20261127131000_financial_retention_review_only.sql | c16e8b17174f7d3c0bb5cea111b22f1819b25a50ba080bc421db61ca60d8cc2e | Non-destructive retention review infrastructure | Existing financial schema; no REF03 or minimumPlay dependency. | Can defer infrastructure; retention/deletion disclosure and policy acceptance still required. | Review tables/RPCs only; no deletion duration/job/financial-row change. |
| 20261127132000_admin_policy_fail_closed.sql | 9f63068c5a3efbe0bfab8b348bdb81e347553467982c7b434f5eae2759925437 | Admin missing-policy fail-closed | Existing admins/admin_settings and AAL contracts; no REF03 dependency. | Security gate requires patch or demonstrated equivalent enforced invariant. | Admin/MFA authorization; preserve explicitoff/AAL1 and on/AAL2 semantics. |
| 20261129210503_ref03_transaction_coordination.sql | 2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878 | Shared buyer coordination for REF03 | Exact reduced96contract; seven preceding absent versions excluded. | Locally GO; runtime/safe-transition/principal/approval blocked. | Attribution/shared Wallet helper; no formula/settings/grant changes. |


Privacy/admin/recovery proposals are not classified optional merely because REF03 does not depend on them. Resolve the stated security/reliability gates with an exact separately reviewed deployment or evidence-backed owner disposition. These source files are existing local corrections, not newly authorized hosted changes. Old wildcard clients may fail after token-column grants; current clients use reviewed explicit metadata projections. Privacy-before-lane can omit the newly added lane column grant; choose and verify exact order/projections. The all-migration local fixture is not a substitute for this compatibility decision.

No new production envelope for these separate security/recovery proposals is represented as released. Choose the actual target baseline/sequence and principal after bounded evidence, then prepare/review only the exact atomic migration+ledger payload. Never edit historical migrations, repair history or broad-push. Ledger20260801 is the retained atomic-grant payload, not proof that local auth-identity/backfill file was installed; accepted REF03 closure resolved selection without repair or replay.

## B. Referral deployment

Preserve exact REF03 file/hash above and the [prepared envelope](../referral-system-deep-audit/remediation/evidence/ref03-runtime-blocker-closure/atomic-envelope.sql), SHA256 `6e1d446102d82f7ea0855e9dc3dcf160cd10dfb8821edaba78f670ee8f964e7b`, plus pinned production input JSON SHA256 `fe6bfcb250b91519bfc35ad2cde79078e884f115cd4927c89dd8bb442a2fbcdc`. Local envelope mechanics PASS is accepted. Production principal/catalog compatibility and safe transition remain blocked; no deploy runner is released.

Before approval, obtain existing bounded runtime request evidence, named operator/observer/reconciler, actual invocation READ COMMITTED, numeric deadline/wait/lease/backlog budgets and an existing admission/cutoff/drain/durable-ingress/resumption mechanism covering attribution, settlements, all reversals, compensation and delayed privileged callers. Drain proof must cover admitted work and provider calls, not a zero-activity snapshot. Do not kill sessions or pause/disable purchases/workers under this request.

If96baseline still matches and prerequisites/approval later pass: one dedicated connection;120s runner watchdog; LOCAL lock2s/statement30s/idle30s/PG17transaction90s; EXCLUSIVE ledger lock; both replacement statements and exactly one ledger insertion in ONE transaction/ONE executableCOMMIT. Store entire approved original file as one statements[] element; never execute its nested terminalCOMMIT before the ledger. Ledger96→97 only, none of seven excluded versions added.

Bounded postflight10sstatement/2slock/15sidle: new attribution pg_get_functiondef SHA256 `b3b52263186eb6f8edec7fe67cf8f0f1e5739a1dc4b65987986e4d45e50121a7`; helper `782e1249449a6cd6d5ea2f34a5c09b08fbaff0312cb3ecae746bc9e80b7f024c`; unchanged owners/ACL/attributes; original96ledger entries unchanged and one exact new entry/payload. Error/timeout/drift aborts; unknown commit requires bounded read-only reconciliation, never automatic resend/repair. Preserve approved ingress hold until outcome known; resume only through approved mechanism and observe at least180slease plus applicable retry/completion horizon (retry can reach3600s), using predetermined numeric thresholds. No automatic financial retry/refund/worker change or rollback. A rollback needs its own approved atomic prior-function plan and safe transition. See latest [runtime closure](../referral-system-deep-audit/remediation/REF-03-FINAL-RUNTIME-BLOCKER-CLOSURE.txt).

## C. Google Play backend

The [frozen remaining request](../medveda-master-production-release/continuation/REMAINING-PLAY-DEPLOYMENT-APPROVAL-REQUEST.txt) remains intact and conditional. It assumes unchanged96baseline before digest,97before lane,98after lane. It must reject if REF03/security changes ship first. Do not concatenate frozen envelopes: REF03-first produces97→98→99, requiring NEW reviewed envelopes/parity inputs; analytics afterward would produce100. No baseline guard may be bypassed.

Frozen original digest SHA256 `0c5b045228e1cc4cb57c68aeb5667b5e16db580da459bd64fba9b9cedc3d5aa5`, atomic envelope `8bcfbe101e87906685874d0bdf939fa6e40ca86f042f3c632c857a55f82f72c2` (lock5s/statement30s/idle15s/watchdog180s). Then lane original `bb2ffdcfc206cee2ef2879d26b9378775b8da9df7c0af26173590ccc07862451`, envelope `9f35cb49b5d30d9ae9f2d1d9296832689927ac30fe785b6a03c66a13ccc7c77e` (lock5s/statement120s/idle15s/watchdog180s). Paths are under `../medveda-master-production-release/continuation/local-release/remaining-play-deployment/`, named `deploy-<original filename>`.

Preflight must compare complete version/source/ACL/index/dependency/protected fingerprints, actual load/window and supported legacy-client/receipt/callback/drain obligations, not ledger count alone. No inferred provenance backfill or sales shutdown. Each exact unchanged DDL+original-script ledger statement commits atomically; errors/timeouts stop; ambiguous outcomes require read-only reconciliation without retries/rollback.

Then deploy exactly these frozen archives in order; SHA/member/source checks pass in this execution:

| Order | Endpoint | Archive SHA256 | JWT |
| --- | --- | --- | --- |
| 1 | verify-play-purchase | 95fb4d7d342ecf1100f27f9caedc8e7249067df012db5ade554eeac281d51a75 | True |
| 2 | create-play-order | 9f68f187d0e8d6cbfbafd4eb427d6570b722f854341f401e2b9c4012f25380a3 | True |
| 3 | play-payment-worker | 0fff5b777c6ffbd00eacabdfcbb6af9fb569e17c2c22e8ff9ecec0fa52111c06 | False |
| 4 | sync-play-catalog | c5a924689286b259a7653e535f64f2f0ab4dcd6fbbd66d9833265f7d050de6c5 | False |


Archive directory: `../play-production-readiness-final/day-3-evidence/`; filenames `<endpoint>-source.tar.gz`. Source closures, members, Deno dependencies and function-specific config are pinned in `deployment-approval-manifest.json`. JWTfalse workers still require existing dedicated cron-secret authentication. Archive hashes identify source payloads, not compiled hosted ESZIP. Deployment and worker activation/invocation are separate scopes.

Postflight: exact installed metadata/named3/7argument service-only contracts, denial wrappers, six digest indexes valid/ready, lane guard/constraint, shared history/destination bodies and protected fingerprints; bracket actual deployed revisions/source/JWT. Preserve pending events/jobs/receipts and no provenance rewriting. Freeze/source-specific Edge rollback is a separate approved transition; never roll schema back automatically across active lane-aware clients. Full analytics acceptance requires separately approved20261127121000; frozen two-schema path alone is insufficient.

## D. Merchant/provider catalog and workers

No provider/catalog operations until merchant readiness and exact approved credential/account authority. First diagnose failed existing eligibility predicate through bounded aggregate evidence; do not infer INR5 is a price error. Any future content/config/product change must identify the concrete target and impact first. Preserve INR1/2 entries/prices, no repricing. Review existing worker IDs/endpoints/auth/package/lease/retry/deadline identity, then separately authorize necessary activation and bounded delivery observations. No Razorpay compensation scheduling change bundled.

## E. APK/AAB

See [build inputs/commands](12-APK-AAB-BUILD-READINESS.md): separate account/resource/signing approval and version/certificate evidence. Merchant unavailability does not itself prevent compilation.

## F. Play Console release

Current account/track eligibility, applicable testing prerequisites, content rating/audience/ads, Data Safety/privacy/deletion disclosures, listing/assets/reviewer access, prelaunch results, registered signer and unused eligible versionCode, actual artifact/device/provider acceptance, then separate upload/submission/publication authorization. No Console operation is included in any backend/build approval.
