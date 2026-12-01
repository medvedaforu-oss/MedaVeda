# Security and concurrency audit

Audit date: 29 November 2026 UTC. Scope: Referral only, including its existing Wallet and payment dependencies. Implementation, customer balances, running local DB data, production records/settings, workers, migrations, product prices and INR 1/2 testing entries were not changed. No hosted query or provider call was initiated. Verdicts apply to the exact inspected working tree, including pre-existing uncommitted changes. PASS means the named local source/test scope passed; production acceptance is separate.

Effective public schema and functions are bound to [evidence/sql/function-contracts.json](evidence/sql/function-contracts.json): 38 relevant function bodies matched migration definitions. Anon/authenticated cannot execute pricing creation, settlement, balance-of-other-user, internal settler, credit-generation/reversal or worker helpers. Authenticated may call own code apply, quote, own masked history/Wallet; admin RPCs are callable but authorize am_i_admin internally. RLS and table permissions are still required together.

Profile guard protects ID, blocked/status/role/admin fields, email/phone/verification, referral code, course/year and created_at; latest definition `20260929100000_high_phone_change_rpc_and_notes_storage.sql:22`. Thus clients cannot extend the apply window by editing created_at. `apply_referral_code`uses auth.uid, not client chosen buyer. Direct Referral/Wallet/order/payment writes are denied. Admin settings/history actions require admin membership and configured MFA; require_mfa=false is not itself a privilege-bypass finding. Database constraints limit percentages/amounts/durations and settings changes are audited.

| Threat/invariant | Result | Evidence/limitation |
|---|---|---|
| Self-referral/duplicate attribution/other user code edits | PASS | phase 2/batch3/profile guard tests |
| Invalid code/white space/lowercase/rate-limit/cap | PASS serial server checks | phase 2/batch3; matrix applies lower case white space |
| Client monetary tampering/fake payments/direct credit | PASS covered cases | service-only ACL; Razorpay/Play mock negative; phase 2 client roles |
| Unauthorized history/cross-account receipt/privilege escalation | PASS covered cases | RLS masked RPCs; receipt ownership/parallel replay negative |
| First purchase attribution TOCTOU | FAIL REF-03 | Four deterministic reproductions: two cap-lock and two default-limit table-lock barriers |
| Duplicate callback/reward creation | PASS | 8 simultaneous settlements→1payment/1purchase/1reward |
| Mixed-provider first purchases | PASS one credit | 2 runs×2 sessions, different products→2purchases/1reward |
| Parallel registration code generation | PASS 64 synthetic profiles | unique NOT NULL crypto alphabet check; rare artificial collision retry unverified |
| Concurrent Wallet redemption | PASS | actual independent SQL connections; no overspending |
| Discount replacement/stale capture | PASS | discount-concurrency and Razorpay retry runners |
| Concurrent maturity/expiry | PASS | 8 sessions each; single financial effect |
| Refund/settlement and worker retry | PASS existing selected runners; see 08 extra scope | no hosted worker activation |
| Payment/grant persistence failure | PASS rollback and original token retry | play-settlement-concurrency-local.py |
| Test/prod isolation | PASS local candidate; deployed UNVERIFIED | full financial state comparisons; retained hosted drift |
| Circular referrals | Not prohibited beyond self by current documented policy | Optional abuse policy decision, not invented vulnerability |
| Duplicate accounts with new email/new phone | Residual documented abuse risk | hash guard catches returning normalized identity, not all new identities; verification off by default |
| Enumeration | Rate 10 nonempty attempts/hour; large crypto alphabet | No exhaustive production abuse attack; not claimed impossible |

Security verdict: FAIL for confirmed eligibility race; PASS for covered authorization/ledger controls; production security acceptance UNVERIFIED. No P0 unauthorized credit, negative balance or cross-user financial write was demonstrated. Source fingerprints/stand-in roles are not a substitute for hosted real-session RLS acceptance.

Fixtures and SQL statement transcripts are all synthetic. There were no attacks on production. Exact correction requires buyer eligibility serialization in Referral RPC, not weakening RLS or fiddling client amounts.
