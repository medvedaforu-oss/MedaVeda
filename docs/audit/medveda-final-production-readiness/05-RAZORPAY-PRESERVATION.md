# Razorpay preservation

**PASS for local preservation. Production financial acceptance: NOT VERIFIED.** Checkout, order creation, signature verification, webhook/inbox, capture, entitlement, refund, reversal and compensation source are unchanged against entry hashes. Existing provider routes remain intact. Fresh security/routing tests and retained snapshot/retry/settlement/REF03 reduced-compatibility evidence support the exercised contracts. No financial calculation difference was introduced or observed.

The generic preview APK still routes through non-Play Razorpay against the production backend. It is not an isolated payment sandbox and supplies no native Play acceptance evidence. Do not perform live transactions from it without separate authorization.

The retained expired-but-unreplaced null-refund compensation completion behavior remains separately tracked RECOVERY-LEASE. It does not issue a refund or grant in that branch; the minimal proposed expiry predicate and protected-impact review are in [owner requests](13-EXACT-OWNER-APPROVAL-REQUESTS.md). The mixed worker migration and already-dirty local compensation worker were not changed or deployed. Do not silently include them with Play or REF03.

[Preservation hashes](evidence/preservation.json); [accepted reduced financial evidence](../referral-system-deep-audit/remediation/MINIMUM-PRODUCTION-DEPLOYMENT-RESOLUTION.md). No checkout disablement, worker pause, provider operation, refund or record edit occurred.
