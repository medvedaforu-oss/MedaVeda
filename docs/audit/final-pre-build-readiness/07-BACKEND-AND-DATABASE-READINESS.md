# Backend and database readiness

Local inventory:103 migration files;26 Edge endpoints and a PDF validation worker. All26 entrypoints plus worker pass fresh cached Deno checks. [Migration inventory](evidence/migration-inventory.json) records declarations/RLS statements; [Edge inventory](evidence/edge-inventory.json) records imports/auth/RPC references. Lexical inventories are not ordered effective-schema proof.

## Installed shared contracts — resolved subgate

Latest saved `continuation/b-shared/result.json`: exact history `20261126190000` and destinations `20261127130000` installed. Ledger94→96, all94 originals unchanged;169 existing public function definition/owner/ACL fingerprints unchanged; no other migrations/Edges/workers deployed. Matching bodies/owners/STABLE/SECURITY DEFINER/fixed search_path/named args/grants were verified in that prior authorized operation. Installed source hashes match current files. No new hosted inspection occurred here; no customer invocation was performed then or here for this audit's acceptance claim.

- `get_my_purchase_history(text)` uses named `p_after_id`, auth owner restrictions, token-free projection and keyset250 limit, includes order-only pending/failed/refunded state, client aggregates/sorts.
- `get_my_purchase_destinations(text)` uses `p_history_id`, auth owner/success/paid-order/course checks and metadata-only chapter/subject/year/bundle destinations. PDF authorization remains independent.

Retained synthetic owner/foreign/anonymous/refund/navigation checks bind exact installed source. This resolves the previously missing backend component; actual G05 behavior remains open.

## Remaining mandatory deployment, prepared only

| Payload | SHA256 | Status |
|---|---|---|
| Original digest migration | `0c5b045228e1cc4cb57c68aeb5667b5e16db580da459bd64fba9b9cedc3d5aa5` | Prepared; saved evidence says undeployed |
| Atomic digest envelope | `8bcfbe101e87906685874d0bdf939fa6e40ca86f042f3c632c857a55f82f72c2` | Binds ledger96; lock5s/statement30s |
| Original lane migration | `bb2ffdcfc206cee2ef2879d26b9378775b8da9df7c0af26173590ccc07862451` | Prepared; saved evidence says undeployed |
| Atomic lane envelope | `9f35cb49b5d30d9ae9f2d1d9296832689927ac30fe785b6a03c66a13ccc7c77e` | Binds ledger97; lock5s/statement120s |

Both envelopes use15s idle-transaction and180s operator abort budgets, exact original-script ledger recording and no financial DML. Then deploy frozen `verify-play-purchase` JWTtrue, `create-play-order` JWTtrue, `play-payment-worker` JWTfalse, `sync-play-catalog` JWTfalse in that order. Worker authentication remains dedicated cron-secret verification. Expected ledger98 after only those two migrations. Fresh preflight compares full versions/source/ACL/index/dependencies, not just counts. Stop on drift/error/timeout/ambiguous outcome; no automatic retry or rollback.

All archive/member/current-source closures match fresh recheck in `evidence/frozen-payload-recheck.json`; exact original identities and deployment limits are in `../medveda-master-production-release/continuation/REMAINING-PLAY-DEPLOYMENT-APPROVAL-REQUEST.txt`. These are source archives, not hosted compiled ESZIP hashes. No new authorization is inferred from prior read approvals.

Seven local versions absent from the saved96 ledger are the two mandatory Play migrations and five separately scoped proposals: private token/privacy `20261126190100`, worker crash retry fences `20261127120000`, explicit test analytics isolation `20261127121000`, retention review-only `20261127131000`, admin policy fail-closed `20261127132000`. Do not blanket-push103 migrations. Do not deploy optional proposals or the pre-existing Razorpay compensation change without exact demonstrated need and separate review.

## Constraints and limits

A saved historical ledger contradiction remains: version `20260801` is named `razorpay_webhook_atomic_grant`, whereas local `20260801_auth_verified_identities.sql` has that version. Later folded/auth definitions and object-level checks must establish effective contracts; neither count96 nor version equality proves script parity. This is recorded provenance, not a newly demonstrated auth failure. Do not repair/reapply/rename the ledger automatically. The local-versus-saved-ledger comparison confirms the exact seven absent local versions rather than inferring absence from counts. See `evidence/local-vs-saved-ledger.json`.

Strong DDL locks on orders/payments/void-token indexes can block either payment provider. Historical lock tests establish only exercised lock behavior, not production downtime/load. G09 transition evidence precedes incompatible overload cutover. PB-01 blocks the prepared SQL verification runner even though the canonical source-contract checker passes. No database replay/concurrency test was newly run; source-bound historical SQL tests remain retained.

RLS/Storage/role/SECURITY DEFINER/grants/trigger/idempotency correctness is supported only where effective definitions or prior exact source-bound tests were reviewed. This audit does not independently recertify every effective hosted policy/table/function. No missing current production contract beyond saved evidence is invented. G05/G06 and postdeployment metadata/behavior remain explicit requirements.
