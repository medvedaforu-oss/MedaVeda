"""Separate catalog/security verifier; only the recorded disposable fixture is allowed."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path('/home/ganeshp8545/AyurPulse')
OUT = Path(__file__).resolve().parent
META = json.loads((OUT / 'instance.json').read_text())
ENV = META['environment']
assert META['prepared'] and META['identity']['listen'] == ''
assert Path(ENV['PGHOST']).resolve() == Path(META['work']) / 'socket'
assert ENV['PGHOST'].startswith('/tmp/medveda-ref03-final-')
P = ['/usr/lib/postgresql/17/bin/psql', '-XqAtw', '-v', 'ON_ERROR_STOP=1']
TRANSCRIPT = []


def sql(query, database, deny=False):
    run = subprocess.run(P + ['-d', database], input=query, env=ENV,
                         text=True, capture_output=True, timeout=120)
    TRANSCRIPT.append(dict(database=database, query=query, exit=run.returncode,
                           stdout=run.stdout, stderr=run.stderr))
    if deny:
        assert run.returncode != 0 and 'permission denied for function' in run.stderr
    else:
        assert run.returncode == 0, run.stderr
    return run.stdout.strip()


query = """select jsonb_object_agg(p.oid::regprocedure::text,
 jsonb_build_object('definition',pg_get_functiondef(p.oid),'source',p.prosrc,
 'acl',p.proacl::text,'owner',pg_get_userbyid(p.proowner),'volatility',p.provolatile,
 'security_definer',p.prosecdef,'config',p.proconfig))
 from pg_proc p where p.pronamespace='public'::regnamespace and p.prokind='f';"""
before = json.loads(sql(query, 'ap_ci_ref03_baseline'))
after = json.loads(sql(query, 'ap_ci_ref03_candidate'))
changed = [key for key in sorted(before) if before[key] != after[key]]
assert changed == ['apply_referral_code(text)', 'wallet_lock_order_parties(text)']
guard = "perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_uid::text, 0));"
assert after[changed[0]]['source'].replace('\n\n  ' + guard, '', 1) == before[changed[0]]['source']
helper = after[changed[1]]['source']
helper = helper.replace('declare u uuid; v_buyer uuid;', 'declare u uuid;', 1)
addition = """ select user_id into v_buyer from public.orders where id=p_order;
 if v_buyer is not null then
  perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_buyer::text, 0));
 end if;
"""
assert helper.replace(addition, '', 1) == before[changed[1]]['source']
for key in changed:
    for attr in ['acl', 'owner', 'volatility', 'security_definer', 'config']:
        assert before[key][attr] == after[key][attr], (key, attr)
    assert after[key]['volatility'] == 'v'

# Independently discover every effective direct caller, rather than copying the plan list.
callers = {}
for name, row in after.items():
    if name.startswith('wallet_lock_order_parties('):
        continue
    source = row['source']
    if 'public.wallet_lock_order_parties(' in source:
        offset = source.index('public.wallet_lock_order_parties(')
        prefix = re.sub(r'--[^\n]*', '', source[:offset])
        assert not re.search(r'\bfor\s+(?:no\s+key\s+)?update\b|pg_advisory_xact_lock\s*\(', prefix, re.I), name
        callers[name] = dict(helper_precedes_row_and_advisory_locks=True,
                             definition_sha256=hashlib.sha256(row['definition'].encode()).hexdigest())
assert len(callers) == 7, callers

# The migration changes no rows, relations, constraints, indexes, triggers, policies or ACLs.
catalog_query = """select jsonb_build_object(
 'classes',(select jsonb_agg(jsonb_build_array(c.relname,c.relkind,c.relacl::text,c.relrowsecurity,c.relforcerowsecurity) order by c.relname)
 from pg_class c where c.relnamespace='public'::regnamespace),
 'constraints',(select jsonb_agg(jsonb_build_array(c.conrelid::regclass::text,c.conname,pg_get_constraintdef(c.oid)) order by c.conrelid::regclass::text,c.conname)
 from pg_constraint c where c.connamespace='public'::regnamespace),
 'triggers',(select jsonb_agg(pg_get_triggerdef(t.oid) order by pg_get_triggerdef(t.oid)) from pg_trigger t join pg_class c on c.oid=t.tgrelid where c.relnamespace='public'::regnamespace),
 'policies',(select jsonb_agg(to_jsonb(p) order by p.tablename,p.policyname) from pg_policies p where p.schemaname='public'));"""
assert json.loads(sql(catalog_query, 'ap_ci_ref03_baseline')) == json.loads(sql(catalog_query, 'ap_ci_ref03_candidate'))
tables = sql("select tablename from pg_tables where schemaname='public' order by tablename;", 'ap_ci_ref03_baseline').splitlines()
for table in tables:
    assert re.fullmatch('[a-z_0-9]+', table)
    q = f"select coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]'::jsonb) from public.{table} t;"
    assert sql(q, 'ap_ci_ref03_baseline') == sql(q, 'ap_ci_ref03_candidate'), table

denials = []
for role in ['anon', 'authenticated', 'service_role']:
    sql(f"begin;set local role {role};select public.wallet_lock_order_parties('nonexistent-review-order');rollback;", 'ap_ci_ref03_candidate', deny=True)
    denials.append(role + ': helper denied')
for role in ['anon', 'authenticated']:
    for expression in ["public.settle_razorpay_payment('review','review','review',0,now())",
                       "public.settle_play_purchase(null,'review','review','review','review',now(),'production')"]:
        sql(f'begin;set local role {role};select {expression};rollback;', 'ap_ci_ref03_candidate', deny=True)
        denials.append(role + ': settlement denied')
sql("begin;set local role anon;select public.apply_referral_code('review');rollback;", 'ap_ci_ref03_candidate', deny=True)
missing_identity = sql("begin;set local role authenticated;select public.apply_referral_code('review');rollback;", 'ap_ci_ref03_candidate')
assert 'Not authenticated.' in missing_identity
identity = json.loads(sql("select json_build_object('isolation',current_setting('transaction_isolation'),'listen',current_setting('listen_addresses'),'data',current_setting('data_directory'));", 'ap_ci_ref03_candidate'))
assert identity['isolation'] == 'read committed' and identity['listen'] == ''
result = dict(result='PASS', method='Separately authored catalog/source/security verification; same primary agent, not an independent human or agent reviewer',
              functions_compared=len(before), changes=changed, exact_guard_only=True,
              function_attributes_unchanged=True, callers=callers,
              public_tables_unchanged=len(tables), relation_constraint_trigger_policy_parity=True,
              denied_calls=denials, missing_identity_denied=True, identity=identity,
              candidate_definition_sha256={n: hashlib.sha256(after[n]['definition'].encode()).hexdigest() for n in changed})
(OUT / 'separate-review-results.json').write_text(json.dumps(result, indent=2) + '\n')
(OUT / 'separate-review-transcript.json').write_text(json.dumps(TRANSCRIPT, indent=2) + '\n')
print('PASS separate verifier: exact two guards, seven ordered callers, attributes/ACLs, all public fixture rows/catalog parity, unauthorized calls denied')
