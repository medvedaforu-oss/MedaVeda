# Exact changed files

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

17 existing files changed: nine implementation files and 8 test files. Two new test files. Repository source fingerprints were taken before edits without copying source data.

| Existing file | Remediation change |
|---|---|
| `mobile-app/src/repositories/referralsRepository.ts` | Verify expected session UID, pin Authorization to that session, abort only the attribution request after 15 seconds; clear timer in finally. |
| `mobile-app/src/services/referralsService.ts` | Explicit authoritative terminal allowlist; retain retryable/unknown responses; owner/epoch checks and per-attempt in-flight coalescing. |
| `mobile-app/src/types/referral.ts` | Represent rate_limited and phone_not_verified RPC statuses. |
| `mobile-app/src/utils/pendingReferral.ts` | Serialize storage mutations; unique attempt generation; persistent owner binding; compare-and-clear. |
| `mobile-app/src/screens/auth/RegisterScreen.tsx` | Persist code before remote registration to survive interrupted response; no-code registration clears stale intent; preserve optional-storage warning. |
| `mobile-app/src/screens/home/HomeScreen.tsx` | Retry pending attribution on focus and foreground; remove listener on blur/unmount; preserve existing success alert. |
| `mobile-app/src/screens/referral/ReferralTermsScreen.tsx` | Provider/config-aware local terms and signup recovery wording; hosted terms no longer replace local restrictions; optional link only on Razorpay. |
| `mobile-app/src/screens/referral/ReferralScreen.tsx` | Provider-specific benefits, share payload and Wallet limitations; recheck program before sharing; disabled/error presentation. |
| `mobile-app/src/screens/terms/TermsScreen.tsx` | Change only Referral benefit paragraph and its provider import; preserve pre-existing owner legal/distribution work. |
| `mobile-app/scripts/remaining-audit-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |
| `mobile-app/scripts/wallet-terms-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |
| `mobile-app/scripts/wallet-expired-ui-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |
| `mobile-app/scripts/final-referral-persistence-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |
| `mobile-app/scripts/home-context-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |
| `mobile-app/scripts/medium-home-states-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |
| `mobile-app/scripts/low-recommendations-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |
| `mobile-app/scripts/master-payment-disclosures-selftest.cjs` | Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup. |

New tests:

- `mobile-app/scripts/referral-remediation-selftest.cjs` — 47 targeted client cases, including actual installed SDK header handling with a fake transport.
- `mobile-app/scripts/referral-registration-lifecycle-selftest.cjs` — interrupted registration and stale no-code intent.

New documentation/evidence is confined to this remediation directory, including the nine requested reports, prepared read-only acceptance SQL, rejected candidate experiment, raw logs/JSON, harnesses and source fingerprints. The complete artifact hash inventory is `evidence/artifact-sha256.json`.

No migration was added or edited. `evidence/ref03-candidate-NOT-APPROVED.sql` is rejected experimental evidence, **not a migration or deployment artifact**. Its function body was tested only in an ephemeral synthetic clone that was dropped.

The original persistence fixture incorrectly mocked RPC success as `{success:true}` with no authenticated UID. It now uses `{status:'success',message:...}`, UID/epoch and checks the saved generation in addition to code/email. Other test adapters supply the newly imported provider or AppState dependency. No financial SQL assertion changed. The supplementary payment disclosure test first failed because its provider import mock was missing; the retained initial log records that fixture failure, and the final run passes its unchanged disclosure assertions.

[Before fingerprints](evidence/before-sha256.json), [after fingerprints](evidence/after-sha256.json), [preservation result](evidence/source-preservation.json), [initial owner work](evidence/before-git-status.txt).
