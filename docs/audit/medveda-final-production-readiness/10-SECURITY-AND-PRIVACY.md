# Security and privacy

**Local selected negative checks PASS. Production security gate BLOCKED.** No new exploitable cross-user vulnerability was demonstrated in this execution; this is not an absence-of-vulnerabilities certificate. Entry source hashes, cached Edge typing, auth/account/content/upload/Play ownership and Razorpay security regressions support only their exercised boundaries.

| Boundary | Evidence | Remaining acceptance |
| --- | --- | --- |
| Auth/session | Verified-token getUser helper, account epoch/race/recovery tests | Actual OTP/refresh/logout/revocation/account-deletion/session lifecycle and cross-account denial. |
| Admin/MFA | Authoritative RPC, admin types/tests; prepared missing-policy patch | Resolve SEC-ADMIN; deployed RLS/grants/AAL and singleton failure behavior. |
| User ownership/RPCs | Owner-scoped history/destination projections, selected real SQL and content-denial cases | Current effective hosted RLS/ACL/function owner/search-path and foreign/refunded-user behavior. |
| Payment-token privacy | Token-free current history projections; existing column-grant correction | SEC-TOKEN deployment/old-client/projection acceptance; RLS alone does not hide columns. |
| Paid content/Storage | Server entitlement before120s signed URL; paid offline false; negative tests | Actual bucket/privacy/ownership/expiry/native cleanup; signed URL remains usable until expiry. |
| Worker/service authority | Dedicated cron-secret source auth; production test-receipt denial | Current deployed identities/secret agreement/deadlines/recovery; JWTfalse does not mean public access. |
| Secrets | 2978 Git-visible files scanned; gzip archives decompressed; zero potential matches; values redacted; frozen member checks | Limited patterns only; ignored files/current advisories not covered. No universal secret-free/current-CVE assurance. |
| Privacy/deletion | Existing disclosures and delete-account rate-limit test; retention proposal review-only | Actual deployed policy/SDK/retention/deletion behavior and Data Safety truthfulness. No legal-period conclusion. |

Review all three privacy/admin/recovery proposals individually in report09. SEC-ADMIN concerns missing-policy conditions, not evidence that the live singleton is absent. Existing privacy grants can break old wildcard reads; do not deploy without transition review. WORKER-RETRY/RECOVERY-LEASE require protected-system approval. The all104fixture includes these proposals and does not show production already has them.

Retention review infrastructure may be deferred technically; that does not waive accurate retention/deletion disclosures or owner policy decisions. No destructive retention job/duration, account/customer deletion, permission loosening, dependency upgrade or financial implementation change was made. No fresh advisory service query was authorized/performed; pin/lock preservation does not prove current CVE absence.

Documentation consulted before any version-sensitive implementation: [Expo57](https://docs.expo.dev/versions/v57.0.0/) per mobile AGENTS.md and [Supabase changelog](https://supabase.com/changelog.md) per Supabase skill. No version-sensitive Supabase API/schema change was implemented; installed CLI was absent on PATH, and no guessed CLI operation was run. Owner restrictions override any generic skill deployment workflow.
