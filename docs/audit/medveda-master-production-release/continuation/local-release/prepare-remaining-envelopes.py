"""Prepare exact remaining Play envelopes locally. Never connects to a database."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).parent / 'remaining-play-deployment'
OUT.mkdir(exist_ok=True)
BASE = ROOT / 'docs/audit/medveda-master-production-release'
SHARED = json.loads((BASE / 'shared-rpc-deployment/manifest.json').read_text())['records']
SELECTED = [
    ('20261126190200', 'play_token_digest_indexes', '0c5b045228e1cc4cb57c68aeb5667b5e16db580da459bd64fba9b9cedc3d5aa5'),
    ('20261127090000', 'play_order_lane_isolation', 'bb2ffdcfc206cee2ef2879d26b9378775b8da9df7c0af26173590ccc07862451'),
]
records = []
for ordinal, (version, name, expected) in enumerate(SELECTED):
    migration = ROOT / 'supabase/migrations' / f'{version}_{name}.sql'
    original = migration.read_text()
    assert hashlib.sha256(migration.read_bytes()).hexdigest() == expected
    body, count = re.subn(r'^begin;\n', '', original, count=1, flags=re.M)
    assert count == 1 and body.endswith('commit;\n')
    body = body[:-len('commit;\n')]
    guards = []
    for shared in SHARED:
        guards.append("assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='" + shared['migration_sha256'] + "' from supabase_migrations.schema_migrations where version='" + shared['version'] + "'), 'Shared ledger prerequisite mismatch';")
        guards.append("assert (select encode(sha256(convert_to(prosrc,'UTF8')),'hex')='" + shared['function_body_sha256'] + "' from pg_proc where oid='" + shared['signature'] + "'::regprocedure), 'Shared RPC prerequisite mismatch';")
    if ordinal:
        guards.append("assert exists(select 1 from supabase_migrations.schema_migrations where version='20261126190200'), 'Digest predecessor missing';")
    guard_sql = '\n  '.join(guards)
    envelope = f"""-- PREPARATION ONLY. Separate explicit remaining-Play approval required.
-- Exact original migration body; function definitions are not rewritten.
-- STOP on mismatch/error. No retry or automatic rollback after a committed change.
begin;
set local lock_timeout='5s';
set local statement_timeout='{120 if ordinal else 30}s';
set local idle_in_transaction_session_timeout='15s';
select pg_advisory_xact_lock(2711261900);
lock table supabase_migrations.schema_migrations in share row exclusive mode;
do $guard$ begin
  assert not exists(select 1 from supabase_migrations.schema_migrations where version='{version}'), 'STOP: version already installed; reconcile without reapplying';
  assert (select count(*)={96 + ordinal} from supabase_migrations.schema_migrations), 'Migration baseline drift';
  {guard_sql}
end $guard$;
{body}
insert into supabase_migrations.schema_migrations(version,name,statements)
values('{version}','{name}',array[$original${original}$original$]::text[]);
do $verify$ begin
  assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='{expected}' from supabase_migrations.schema_migrations where version='{version}'), 'Ledger source mismatch';
end $verify$;
commit;
"""
    path = OUT / f'deploy-{version}_{name}.sql'
    path.write_text(envelope)
    records.append({'version': version, 'name': name, 'migration': str(migration.relative_to(ROOT)),
                    'migration_sha256': expected, 'envelope': str(path.relative_to(ROOT)),
                    'envelope_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                    'expected_ledger_before': 96 + ordinal, 'lock_timeout_seconds': 5,
                    'statement_timeout_seconds': 120 if ordinal else 30,
                    'idle_transaction_timeout_seconds': 15, 'operator_elapsed_abort_seconds': 180})
(OUT / 'manifest.json').write_text(json.dumps({'status': 'PREPARED_NOT_AUTHORIZED_NOT_DEPLOYED',
    'target': 'xbvenkfmesugrbjuufyw', 'records': records,
    'existing_testing_client_transition_required': True, 'blanket_push': False,
    'shared_migrations_excluded': True, 'worker_activation_excluded': True,
    'build_signing_submission_excluded': True}, indent=2) + '\n')
print('Prepared two exact original-script + atomic-ledger envelopes; no database calls.')
