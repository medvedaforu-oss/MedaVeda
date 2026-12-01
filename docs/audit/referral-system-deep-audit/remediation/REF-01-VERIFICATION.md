# REF-01 verification

Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.

**FIXED locally.** Six original retryable-response reproductions failed before correction and pass after correction. No Referral qualification or financial rule changed.

Current backend contract was verified against `apply_referral_code(text)` in `20260927130000_batch3b_antifarming.sql:320` and the effective disposable function body/ACL. Successful/terminal responses are `success`, `invalid_code`, `self_referral`, `referrer_blocked`, `already_referred`, `too_late`, `already_purchased`, and `referrer_limit_reached`. Only these recognized statuses with a valid message permit clearing the matching pending attempt. `rate_limited`, `phone_not_verified`, `error`, temporary `disabled`, malformed/unknown results and thrown transport errors retain it. Permanently invalid codes stop retrying after the authoritative rejection.

Pending intent is saved before the registration network call, initially associated with normalized signup email. First matching authenticated recovery persists its UID. After binding, UID controls ownership, including when that owner's email changes. A foreign UID cannot claim it even using the same email. Auth epoch checks reject transitions during async work; repository session checks and an explicit Authorization header prevent a later SDK token lookup from submitting under a switched account. A per-request abort bounds attribution transport to 15 seconds without changing shared auth/payment transport. This timer is cleared in `finally`.

Serialized save/bind/clear operations compare a persisted generation as well as code/email/owner, so an old response cannot erase an identical replacement registration. In-flight attempts coalesce per UID, auth epoch and saved attempt. Home focus and foreground provide recovery after session restoration, restart, connectivity or verification recovery. There is no polling loop or new post-purchase qualification path.

| Required case | Fresh evidence/outcome |
|---|---|
| Temporary network failure | Retained; new service instance/restart retries successfully |
| Retryable backend response | Original rate_limited/phone_not_verified/error cases, twice each: six PASS; disabled/unknown also retained |
| Session restoration/application restart | Persisted store survives service reload and owner recovery |
| Registration interruption | Actual Register handler had saved code before interrupted remote response; next authenticated recovery applied once |
| Successful retry | Cleared only matching generation after success |
| Permanently invalid code | Cleared once; subsequent invocation makes no RPC |
| Duplicate retry | Concurrent client calls coalesce; eight actual DB calls separately yield one attribution and seven already_referred |
| Account switching | Switch during storage read makes no RPC; bound foreign UID cannot claim; late response cannot clear replacement |
| Logout | In-flight result suppressed on epoch change; persisted bound intent remains private to original UID |
| First-purchase boundary | Authoritative already_purchased is terminal; serial controls reject after first purchase through both providers; REF-03 race remains separately blocked |

[Before reproduction](evidence/before-independent-node.json), [fresh original client cases](evidence/independent-node.json), [47 targeted cases](evidence/targeted-node-results.json), [registration cases](evidence/registration-lifecycle-results.json), [Home lifecycle run](evidence/home-context-selftest.cjs.final.log), [DB boundary/security checks](evidence/boundary-security-results.json).

The actual installed Supabase SDK was exercised with a fake fetch transport: its session token lookup switched to account B while the outgoing explicit Authorization remained account A. No token or credential is logged. TypeScript, the original financial suites and final focused regressions pass. Agent A independently reviewed supplied source excerpts, without execution access, and found no blocking REF-01 issue.

Limits: device storage failure still preserves successful registration and warns that the code could not be saved; interruption recovery requires a successful local save. Unbound legacy records initially use the original email association; once claimed they use UID. Legacy concurrent attempts can still rely on server uniqueness. Epoch checks do not cancel an RPC already accepted for its original account. Actual email/OTP delivery, cross-device recovery and physical native flows remain unverified. These limits are not new qualification behavior.
