from pathlib import Path
import json,re
R=Path('/home/ganeshp8545/AyurPulse');D=R/'docs/audit/referral-system-deep-audit';E=D/'evidence'
load=lambda f:json.loads((E/f).read_text())
suites=load('sql/results.json');node=load('node/results.json');deno=load('deno/results.json');customs=[('calculation-results.json',load('calculation-results.json')),('independent-sql-results.json',load('independent-sql-results.json')),('extra-sql-results.json',load('extra-sql-results.json')),('independent-node.json',load('independent-node.json'))]
rows=[]
for suite in suites:
 file=R/suite['log'];visible=E/'sql'/('visible-'+suite['scenario_id']+'.log')
 if visible.exists():file=visible
 source=R/'supabase/tests'/(suite['scenario_id']+'.sql');source_lines=source.read_text().splitlines() if source.exists() else []
 for i,l in enumerate(file.read_text().splitlines(),1):
  m=re.match('(PASS|FAIL)\\|([^|]+)\\|(.*)',l)
  if not m:
   raw=re.match(r'(PASS|FAIL)  (.+)',l)
   if raw:
    # Normalize original admin MFA display into the same record shape.
    m=re.match('(PASS|FAIL)\\|([^|]+)\\|(.*)',raw[1]+'|'+raw[2]+'|')
   else:continue
  name=m[2];sourceline=next((j for j,l in enumerate(source_lines,1) if name.replace("'","''") in l),None)
  # Dynamic RL cases share the case-generating predicate in the unchanged SQL.
  if sourceline is None:sourceline=next((j for j,l in enumerate(source_lines,1) if 'insert into rl_results values' in l),1)
  rows.append({'scenario_id':suite['scenario_id']+':'+name,'expected':name+'; unchanged SQL assertion predicate TRUE','actual':'Predicate TRUE' if m[1]=='PASS' else 'Predicate FALSE','expected_financial_values':name+'; see assertion source for complete expression','actual_financial_values':m[3] or 'Matches asserted values/condition; raw values not printed by original suite','result':m[1],'evidence':str(file.relative_to(R))+':'+str(i),'assertion_source':str(source.relative_to(R))+':'+str(sourceline)})
for file,records in customs:
 for r in records:rows.append({'scenario_id':r['scenario_id'],'expected':r.get('expected',{}),'actual':r.get('actual',{}),'expected_financial_values':r.get('expected',{}),'actual_financial_values':r.get('actual',{}),'result':r['result'],'evidence':'evidence/'+file})
(E/'scenario-index.json').write_text(json.dumps(rows,indent=2)+'\n')
text='''# Fresh test results

Audit date: 29 November 2026 UTC. All executable checks were local. No implementation file or existing test assertion was changed. Financial fixtures ran only in disposable databases under the audit's private /tmp PostgreSQL instance. The running Supabase database was not reset or modified. No hosted query, provider call, migration, deployment, worker activation or live transaction occurred.

Fresh results use different units and must not be added into a grand total:

- 31 existing Node commands: PASS. A preload guard denied real networking; provider/native dependencies were mocked.
- 27 existing SQL/concurrency command groups: PASS. Nine groups contain 414 individually named SQL assertions, all PASS. These 414 are included in the 27 groups.
- Five existing Deno commands: PASS, with cached-only imports and no network capability.
- 21 independent calculation scenarios: PASS. Seven prices were tested across Razorpay without Wallet, Razorpay with Wallet, and production-lane Play. Each used actual pricing/settlement RPCs and observed ledger/balance values.
- All custom scenarios together: 52 completed, 40 PASS and 12 FAIL. The 21 calculation scenarios are included in these 52. The twelve failures reproduce three distinct issues, not twelve defects: six pending-code probes (REF-01), two Play disclosure surfaces (REF-02), and four attribution races (REF-03).

The 125 historical Wallet/Referral assertions are historical evidence. Their 98 recorded inputs still match. The same suite was freshly executed and passed 125; this fresh run is already included in the 414 named assertions. Do not count historical and fresh executions as 250 independent checks.

## Existing SQL and concurrency groups

| Scenario group | Result | Named SQL assertions | Evidence |
|---|---|---:|---|
'''
for r in suites:
 label=r['scenario_id'];file='evidence/sql/'+Path(r['log']).name;text+=f"| {label} | {r['result']} | {r.get('assertions_pass','Not counted')} | [{Path(file).name}]({file}) |\n"
text+='''
Commands and complete output: [Node](evidence/node/results.json), [Deno](evidence/deno/results.json), [SQL/concurrency](evidence/sql/results.json). Exact expected/actual calculation dictionaries are in [calculation-results.json](evidence/calculation-results.json).

[scenario-index.json](evidence/scenario-index.json) records each named assertion and custom scenario, expected behavior, actual behavior, expected/actual financial evidence, verdict, log line and assertion source. Original SQL suites sometimes print only a verdict and scenario name: a PASS proves the unchanged numeric/security predicate, but does not imply every raw value was printed. The three suites that suppress passing rows were rerun with temporary copies changing only the final display filter. All assertions were preserved. Their 107 visible passing rows complete the per-scenario index; they are not counted again as new unique assertions.

The complete run-all.sh was not executed because it applies migrations. Relevant suites were run separately against an already prepared schema clone. No migration file was executed.

## Independent scenarios

| Scenario ID | Result | Actual observation |
|---|---|---|
'''
for file,rs in customs:
 if file=='calculation-results.json':continue
 for r in rs:
  value=json.dumps(r['actual'],ensure_ascii=False)
  if len(value)>300:value=value[:297]+'...'
  text+=f"| {r['scenario_id']} | {r['result']} | `{value.replace('|','/')}` |\n"
text+='''
All monetary calculation rows are tabulated in [03](03-REWARD-AND-DISCOUNT-CALCULATIONS.md). Additional exact financial observations include:

- Eight concurrent duplicate settlements: one payment, one purchase, one referral credit.
- Two mixed-provider races with two sessions each: two different-product purchases and one reward.
- Four attribution races: RPC success after first settlement, attribution exists, first_order_id absent, reward count zero. Two use a configured referrer cap; two use the default unlimited setting.
- Eight simultaneous maturity calls: available ₹50, pending ₹0, one credit. A delayed release retained a full one-day expiry window after a ten-day review delay.
- Eight simultaneous expiry calls: one ₹50 expiry fact and available ₹0.
- Sixty-four concurrent registrations: 64 profiles, 64 distinct codes, all valid seven-character codes.
- Eight refund lifecycle cases: pending, released, partly redeemed and fully redeemed rewards through each provider. All PASS. For a ₹50 reward, recovery after ₹20 redemption was ₹30 with an unrecovered flag; after ₹50 redemption recovery was ₹0 with a flag. No negative balance occurred.
- Two races with nine sessions each mixing refund, settlement replay and maturity: available/pending zero, no retained access, one original credit, at most one reversal. Both PASS.

The existing worker runner independently reports 34 executed checks and eight sessions per race. These remain within its command group; its internal checks are not added to the 414 named SQL assertion total.

## Initial attempts and recovery

A public-schema-only export intentionally did not include data or full auth/storage platform objects. Initial fixtures omitted the default GST app_config row, auth email/phone triggers, the test-only storage/config records and the recovery cursor singleton. Initial failures are retained in `evidence/sql/initial-fixture-attempt`, `results-before-platform-completion.json` and `*-before-platform-completion.log`. Only the disposable fixtures were completed from exact repository definitions/defaults. All 27 existing groups then passed unchanged. These initial failures were fixture failures, not confirmed product defects.

Extra Play refund probes hit a 40-second process timeout and a later 30-second SQL timeout while the disposable server checkpoint was slow. Both attempts are retained. The adapted final run with a longer local test timeout completed all remaining scenarios. No extra financial probe remains blocked, and no assertion was weakened to obtain a pass.

## Limits and reproducibility

UNVERIFIED acceptance remains for actual email/OTP delivery, physical-device copy/share/navigation, small screens and large fonts, real Razorpay or Play purchases/refunds/recovery/voids, hosted user-session RLS behavior, current deployed configuration, and historical test-finance provenance. These were not tested on production and are not marked PASS.

Eight actual specialist sessions were used. Their runtimes lacked filesystem and terminal tools; all executable verification ran through the lead. Specialists independently reviewed supplied evidence, not the complete filesystem or independently executed tests.

Temporary harnesses and their hashes are retained in [evidence/harness](evidence/harness). The schema clone used repository auth/storage/cron stand-ins and preserved exported public ACLs; these are not complete Supabase platform acceptance. All 38 selected effective function bodies matched migration source. The audit instance was stopped after verification, including the brief final capture of normally hidden passing rows.
'''
(D/'08-TEST-RESULTS.md').write_text(text)
for p in D.glob('*.md'):
 s=p.read_text()
 for a,b in {'as signs':'assigns','yield ed':'yielded','upper cases':'uppercases','discount ed':'discounted','anon y mi zed':'anonymized','re mediation':'remediation','Re prod u ci bi li ty':'Reproducibility','Un executed':'Unexecuted','as low disposable':'a slow disposable','DB s':'DBs','SHA 256':'SHA256','CO NC-CROSS-PROVIDER 1/2':'CONC-CROSS-PROVIDER-1/2','apply Pending Referral Code':'applyPendingReferralCode','register Schema':'registerSchema','batch3 b':'batch3b'}.items():s=s.replace(a,b)
 p.write_text(s)
print('Named assertion rows',sum('assertion_source' in r for r in rows),'custom rows',sum('assertion_source' not in r for r in rows),'index total',len(rows))
