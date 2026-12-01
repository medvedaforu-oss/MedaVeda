"""Offline preparation only. No hosted execution, shell deployment, or source edits."""
from pathlib import Path
import datetime, hashlib, json

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
AUDIT = OUT.parent

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(name, value):
    target = OUT/name
    assert not target.exists(), 'Refusing evidence overwrite'
    target.write_text(json.dumps(value, indent=2)+'\n')

CREATION_SQL = """-- PROPOSED A1 ONLY. NOT EXECUTED. Exact owner approval required.
-- Target is selected externally by project_id=xbvenkfmesugrbjuufyw.
BEGIN;
SET LOCAL lock_timeout='2s';
SET LOCAL statement_timeout='15s';
SET LOCAL idle_in_transaction_session_timeout='15s';
DO $containment$
DECLARE changed integer; f oid;
BEGIN
  IF current_database()<>'postgres' THEN RAISE EXCEPTION 'Unexpected database'; END IF;
  IF (SELECT count(*) FROM public.purchase_settings WHERE id=true)<>1
     OR (SELECT new_orders_enabled FROM public.purchase_settings WHERE id=true) IS DISTINCT FROM true
  THEN RAISE EXCEPTION 'Sales snapshot changed; stop for review'; END IF;
  f:=to_regprocedure('public.create_play_order(uuid,text)');
  IF f IS NULL THEN RAISE EXCEPTION 'Legacy creator absent'; END IF;
  IF encode(extensions.digest(pg_get_functiondef(f),'sha256'),'hex')<>
     'c6aa065dbd759cfbb65e8936bde96ef573d61016b12938b3fe1d762900d0ced6'
     OR (SELECT pg_get_userbyid(proowner) FROM pg_proc WHERE oid=f)<>'postgres'
     OR (SELECT proacl::text FROM pg_proc WHERE oid=f)<>'{postgres=X/postgres,service_role=X/postgres}'
     OR NOT has_function_privilege('service_role',f,'EXECUTE')
     OR has_function_privilege('anon',f,'EXECUTE')
     OR has_function_privilege('authenticated',f,'EXECUTE')
  THEN RAISE EXCEPTION 'Creator source/ACL snapshot changed'; END IF;
  UPDATE public.purchase_settings SET new_orders_enabled=false WHERE id=true AND new_orders_enabled=true;
  GET DIAGNOSTICS changed=ROW_COUNT;
  IF changed<>1 THEN RAISE EXCEPTION 'Expected exactly one setting update'; END IF;
END $containment$;
REVOKE EXECUTE ON FUNCTION public.create_play_order(uuid,text) FROM service_role;
DO $verify$
BEGIN
  IF (SELECT new_orders_enabled FROM public.purchase_settings WHERE id=true) IS DISTINCT FROM false
     OR has_function_privilege('service_role','public.create_play_order(uuid,text)','EXECUTE')
     OR has_function_privilege('anon','public.create_play_order(uuid,text)','EXECUTE')
     OR has_function_privilege('authenticated','public.create_play_order(uuid,text)','EXECUTE')
  THEN RAISE EXCEPTION 'Containment postcondition failed'; END IF;
END $verify$;
COMMIT;
"""
VERIFY_SQL = """BEGIN READ ONLY;
SET LOCAL statement_timeout='15s'; SET LOCAL lock_timeout='2s';
SELECT clock_timestamp() AS observed_at,current_database() AS database,
 current_setting('transaction_read_only') AS read_only;
SELECT id,new_orders_enabled FROM public.purchase_settings WHERE id=true;
SELECT pg_get_userbyid(proowner) AS owner,proacl::text AS acl,
 encode(extensions.digest(pg_get_functiondef(oid),'sha256'),'hex') AS definition_sha256,
 has_function_privilege('service_role',oid,'EXECUTE') AS service_execute,
 has_function_privilege('authenticated',oid,'EXECUTE') AS authenticated_execute,
 has_function_privilege('anon',oid,'EXECUTE') AS anon_execute
FROM pg_proc WHERE oid=to_regprocedure('public.create_play_order(uuid,text)');
SELECT p.oid::regprocedure::text AS signature,
 has_function_privilege('service_role',p.oid,'EXECUTE') AS service_execute,
 encode(extensions.digest(pg_get_functiondef(p.oid),'sha256'),'hex') AS definition_sha256
FROM pg_proc p WHERE p.oid IN (
 to_regprocedure('public.settle_play_purchase(uuid,text,text,text,text,timestamptz)'),
 to_regprocedure('public.settle_razorpay_payment(text,text,text,bigint,timestamptz)'),
 to_regprocedure('public.reverse_play_payment(text)'),
 to_regprocedure('public.get_my_play_fulfillment(text)'));
SELECT jobname,active,schedule FROM cron.job
WHERE jobname LIKE 'play-%' OR jobname='razorpay-compensation' ORDER BY jobname;
ROLLBACK;
"""
(OUT/'PROPOSED-A1-CREATION-CONTAINMENT.sql.txt').write_text(CREATION_SQL)
(OUT/'PROPOSED-A1-VERIFY.sql.txt').write_text(VERIFY_SQL)
save('proposed-A1-tool-arguments.json',{
    'status':'PROPOSAL_ONLY_NOT_EXECUTED',
    'tool':'mcp__codex_apps__supabase_execute_sql',
    'args':{'project_id':'xbvenkfmesugrbjuufyw','query':CREATION_SQL},
    'sql_sha256':hashlib.sha256(CREATION_SQL.encode()).hexdigest(),
    'note':'Emergency configuration/ACL transaction; no migration ledger modification. Requires separate exact approval and fresh identity/source/ACL checks. This JSON is data, never evaluated by this preparer.'})

missing=[r for r in json.loads((OUT/'current-migration-comparison.json').read_text())['rows'] if not r['hosted_present']]
contracts=json.loads((AUDIT/'play-remediation-manifest.json').read_text())
edges=[]
for name,contract in contracts['functions'].items():
    edges.append({'name':name,'verify_jwt':contract['verify_jwt'],
        'bundle_sha256':contract['bundle_sha256'], 'source_sha256':contract['source_sha256'],
        'rpc_calls':contract['rpc_calls']})
save('reviewed-deployment-inputs.json',{'status':'BLOCKED_NOT_EXECUTABLE_AUTHORIZATION',
    'target_project':'xbvenkfmesugrbjuufyw','environment':'PRODUCTION',
    'nine_migrations_in_order':missing,'eight_bundles':edges,
    'separate_security_adjunct':{'path':'supabase/functions/upload-note-pdf/index.ts',
        'sha256':sha(ROOT/'supabase/functions/upload-note-pdf/index.ts'),
        'verify_jwt':False,'reason':'Fail-closed handler; not silently part of the eight-bundle grant.'},
    'migration_executor_blocker':'Exact version-preserving executor/ledger procedure not rehearsed. Generic MCP apply_migration has no version parameter. No guessed version mapping or ledger repair is authorized.'})

def item(id, object, current, proposed, impact, dependencies, verification, recovery, status):
    return {'id':id,'object':object,'current_observed_state':current,'proposed_state':proposed,
        **impact,'dependencies':dependencies,'verification':verification,'recovery_limitations':recovery,'status':status}

none='No direct entitlement/payment/referral/wallet row update. Existing committed access paths retained; runtime/older-client acceptance remains separate.'
items=[
 item('A1a','public.purchase_settings(id=true).new_orders_enabled',True,False,
  {'provider_distribution':'Razorpay website/ordinary Android and standalone Play creator; general Play creator bypasses this gate.',
   'new_purchases':'Rejects requests reaching deployed newOrderGate before pricing/reservation/provider creation.',
   'already_paid':none,'pending':'Existing provider orders/receipts and already-dispatched requests can still complete; verification is intentionally not gated.',
   'refunds_reconciliation':'No changes to refund/verification/worker endpoints, grants, schedules or cutoff.'},
  ['Exact singleton and project recheck','A1b required to cover the general Play creator'],
  ['PROPOSED-A1-VERIFY.sql.txt: singleton false','Downloaded creator shared-gate source hashes unchanged'],
  ['Do not set true automatically. A failed transaction changes neither object. Configuration snapshots allow review; no financial restore is proposed.'],
  'READY FOR SEPARATE OWNER APPROVAL: CREATION REDUCTION ONLY'),
 item('A1b','EXECUTE public.create_play_order(uuid,text) TO service_role',True,False,
  {'provider_distribution':'All observed deployed Play creators, including standalone tester path, through the same legacy RPC.',
   'new_purchases':'Service RPC call fails before creator body: no order insertion/cancellation, price work or reservation from that call. Old handlers return generic 500.',
   'already_paid':none,'pending':'No change to existing Play settlement/replay/receipt paths; a receipt/order already issued is still an obligation.',
   'refunds_reconciliation':'No change to settle/reverse/proof/job functions. No worker or verifier is disabled.'},
  ['Exact creator definition/owner/ACL precondition in SQL','No new alternate creator/source revision since snapshot','A1a for Razorpay'],
  ['has_function_privilege service/anon/authenticated false','Creator definition SHA unchanged','No role grants broadened'],
  ['Do not blindly regrant real legacy creation. Later lane migration regrants only the denial wrapper, which is safe under closed sales. Executing calls already in progress may finish.'],
  'READY FOR SEPARATE OWNER APPROVAL: CREATION REDUCTION ONLY'),
 item('A-HOLD','Legacy Play settlement ACL, then immutable lane schema + source holds',
  'Legacy 6-argument settlement service-callable; lane absent; standalone source holds absent',
  'Temporary service settlement denial during drained maintenance; install lane migration, candidate creator/verifier pairs and proof-before-consume worker',
  {'provider_distribution':'Play production and standalone; independent of client headers and tester variables.',
   'new_purchases':'A1 remains closed; both old signatures deny after lane schema; standalone new lane always held.',
   'already_paid':'Recorded fulfillment remains via unchanged get_my_play_fulfillment and signed-content proof; old verifier-based paid replays can return pending.',
   'pending':'Unknown legacy/uncommitted Play receipts held pending support review; no inferred lane or new shared entitlement.',
   'refunds_reconciliation':'Preserve Play reverse/refund and proved-paid recovery; worker upgrade retains phases; do not activate jobs.'},
  ['A1','Privacy before lane to retain intended server-only column privileges','Verified recovery point','Isolated exact-subset rehearsal','Owner support/old-client decision','Drain old verifiers and worker leases','No missing-RPC intermediate'],
  ['Lane trigger/check/old denial/internal-only ACL metadata','All five source bundle original hashes','Local hold fingerprints and concurrency rehearsal','Separate authorized runtime negative acceptance'],
  ['No automatic downgrade or NULL backfill. Revoking the old settler alone does not fix old worker consumption proof. No cross-service atomic deployment exists.'],
  'BLOCKED'),
 item('A-PRIVACY','public.orders/public.payments SELECT grants; migration 20261126190100',
  'Authenticated can SELECT all three sensitive token columns under owner/admin RLS',
  'Revoke table SELECT and explicit token SELECT from PUBLIC/anon/authenticated; grant only non-token columns to authenticated; service privileges/RLS unchanged',
  {'provider_distribution':'Play raw purchase tokens and external-choice tokens; all client distributions.',
   'new_purchases':'No pricing/creation authorization change; current explicit metadata projections remain supported.',
   'already_paid':'Current explicit order/admin projections retain access; unknown older wildcard clients may lose history/recovery queries.',
   'pending':'Older wildcard recovery can fail; no alternative sensitive grants allowed. Support policy required.',
   'refunds_reconciliation':'Service workers/verifiers retain token access and unchanged grants; no provider actions.'},
  ['Exact current grants','Named supported versions and owner acceptance of wildcard breakage','Bounded lock/executor review','Phase 7 role evidence; separate synthetic GET acceptance'],
  ['has_column_privilege false for anon/authenticated on all sensitive columns','Explicit safe projections readable','RLS unchanged','No token-returning client RPC/view discovered'],
  ['Never restore sensitive SELECT for compatibility. Forward-fix clients/token-free API.'],
  'BLOCKED FOR EXECUTION PENDING COMPATIBILITY/REHEARSAL'),
 item('A-MFA','admin_mfa_required(), am_i_admin(), upload-note-pdf; optional admin_settings.require_mfa',
  'Explicit false; missing policy coalesces false; upload skips MFA on missing row',
  'Exact 20261127132000 fail-closed SQL + current upload source; separately choose false->true MFA policy',
  {'provider_distribution':'Protected admin operations across database, Storage and upload handler; all payment providers.',
   'new_purchases':'No student purchase gate changes; protected admin changes require valid policy/assurance.',
   'already_paid':'No entitlement change; AAL1 admins can be denied if policy true.',
   'pending':'Student recovery unaffected; admin-assisted cases need an enrolled authorized operator.',
   'refunds_reconciliation':'Service workers unaffected; human admin remediation needs policy-compliant session.'},
  ['Owner explicit MFA policy decision','Authorized existing enrolled admin/operator recovery plan','Exact handler transitive hashes','Separate AAL/missing-policy acceptance without production row deletion'],
  ['Catalog source/ACL/search paths','Singleton exactly one and typed boolean','Downloaded handler denies missing/invalid policy before storage/body','Separate authorized AAL1/AAL2 acceptance'],
  ['Do not remove policy row, toggle MFA off, relax RLS/JWT or restore fail-open handler as rollback.'],
  'BLOCKED FOR EXECUTION PENDING POLICY/ADMIN ACCEPTANCE')]
save('proposed-containment-change-manifest.json',{
 'status':'PROPOSAL_ONLY_NO_HOSTED_MODIFICATIONS_AUTHORIZED',
 'generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'target_project':'xbvenkfmesugrbjuufyw','project_name':'MedVeda','environment':'PRODUCTION',
 'current_candidate_manifest_sha256':sha(AUDIT/'phase-7-evidence/candidate-source-manifest.json'),
 'release_contract_manifest_sha256':sha(AUDIT/'play-remediation-manifest.json'),
 'A':{'creation_only_subscope':'A1a+A1b, one atomic transaction, exactly one configuration row plus one service EXECUTE grant removal',
      'creation_sql_sha256':sha(OUT/'PROPOSED-A1-CREATION-CONTAINMENT.sql.txt'),
      'full_financial_containment_status':'BLOCKED; A1 does not close A-HOLD, privacy or MFA', 'changes':items},
 'B':{'scope':'Exact nine missing migrations and eight manifest bundles; security upload adjunct requires separate line-item approval',
      'status':'BLOCKED','inputs':'reviewed-deployment-inputs.json','no_replay':'Never replay present 94 migrations or repair ledger based on summary drift.'},
 'C':{'scope':'Read-only historical finance preparation only; no individual records authorized now','status':'BLOCKED UNTIL SEPARATE RECORD-SCOPED OWNER APPROVAL'},
 'D':{'scope':'Provider configuration and operational acceptance, jobs, secrets, leases, cutoff, external tests','status':'BLOCKED UNTIL SEPARATE APPROVAL'},
 'stop_conditions':['Identity/source/ACL/configuration/revision drift','Timeout or lock expiry','Unexpected grants/rows affected','Unknown outcome: inspect metadata before retry','Missing recovery/support prerequisite for A-HOLD/B','Any attempted provider or customer-data expansion'],
 'explicit_exclusions':['Sales enablement','Hold removal','Payment/provider/refund/settlement/function invocation','All scheduler changes','Historical row reads or writes','Receipt consumption','Financial relabel/delete/backfill','Credentials or retention changes','Build/version/signing/source/Git changes'],
 'verification':'A1 metadata SELECTs only, no RPC/function invocation. All wider acceptance scopes require separate grants.',
 'maximum_scope':'Approval of A1 never authorizes A-HOLD/A-PRIVACY/A-MFA/B/C/D. Recheck exact snapshots immediately before an authorized execution.'})

prior=json.loads((AUDIT/'phase-8-evidence/release-gates-g01-g24.json').read_text())
updates={
 'G01':('LOCAL IDENTITY VERIFIED; FREEZE PENDING','1,939 candidate hashes still match; no source freeze granted.'),
 'G02':('PASS INHERITED FOR UNCHANGED SNAPSHOT','103 migration hashes unchanged; no SQL replay in Phase 9A.'),
 'G03':('PASS INHERITED; LOCAL CONTRACT CHECK PASS','Non-writing checker passes 8 bundles/32 backend RPC calls; no build or broad rerun.'),
 'G04':('DRIFT; BLOCKED','Fresh ledger 94/local 103, same nine missing; backup metadata PITR=false, backup list empty, no proved recovery point.'),
 'G05':('DRIFT; BLOCKED','All captured public function definitions unchanged from Phase 8; lane absent, sensitive token grants still true.'),
 'G06':('DRIFT; BLOCKED','Eight source drift findings reconfirmed with normalized module hashes and unchanged revisions; upload security adjunct separate.'),
 'G07':('SECURITY DRIFT; ACCEPTANCE OPEN','Explicit require_mfa=false; actual SQL/upload missing-policy fail-open; AAL acceptance not executed.'),
 'G08':('BLOCKED; H05 OPEN','Four Play jobs inactive; compensation active; fresh Play/compensation queues empty, not runtime acceptance.'),
 'G10':('BLOCKED','No individual financial records inspected. Separate C review plan prepared; provenance never inferred.'),
 'G12':('SOURCE COMPATIBILITY RISK; ACCEPTANCE OPEN','Current projections token-free; v17 history RPC absent; installed-version inventory and real GET/device acceptance unavailable.'),
 'G13':('HOSTED HOLD ABSENT; BLOCKED','Tester settings absent remains a mitigation. A1 only creation suppression; A-HOLD coordinated source/SQL/recovery prerequisites blocked.'),
 'G14':('BLOCKED; SALES STILL ON','Fresh singleton=true. Exact A1 proposal ready for separate limited approval; no change executed.'),
 'G22':('BLOCKED; OPERATIONAL ACCEPTANCE OPEN','Preserved settlement/refund/recovery paths in A1 design; no provider calls/refunds/worker invocation or lease alteration.'),
 'G24':('BLOCKED; NO-GO','Creation-only proposal does not close financial hold, backup, security, historical or release gates.')}
gates=[]
for g in prior['gates']:
    r=dict(g);r['phase8_status']=g['updated_status']
    if g['gate'] in updates:
        r['updated_status'],r['current_observed_evidence']=updates[g['gate']]
    else:r['current_observed_evidence']='Phase 9A: no new acceptance; '+g['current_observed_evidence']
    if g['gate']=='G04':r['remaining_blocker']+=' No demonstrated usable backup/PITR recovery point; exact migration executor not rehearsed.'
    if g['gate']=='G13':r['next_action']='Owner may approve A1 only for creation reduction; resolve A-HOLD drain/recovery/compatibility prerequisites separately.'
    if g['gate']=='G14':r['next_action']='Separate approval of exact A1 SQL and read-only verification; no sale or release approval.'
    gates.append(r)
save('release-gates-g01-g24.json',{'source':'Phase 8 gates; Phase 9A read-only evidence and containment proposals','gates':gates})
print(json.dumps({'prepared_changes':len(items),'missing_migrations':len(missing),'bundles':len(edges),'gates':len(gates),'A1_sql_sha256':sha(OUT/'PROPOSED-A1-CREATION-CONTAINMENT.sql.txt')}))
