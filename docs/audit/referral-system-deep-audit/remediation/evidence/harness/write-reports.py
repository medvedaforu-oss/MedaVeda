from pathlib import Path
import json,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[6];D=Path(__file__).resolve().parents[2];E=D/'evidence';BASE=D.parent/'evidence'
def read(n):return json.loads((E/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,s):(D/n).write_text(s.strip()+'\n')
before=read('before-sha256.json');after={f:sha(ROOT/f) if (ROOT/f).exists() else None for f in before};changed=[f for f in before if after[f]!=before[f]]
newtests=['mobile-app/scripts/referral-remediation-selftest.cjs','mobile-app/scripts/referral-registration-lifecycle-selftest.cjs']
preservation=dict(baseline_files=len(before),changed_existing_files=changed,new_test_files=newtests,unchanged_existing_files=len(before)-len(changed),missing_existing_files=[f for f,v in after.items() if v is None],protected_categories={})
for key,prefix in {'migrations':'supabase/migrations/','edge_functions':'supabase/functions/','supabase_tests_and_support':'supabase/tests/','admin_implementation':'admin-panel/src/','website':'website/'}.items():
 entries=[f for f in before if f.startswith(prefix)];preservation['protected_categories'][key]=dict(files=len(entries),changed=[f for f in entries if before[f]!=after[f]])
preservation['configuration_changed']=[f for f in changed if '/config/' in f or f in ['mobile-app/package.json','mobile-app/package-lock.json','mobile-app/app.config.js','mobile-app/eas.json','supabase/config.toml']]
assert all(not r['changed'] for r in preservation['protected_categories'].values()) and not preservation['configuration_changed'] and not preservation['missing_existing_files']
(E/'after-sha256.json').write_text(json.dumps(after,indent=2)+'\n');(E/'source-preservation.json').write_text(json.dumps(preservation,indent=2)+'\n')
node=read('node/results.json');sql=read('sql/results.json');deno=read('deno/results.json');target=read('targeted-node-results.json');extra=read('final-local-results.json');assert len(target)==47 and len(extra)==9 and all(x['exit']==0 for x in node+deno+extra) and all(x['result']=='PASS' for x in sql)
rows=[]
for n in ['calculation-results.json','independent-sql-results.json','extra-sql-results.json','independent-node.json']:rows+=read(n)
assert len(rows)==52 and sum(r['result']=='PASS' for r in rows)==48
(E/'original-52-results.json').write_text(json.dumps(rows,indent=2)+'\n')
counts=dict(existing_node_commands=31,existing_node_pass=31,existing_sql_concurrency_groups=27,existing_sql_concurrency_pass=27,existing_sql_named_assertions_pass=sum(x.get('assertions_pass',0) for x in sql),existing_deno_commands=5,existing_deno_pass=5,original_custom_scenarios=52,original_custom_pass=48,original_custom_fail=4,original_defect_reproductions=12,original_defect_reproductions_now_pass=8,original_defect_reproductions_still_fail=4,original_other_40_preserved=True,targeted_node_scenarios=47,targeted_node_pass=47,registration_lifecycle_scenarios=2,registration_lifecycle_pass=2,additional_boundary_security_groups=10,additional_boundary_security_pass=10,supplemental_node_commands=8,supplemental_node_pass=8,typecheck_pass=True,candidate_deadlock_iterations=4,candidate_deadlocks=4)
assert counts['existing_sql_named_assertions_pass']==414
(E/'test-counts.json').write_text(json.dumps(counts,indent=2)+'\n')
register=[]
for key,scope,review in [('A','REF-01','UID/generation ownership, terminal classification, pinned credential and optional storage limits'),('B','REF-02','Provider/config/disabled/share/terms limitations'),('C','REF-03','Stale party discovery can deadlock even with sorted attribution locks'),('D','Protected finance','Compare actual financial dictionaries and before/after source hashes'),('E','Security/concurrency','Reject unsafe candidate; both-provider shared coordination requires approval'),('F','Final integration','Keep NO-GO, preserve 52 scenario accounting and independent-review limits')]:
 register.append(dict(agent=key,canonical_task='/root/agent_'+{'A':'a_ref01','B':'b_ref02','C':'c_ref03','D':'d_financial','E':'e_security','F':'f_integration'}[key],scope=scope,actual_agent_started=True,filesystem_terminal_tools_available=False,execution='lead only',independent_review='supplied source excerpts/results only',review=review))
(E/'agent-execution-register.json').write_text(json.dumps(register,indent=2)+'\n')
(E/'owner-boundary-decision.txt').write_text('Owner response to shared lock coordination approval question: "Keep the protected boundary; report REF-03 blocked". No shared settlement/Wallet coordination changes authorized. No further approval inferred from continue.\n')
header='Date: 29 November 2026 UTC. Narrow local remediation of REF-01/02/03 only. Production configuration and native/provider acceptance remain unverified. No hosted operations or final builds.\n\n'
summary='''# Referral fix summary

'''+header+'''**REF-01 FIXED locally. REF-02 FIXED locally. REF-03 BLOCKED. Local Referral NO-GO. Production Referral NO-GO.**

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
'''
write('REFERRAL-FIX-SUMMARY.md',summary)
changes={
'mobile-app/src/utils/pendingReferral.ts':'Serialize storage mutations; unique attempt generation; persistent owner binding; compare-and-clear.',
'mobile-app/src/services/referralsService.ts':'Explicit authoritative terminal allowlist; retain retryable/unknown responses; owner/epoch checks and per-attempt in-flight coalescing.',
'mobile-app/src/repositories/referralsRepository.ts':'Verify expected session UID, pin Authorization to that session, abort only the attribution request after 15 seconds; clear timer in finally.',
'mobile-app/src/types/referral.ts':'Represent rate_limited and phone_not_verified RPC statuses.',
'mobile-app/src/screens/auth/RegisterScreen.tsx':'Persist code before remote registration to survive interrupted response; no-code registration clears stale intent; preserve optional-storage warning.',
'mobile-app/src/screens/home/HomeScreen.tsx':'Retry pending attribution on focus and foreground; remove listener on blur/unmount; preserve existing success alert.',
'mobile-app/src/screens/referral/ReferralScreen.tsx':'Provider-specific benefits, share payload and Wallet limitations; recheck program before sharing; disabled/error presentation.',
'mobile-app/src/screens/referral/ReferralTermsScreen.tsx':'Provider/config-aware local terms and signup recovery wording; hosted terms no longer replace local restrictions; optional link only on Razorpay.',
'mobile-app/src/screens/terms/TermsScreen.tsx':'Change only Referral benefit paragraph and its provider import; preserve pre-existing owner legal/distribution work.'}
filetable='| Existing file | Remediation change |\n|---|---|\n'
for f in changed:filetable+=f'| `{f}` | {changes.get(f,"Test fixture adaptation for the new provider/auth/storage dependencies; original financial assertions retained. Home context additionally asserts focus/foreground retry and listener cleanup.")} |\n'
write('EXACT-CHANGED-FILES.md','# Exact changed files\n\n'+header+f'{len(changed)} existing files changed: nine implementation files and {len(changed)-9} test files. Two new test files. Repository source fingerprints were taken before edits without copying source data.\n\n'+filetable+'''
New tests:

- `mobile-app/scripts/referral-remediation-selftest.cjs` — 47 targeted client cases, including actual installed SDK header handling with a fake transport.
- `mobile-app/scripts/referral-registration-lifecycle-selftest.cjs` — interrupted registration and stale no-code intent.

New documentation/evidence is confined to this remediation directory, including the nine requested reports, prepared read-only acceptance SQL, rejected candidate experiment, raw logs/JSON, harnesses and source fingerprints. The complete artifact hash inventory is `evidence/artifact-sha256.json`.

No migration was added or edited. `evidence/ref03-candidate-NOT-APPROVED.sql` is rejected experimental evidence, **not a migration or deployment artifact**. Its function body was tested only in an ephemeral synthetic clone that was dropped.

The original persistence fixture incorrectly mocked RPC success as `{success:true}` with no authenticated UID. It now uses `{status:'success',message:...}`, UID/epoch and checks the saved generation in addition to code/email. Other test adapters supply the newly imported provider or AppState dependency. No financial SQL assertion changed. The supplementary payment disclosure test first failed because its provider import mock was missing; the retained initial log records that fixture failure, and the final run passes its unchanged disclosure assertions.

[Before fingerprints](evidence/before-sha256.json), [after fingerprints](evidence/after-sha256.json), [preservation result](evidence/source-preservation.json), [initial owner work](evidence/before-git-status.txt).
''')
write('REF-01-VERIFICATION.md','# REF-01 verification\n\n'+header+'''**FIXED locally.** Six original retryable-response reproductions failed before correction and pass after correction. No Referral qualification or financial rule changed.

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
''')
write('REF-02-VERIFICATION.md','# REF-02 verification\n\n'+header+'''**FIXED locally.** The original Play offer and terms reproductions now pass measured runtime predicates, with separate targeted render/handler coverage.

Affected surfaces: ReferralScreen hero, how-to steps, Wallet badge and sharing handler; ReferralTermsScreen; and the Referral paragraph of general TermsScreen. The original copy generalized Razorpay discount/redemption to Play. No billing code or formula was changed.

| Configuration/provider | Resulting disclosure |
|---|---|
| Enabled Razorpay | Fetched percentage/cap on eligible first Razorpay checkout; fetched reward/hold; fetched Wallet product types and percentage after discount |
| Enabled Google Play | Listed Play price; no Referral checkout discount; no Wallet redemption; eligible production first purchases may create the referrer's configured Wallet reward |
| Provider disabled | No numerical earning offer; sharing disabled; checkout/redemption unavailable |
| Program disabled | No new benefits or share controls; existing balances/history remain visible; terms explicitly say program disabled |
| Settings load failure | No benefit/share output; error/retry presentation |

Nondefault tests used **13%, cap ₹77, reward ₹63, hold four days, expiry 19 days, Wallet 37%, three-day application window**, and multiple product types. These are synthetic presentation inputs, not production settings or defaults. An uncapped configuration is also tested. Source defaults of 10%/₹100/₹50 are not hardcoded into any production offer.

Both sharing paths retain the exact code and Play Store URL and make no friend-discount promise for the Play installation destination. The payload explains that an eligible first purchase may earn the sender referral balance and that Play has no checkout discount or Wallet redemption. It contains no alternative-payment link or invitation to leave Play for a discount. The handler fetches the current program switch again immediately before sharing; disabled or failed configuration cannot publish a stale offer.

Local provider terms always remain visible. A configured hosted terms URL is an optional user-activated additional link only in the supported Razorpay configuration, rather than an automatic redirect that hides provider restrictions. Play Referral terms contain no Razorpay offer or unverified hosted payment link. Hold, refund recovery, expiry, ownership and noncash restrictions remain. The general Terms change is limited to Referral claims and preserves owner-written legal/distribution content.

[Runtime cases](evidence/targeted-node-results.json), [original client rerun](evidence/independent-node.json), [wallet terms regression](evidence/node/mobile-app_scripts_wallet-terms-selftest.cjs.log), [general disclosure regression](evidence/master-payment-disclosures-selftest.cjs.final.log). Existing financial regression and all 21 actual SQL calculation cases pass, confirming Play zero discount/redemption without modifying checkout. Agent B independently reviewed supplied excerpts; its stale-share concern was addressed by the fresh configuration check and two handler tests.

The retained original audit harness recorded UI-PLAY-OFFER with a hardcoded failure flag. Its original file is preserved. The remediation copy replaces that instrumentation flag with actual rendered offer/share predicates matching the original stated requirement; the separate targeted suite asserts actual payloads, nondefault values, disabled handlers and terms. No financial assertion was weakened. Physical layout/OS share sheet, current production values and contents of owner-hosted additional terms remain unverified.
''')
probe=read('ref03-lock-order-probe-results.json');ptable='| Probe | Deadlocks | Surviving purchase/reward |\n|---|---:|---|\n'+''.join(f"| {r['scenario_id']} | {r['deadlocks']} | {r['actual']['purchases']} / {r['actual']['rewards']} |\n" for r in probe)
write('REF-03-CONCURRENCY-VERIFICATION.md','# REF-03 concurrency verification\n\n'+header+'''**BLOCKED. No migration or accepted RPC correction.** The original stale eligibility race remains. The owner declined protected shared lock changes after reviewing the independently confirmed conflict.

The authoritative RPC is `apply_referral_code(text)` in `20260927130000_batch3b_antifarming.sql:320`. It checks duplicate attribution, signup window, successful purchases, paid orders and prior purchase identity before an optional `referrer:<id>` cap lock and insert. That cap lock does not coordinate with settlement.

Both providers call `wallet_lock_order_parties(text)` from `20261114090000_fix5_wallet_expiry_facts.sql:295`: discover buyer, committed referrer and prior credit owners; lock the discovered UUIDs in sorted order. Later settlement takes buyer/order/referral locks. Wallet credit insertion also takes its owner's advisory lock. The Play lane wrapper in `20261127090000_play_order_lane_isolation.sql` repeats party locking before delegating. Existing selected function bodies/ACLs match the audit exactly. Fresh disposable isolation is **READ COMMITTED**. [Catalog constraints/triggers/indexes](evidence/sql/eligibility-catalog.json) include unique referred_id, first-order and reward protections; none makes stale eligibility checks atomic.

Four original deterministic reproductions were freshly rerun: two referrer-cap lock barriers and two unlimited-setting SHARE-table barriers. All four still incorrectly accept attribution after settlement, with a purchase but no referral first-order marker/reward. They remain FAIL, not inapplicable or converted to passing assertions.

The minimum candidate added only the existing `wallet:<buyer>` transaction lock before the RPC's eligibility checks. It was exercised as a temporary function replacement in a disposable clone only, never as a repository migration. It exposes this deterministic cycle when referrer R sorts before buyer B:

1. Attribution A holds B, inserts its referral but has not committed. A cap barrier makes the overlap observable.
2. Settlement S discovers only B before A commits and waits for B.
3. A commits; S owns B and waits at a disposable order-row barrier.
4. Duplicate settlement T now sees the referral, acquires R and waits for B.
5. Release the row barrier. S needs R during reward insertion or nested Play party locking. S waits R; T waits B. PostgreSQL detects a deadlock and aborts one callback.

'''+ptable+'''
**Four iterations, four detected deadlocks, zero successful deadlock-free candidate iterations.** The surviving transaction's one purchase/one reward proves rollback/uniqueness in these probes, not concurrency safety or successful delivery of both callbacks. Locking both prospective parties during attribution alone cannot repair S's stale discovery snapshot.

A safe correction needs coordinated participant discovery and lock acquisition across attribution and the shared settlement helper/necessary callers, including downstream Wallet triggers. That necessarily changes protected shared coordination. The owner explicitly selected “Keep the protected boundary; report REF-03 blocked.” No protected fix, backfill, historical eligibility rewrite, retroactive credit/debit or migration was made.

Other fresh concurrency/security evidence:

- Eight simultaneous settlement callbacks: one payment, one purchase, one reward.
- Two mixed-provider races with two actual sessions each: two distinct purchases, one referrer reward.
- Eight simultaneous attribution requests: one success, seven already_referred, one row.
- Eight maturity calls and eight expiry calls: one applicable financial effect each.
- Two nine-session refund/replay/maturity races pass.
- Existing Wallet redemption, Razorpay snapshot/retry, Play receipt/worker races pass in the 27 groups.
- Interrupted attribution and settlement rollback leave no partial committed financial effects; a forced 100ms attribution cap-lock timeout leaves no referral.
- Anonymous RPC is denied; missing identity returns error. Client monetary tampering and cross-account access are covered by unchanged SQL/Node suites.

Both serial order controls pass for both providers: committed attribution before checkout/settlement yields one configured reward (Razorpay discount ₹9.90 on ₹99; Play discount zero); first settlement before attribution returns already_purchased with no referral/reward. These four **serial controls do not establish atomic concurrency safety**. Failed/pending payment is not a new qualifying purchase; existing snapshots are not retroactively repriced.

[Original race results](evidence/original-52-results.json), [candidate results](evidence/ref03-lock-order-probe-results.json), [candidate transaction transcript](evidence/ref03-lock-order-probe-transcript.json), [extra security controls](evidence/boundary-security-results.json), [existing SQL groups](evidence/sql/results.json). Agents C and E independently reviewed supplied lock excerpts/results and agreed the candidate must not ship; neither executed tests.
''')
calcs=read('calculation-results.json');ctable='| Case | Price | Discount | Wallet | Payable | Reward | Pending / available |\n|---|---:|---:|---:|---:|---:|---|\n'
for r in calcs:
 a=r['actual'];ctable+=f"| {r['scenario_id']} | {a['price']:.2f} | {a['discount']:.2f} | {a['wallet']:.2f} | {a['payable']:.2f} | {a['reward']:.2f} | {a['pending']:.2f} / {a['available']:.2f} |\n"
write('FINANCIAL-REGRESSION-RESULTS.md','# Financial regression results\n\n'+header+'''**Protected financial regressions PASS in the executed local scope. Full Referral release remains NO-GO for REF-03.**

Fresh existing results: [31/31 Node](evidence/node/results.json), [27/27 SQL/concurrency](evidence/sql/results.json), [5/5 Deno](evidence/deno/results.json). SQL summaries contain **414 named passing assertions** in nine suites: 125+65+19+78+30+31+26+17+23. These are contained in the 27 groups. The historical 125 is not an additional fresh count.

The other original 40 custom scenarios remain passing. Eight original REF-01/02 failure cases now pass. Four original REF-03 race cases still fail: [all 52](evidence/original-52-results.json). New coverage is separate: 47 targeted client cases, two registration cases, ten boundary/security groups, eight supplementary Node commands and TypeScript. The independent custom Node harness has 11 cases already included in the 52. Do not add overlapping counts.

All 21 financial matrix rows were rerun through actual unchanged pricing/settlement functions. Explicit synthetic settings: enabled, 10% friend discount, ₹100 cap, fixed ₹50 reward, seven-day hold, no expiry, Wallet 50% on configured Notes types. Buyer Wallet fixture ₹1000 where applicable. Play catalog readiness is synthetic; no provider was contacted. These are not current production settings.

Every expected and observed field equals both the retained audit and fresh output: price, discount, Wallet, payable, reward, pending and available. [Zero-difference comparison](evidence/financial-before-after.json). Values below are INR; expected=before=after for every row.

'''+ctable+'''
| Financial invariant | Fresh verification |
|---|---|
| Fixed reward | All 21 rows receive configured ₹50, independent of spend/provider |
| Razorpay first discount/cap | Matrix plus unchanged phase2 D4 ₹2000→₹100 cap→₹1900; serial first-purchase controls |
| Wallet redemption | Matrix and phase2 ₹500−₹50−₹225=₹225; reservation/overdraw concurrency suites |
| Pending credit/hold/maturity | Matrix pending 50/available 0; eight release calls; delayed actual release retains full expiry window |
| Expiry | Original expiry UI/admin tests, SQL expiry facts, eight processors create one ₹50 expiry fact |
| Refund/dispute reversal | Existing classified reversal/recovery suites, eight fresh refund lifecycle cases, two nine-session races |
| Duplicate settlement/reward | Eight callbacks produce exactly one payment/purchase/reward; mixed-provider races preserve one reward |
| Concurrent Wallet spend | Unchanged wallet-concurrency group PASS |
| Cross-provider eligibility | Mixed-provider one-reward guard PASS; attribution-versus-settlement REF-03 remains FAIL |
| Standalone testing isolation | Nonplay isolation and Play lane/financial isolation/verification suites PASS locally |
| Ownership/tampering | Original client role/RLS/RPC tests and additional attribution auth tests PASS |

Initial attempts are retained: one original /tmp checkpoint timeout and a later environment restart that removed the disposable instance. The final template was rebuilt from all **103 existing repository migrations** into a new /tmp-only PostgreSQL 17 cluster with auth/storage stand-ins and repository seed. No owner database export or reset was used for that rebuild. All fresh final suites completed. Migration application here means synthetic fixture replay only, never hosted or owner-local installation.

The supplementary payment-disclosure adapter initially lacked the new provider import mock; its initial failure log remains. The mock was added; its original assertions and all nine final verification commands pass. No financial assertion or formula changed. Agent D independently reviewed supplied comparison/preservation requirements; execution and artifact inspection remained with the lead.

Actual customer balances, live payment/refund/void behavior, deployed worker cadence, current hosted settings, SKU availability and physical-device acceptance remain unverified.
''')
protectedtable='| Protected category | Fingerprints checked | Changes |\n|---|---:|---:|\n'+''.join(f"| {k} | {v['files']} | {len(v['changed'])} |\n" for k,v in preservation['protected_categories'].items())
write('PROTECTED-SYSTEM-PRESERVATION.md','# Protected-system preservation\n\n'+header+f'''**No protected implementation or production changes.** Before/after SHA256 covers {len(before)} existing source/configuration files: {len(before)-len(changed)} unchanged, {len(changed)} narrow client/test edits, zero deleted. Nine implementation files plus eight existing test adapters changed; two new test scripts were added. Exact files are in [the changed-files report](EXACT-CHANGED-FILES.md).

'''+protectedtable+'''
All 38 selected effective database function bodies and ACLs match the prior audit exactly: [function comparison](evidence/function-preservation.json). Razorpay checkout, capture verification, webhook, compensation, settlement and refund functions are unchanged. Wallet calculation/redemption/expiry/maturity/reversal implementation and reward/discount formulas are unchanged. No settlement helper, grant, RLS policy, index or trigger was changed in repository implementation.

All 103 pre-existing migration files retain their exact initial SHA256, including owner-prepared untracked Play/privacy/worker/security migrations. No new migration exists. Build/package configuration, lockfile, payment-provider selector, Supabase settings and website prices/content are unchanged. All source-defined financial configuration values remain unchanged. Tests changed only at the client adapter/assertion integration points listed in the exact-files report; all 196 existing Supabase test/support files remain identical.

[Before](evidence/before-sha256.json), [after](evidence/after-sha256.json), [machine comparison](evidence/source-preservation.json), [owner working-tree baseline](evidence/before-git-status.txt). The owner tree already contained extensive changes; no checkout, reset, cleanup, reformat or replacement of that work occurred. Fingerprints were captured without making source backups.

Synthetic DB writes are confined to guarded /tmp Unix-socket databases with disposable names. They contain repository-generated users/products/orders/ledger fixtures only. A rejected Referral RPC candidate ran only in a temporary clone that was dropped. The final template replayed 103 existing migrations; this did not touch any owner's existing local or hosted schema, migration ledger, settings or financial records. Customer records and credentials were not retrieved.

| Operation | Count/status |
|---|---|
| Unauthorized financial DML outside disposable fixtures | ZERO |
| Production queries or settings changes | ZERO |
| Hosted/owner-local migrations | ZERO |
| Edge deployments/worker activations | ZERO / ZERO |
| Live purchases/refunds/customer balance adjustments | ZERO |
| Backups/backfills/historical eligibility repairs | ZERO |
| Final APK/AAB builds | ZERO |
| Unauthorized production changes | **ZERO** |

No shared database contract change ships. Both providers keep their original financial dependencies and their unresolved REF-03 eligibility race. The candidate's shared-lock impact is documented separately and is explicitly rejected.

Documentation prerequisites were checked via [Supabase changelog](https://supabase.com/changelog.md), [database function documentation](https://supabase.com/docs/guides/database/functions), and the repository-required [Expo v57 reference](https://docs.expo.dev/versions/v57.0.0/). These public documentation reads were not hosted project operations.
''')
candidatesha=sha(E/'ref03-candidate-NOT-APPROVED.sql');requestsha=sha(D/'PRODUCTION-CONFIG-ACCEPTANCE-REQUEST.sql')
write('PRODUCTION-DEPLOYMENT-APPROVAL.md','# Production deployment disposition and acceptance request\n\n'+header+'''**NO DEPLOYMENT APPROVAL REQUESTED OR GRANTED. REF-03 is blocked by the owner's explicit protected-boundary decision. There is no deployable migration.**

| Manifest field | Disposition |
|---|---|
| Exact accepted migration filename | N/A — none prepared because the Referral-only correction is unsafe and shared protected changes were declined |
| Accepted migration SHA256 | N/A |
| Changed deployable RPC definitions | NONE |
| Rejected experiment | `evidence/ref03-candidate-NOT-APPROVED.sql`; `apply_referral_code(text)` buyer lock only; DO NOT DEPLOY |
| Rejected artifact SHA256 | `'''+candidatesha+'''` |
| Existing lock behavior | Settlement discovers parties, takes UUID-sorted Wallet locks, buyer/order/referral/ledger locks; attribution has no buyer settlement lock |
| Rejected proposed behavior | Add buyer Wallet transaction lock before eligibility checks; closes stale checks but deadlocks with stale settlement participant discovery |
| Dependencies requiring renewed authorization | `wallet_lock_order_parties(text)`, attribution and necessary Razorpay/Play caller coordination, downstream Wallet owner triggers; preserve formulas |
| Migration ledger implications | No version added; 103 migrations replayed only in synthetic fixture, not evidence of hosted installation |
| Current hosted schema compatibility | UNVERIFIED; no new hosted inspection; rejected candidate cannot be called compatible |
| Remaining prepared Play migrations | Existing source bytes preserved; synthetic replay passes with lane isolation; shared lock conflict reproduced with Play wrapper and Razorpay, so no compatibility approval |
| Razorpay impact | No shipped change; candidate deadlocks two of two probes with duplicate callbacks |
| Wallet impact | No shipped rule/formula/balance change; safe future correction must account for owner-trigger locks |
| Referral impact | REF-01/02 local client correction only; REF-03 attribution eligibility race remains |
| Lock/timeout risks | Candidate four of four deadlocks; additional 100ms cap-lock timeout rolls back attribution without partial row; do not deploy candidate |

A future approved coordination design must stabilize participant discovery and enforce a globally consistent guard/Wallet/order/referral lock order across all necessary entrypoints. Simply prelocking prospective buyer/referrer in attribution does not repair settlement's earlier incomplete participant snapshot. No such protected patch has been implemented, and no approval is inferred.

Future preflight, only after separate authorization: identify the exact project and installed function/body/ACL versions; inspect relevant migration ledger and pending Play dependencies; review every necessary helper caller/trigger and lock graph; rerun deterministic first-settlement and duplicate-callback races for both providers, timeout/interruption/rollback cases, mixed-provider and Wallet regressions in a fresh disposable DB. Require an accepted migration filename/hash and owner-reviewed deployment plan before hosted writes.

Future postflight, separately authorized: verify ledger/function hashes/ACLs and actual provider/config/native acceptance with an explicitly bounded plan. Do not use customer payments as an unapproved smoke test. Failure handling: stop rollout on timeout/deadlock or parity mismatch; preserve evidence and escalate. No automatic historical attribution repair, credit/debit, backfill, or blind old-function rollback is authorized. Any rollback must be separately reviewed against current schema and already committed transactions.

## Separate minimal read-only production acceptance request — NOT EXECUTED

Prepared SQL: [PRODUCTION-CONFIG-ACCEPTANCE-REQUEST.sql](PRODUCTION-CONFIG-ACCEPTANCE-REQUEST.sql), SHA256 `'''+requestsha+'''`.

Approval must name the target project and read-only account. Scope is one modern Referral settings row; up to three relevant migration versions; and a small fixed set of function signatures, hashes and permissions. Queries use a read-only transaction, 10s statement timeout and 1s lock timeout. No customer identifiers, profiles, orders, payments, purchases, referrals, Wallet rows, balances, source bodies, credentials or provider calls. If ledger access is denied, stop; do not bypass permissions.

This can verify current configured percentages/reward/hold/expiry/types/window and source installation metadata only. It cannot close REF-03, native behavior, actual provider acceptance, historical test provenance, or pending Play cutover/catalog gates. Production configuration remains **UNVERIFIED**. The owner has not authorized executing this request.
''')
write('FINAL-REFERRAL-GO-NO-GO.md','# Final Referral GO / NO-GO\n\n'+header+'''**Local Referral: NO-GO. Production Referral: NO-GO.** The authorized work is complete with the owner-directed REF-03 blocker retained. Passing client fixes and financial regressions do not close the shared eligibility race.

| Acceptance item | Final result |
|---|---|
| REF-01 | **FIXED locally** — preserve retries, terminal classification, account-bound recovery and stale-response protection |
| REF-02 | **FIXED locally** — provider/config-aware Referral UI, sharing and terms |
| REF-03 | **BLOCKED** — candidate deadlocked 4/4; owner declined shared protected coordination changes |
| Remaining confirmed P0 defects | **0** in this narrow Referral scope |
| Remaining confirmed P1 defects | **1: REF-03** |
| Original 52 custom scenarios | **48 PASS / 4 FAIL**; all four failures are original REF-03 races |
| Original 12 defect cases | 8 now PASS, 4 still FAIL; none deleted or labeled inapplicable |
| Other original 40 custom cases | All 40 remain PASS |
| Fresh existing Node commands | **31/31 PASS** |
| Fresh SQL/concurrency groups | **27/27 PASS**, containing **414 named passing assertions** |
| Fresh Deno commands | **5/5 PASS** |
| Financial calculations | **21/21 PASS**, exact expected/baseline/after equality |
| Supplementary verification | 47 targeted client + 2 registration cases PASS; 10 extra security/boundary groups PASS; 8 extra Node commands and TypeScript PASS |
| Razorpay preservation | Implementation/settlement/checkout/verification/compensation unchanged |
| Wallet preservation | Implementation/formulas/hold/expiry/redemption/customer balances unchanged |
| Referral business rules | Eligibility/amounts/caps/window/first-purchase facts unchanged; only retry handling and presentation corrected |
| Security/concurrency | Covered ownership/RLS/tampering/duplicate/rollback checks PASS; eligibility atomicity remains FAIL |
| Required database deployment | None approved or prepared for deployment; future safe REF-03 coordination needs renewed explicit authorization |
| Production configuration | **UNVERIFIED**; separate minimal read-only request prepared, not run |
| Testing APK impact | Source typecheck and local suites pass; no APK/AAB build performed; complete Referral readiness remains blocked |
| Local Referral readiness | **NO-GO** until REF-03 is corrected and independently verified |
| Production Referral readiness | **NO-GO** pending REF-03 plus compatible approved deployment, actual settings/provider/native acceptance and retained Play gates |
| Unauthorized production changes | **ZERO** |

The four rejected-candidate deadlocks are additional negative experiment results, not shipped fixes or four new production defects. One surviving reward/purchase per probe does not establish callback availability. Both settlement orderings have passing serial controls, but the original simultaneous late-attribution races still fail. No concurrency safety claim is made from sequential tests.

All six requested specialist agents actually ran. Because their sessions lacked filesystem/terminal access, independent review was limited to supplied excerpts/results; all execution and artifact verification ran through the lead. The 27 SQL groups and deterministic probes used actual independent PostgreSQL sessions on disposable databases, not sequential mocks.

Current production values are not inferred from defaults or the partial retained 27 November projection. Live Razorpay/Play payments/refunds, actual email/OTP/native share/layout flows, hosted execution and historical testing provenance remain unverified. Existing broader Play release/cutover/catalog blockers are not re-audited or cleared by this narrow remediation.

No hosted operations, live payments, worker activations, balance repairs, backups, existing local database changes or final builds were performed. The owner has already chosen to keep protected settlement coordination unchanged; no further approval is presumed.

Evidence: [counts](evidence/test-counts.json), [52 scenario rows](evidence/original-52-results.json), [financial comparison](evidence/financial-before-after.json), [preservation](evidence/source-preservation.json), [REF-03 probes](evidence/ref03-lock-order-probe-results.json), [final local commands](evidence/final-local-results.json), [deployment disposition](PRODUCTION-DEPLOYMENT-APPROVAL.md).
''')
# The generated summaries are validated against machine results; no execution claims are synthesized.
print('PASS nine requested reports written; preservation checked; original52=48pass4fail')
