# Referral fix summary

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

**REF-01 FIXED locally. REF-02 FIXED locally. REF-03 BLOCKED. Local Referral NO-GO. Production Referral NO-GO.**

Pending attribution now survives retryable outcomes, is bound to the authenticated owner, and retries on Home focus/foreground after restoration or restart. Provider-specific Referral screens, sharing and terms now disclose Google Play's zero checkout discount and zero Wallet redemption. All displayed benefit numbers still come from fetched settings.

The smallest REF-03 buyer-lock candidate deadlocked in four deterministic disposable probes (two Razorpay, two Play). It was not added to migrations or retained in any application database. The owner explicitly chose: **“Keep the protected boundary; report REF-03 blocked.”** Shared settlement and Wallet lock coordination remain unchanged. The original eligibility race remains a confirmed P1.

| Fresh verification | Result |
|---|---|
| Existing Node commands | 31/31 PASS |
| Existing SQL/concurrency groups | 27/27 PASS; 414 named assertions in nine suites |
| Existing Deno commands | 5/5 PASS, cached-only, no network permission |
| Original 52 custom scenarios | 48 PASS, 4 FAIL (all REF-03) |
| Original 12 defect reproductions | 8 now PASS; 4 REF-03 still FAIL |
| Other original 40 custom scenarios | All preserved PASS |
| Financial matrix | 21/21 PASS; exact baseline/after dictionary equality |
| New targeted client scenarios | 47/47 PASS; additional registration lifecycle 2/2 PASS |
| Additional boundary/security checks | 10/10 PASS; serial controls are not concurrency proof |
| Supplementary Node commands/typecheck | 8/8 Node commands PASS; TypeScript PASS |

Counts overlap: calculation rows and the 11 custom Node cases belong to the original 52; the 414 assertions belong to the 27 SQL groups. Do not add these as independent totals. Fresh evidence is under [evidence](evidence/); historical results remain under the parent audit directory.

Six actual specialist sessions A–F were started, with A/B/C initially parallel. Their runtimes lacked terminal/filesystem tools. All executable work ran through the lead; specialists independently reviewed supplied excerpts and results only. [Execution register](evidence/agent-execution-register.json).

All existing migration files, Edge Functions, SQL tests, financial configuration and selected database function bodies/ACLs are preserved. No balance repair, backfill, price/configuration update, backup, deployment, worker activation, purchase/refund or APK/AAB build was performed. Unauthorized production changes: **ZERO**.

See [changed files](EXACT-CHANGED-FILES.md), [REF-01](REF-01-VERIFICATION.md), [REF-02](REF-02-VERIFICATION.md), [REF-03](REF-03-CONCURRENCY-VERIFICATION.md), [financial results](FINANCIAL-REGRESSION-RESULTS.md), [preservation](PROTECTED-SYSTEM-PRESERVATION.md), [deployment disposition](PRODUCTION-DEPLOYMENT-APPROVAL.md), and [final verdict](FINAL-REFERRAL-GO-NO-GO.md).
