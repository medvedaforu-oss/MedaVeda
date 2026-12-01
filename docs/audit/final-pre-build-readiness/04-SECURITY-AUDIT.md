# Security and privacy audit

**No confirmed exploitable vulnerability was demonstrated within the inspected source, retained negative tests and current local checks. Production security is UNVERIFIED.** This is not a claim that the application has no vulnerabilities.

| Surface | Evidence | Limit / required acceptance |
|---|---|---|
| Authentication | Shared Edge helper verifies token with Auth `getUser`; AAL decoded only after verification. Current Edge types pass. | Deployed helper/config/auth policies and real session lifecycle G04/G05. |
| Admin privilege | Authoritative `am_i_admin` RPC; client generation/AAL guards; RLS enforcement required even if existing UI retained on transient background network failure. | Actual deployed RLS/ACL/AAL and browser behavior not newly exercised. |
| Owner data/RPCs | New shared RPCs use `auth.uid`, token-free projections, fixed search path, PUBLIC/anon revocations. Destination metadata is success/owner/course-bound. | Saved installed definitions verified Nov27; current production behavior still G05. |
| Sessions/account switching | Native per-generation random AES key in SecureStore, encrypted AsyncStorage blob and serialized publish; auth epoch/ownership cleanup guards. | Web dev uses plaintext storage. Native keystore/crash behavior unverified; no claim of authenticated-encryption integrity from CTR alone. No exploit shown. |
| Paid content/storage | Server entitlement/AAL before 120s signed note URL; paid offline admission false and legacy cleanup. | URL usable until expiry; actual buckets/policies/file availability/native cleanup not newly tested. |
| Payments/replay | Fresh Razorpay security/routing mock checks; Play owner/product/lane/Google bindings, test marker denial and proof-before-consume source. | Actual HMAC secrets, live modes and production worker/provider operation G06/G10–G12. |
| Worker/service boundary | Dedicated >=32-character cron secret and constant-time comparison; catalog writes require exact SKU/BUY/price approval; no JWT does not mean unauthenticated. | Deployed secret agreement, cron endpoint/package and operational delivery unknown. |
| Upload/PDF/quiz | Edge compilation; existing typed validation/auth hooks and retained PDF/quiz negative tests; public questions fetched without answer keys. | No live malicious-PDF attack, artifact sandbox test or deployed upload/grade recertification. |
| Secrets | Fresh limited pattern scan of2507 Git-visible inventory paths: exit0, no hits. Values never printed. Four frozen source archives' members match. | Ignored credential files are not publishable source; patterns do not cover every token/password format; binary archives not decompressed by this scan. No universal secret-free assertion. |
| Dependencies | 32 installed Expo-catalog dependency versions satisfy SDK ranges and lock versions. Historical offline npm audit reports show zero entries. | Offline advisory results do not establish current CVE absence. No new advisory service request or dependency upgrade. |

The requested vulnerability fields (severity, exact line, preconditions, demonstrated reproduction/impact, correction and release block) are in the central register for confirmed findings. PB-01 fails closed and is a tooling defect, not an authorization bypass. No speculative BOLA/SQL injection/WebView/receipt/webhook vulnerability is promoted to a confirmed finding without evidence.

Privacy inventory and corrected local copy explicitly distinguish production Play from non-Play Razorpay. Public policy availability, actual processors/SDK configuration, retention operations, deletion exceptions and accurate Data Safety require G07. In-app delete-account verifies identity and calls `erase_user_data` then Auth deletion, with rate limiting/idempotent retry; the website resource exists locally. This does not prove real deletion/retention behavior or legal compliance. Source wording about tax/retention periods is not an independently verified legal conclusion. No customer account was deleted.

Minimum security code changes: **NONE demonstrated**. Required evidence remains G04/G05/G06/G07 and applicable artifact/runtime gates. Do not deploy optional privacy/security migrations merely because they exist.
