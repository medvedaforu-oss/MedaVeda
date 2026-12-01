-- PROPOSED, NOT EXECUTED. Missing execution-principal/ledger-schema evidence only.
-- Connect as the proposed dedicated deployment principal; do not impersonate it.
BEGIN READ ONLY;
SET LOCAL statement_timeout='10s';
SET LOCAL lock_timeout='2s';
SET LOCAL idle_in_transaction_session_timeout='15s';
SELECT jsonb_build_object(
 'observed_at',clock_timestamp(),'database',current_database(),'principal',current_user,
 'read_only',current_setting('transaction_read_only'),
 'relation',(SELECT jsonb_build_object('kind',c.relkind,'owner',pg_get_userbyid(c.relowner),
   'acl',c.relacl::text,'rls',c.relrowsecurity,'force_rls',c.relforcerowsecurity)
   FROM pg_class c WHERE c.oid='supabase_migrations.schema_migrations'::regclass),
 'columns',(SELECT jsonb_agg(jsonb_build_object('name',a.attname,
   'type',format_type(a.atttypid,a.atttypmod),'not_null',a.attnotnull,
   'identity',a.attidentity,'generated',a.attgenerated,
   'default',pg_get_expr(d.adbin,d.adrelid)) ORDER BY a.attnum)
   FROM pg_attribute a LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
   WHERE a.attrelid='supabase_migrations.schema_migrations'::regclass
   AND a.attnum>0 AND NOT a.attisdropped),
 'constraints',(SELECT coalesce(jsonb_agg(jsonb_build_object('name',conname,
   'definition',pg_get_constraintdef(oid),'validated',convalidated)),'[]'::jsonb)
   FROM pg_constraint WHERE conrelid='supabase_migrations.schema_migrations'::regclass),
 'triggers',(SELECT coalesce(jsonb_agg(jsonb_build_object('name',tgname,'enabled',tgenabled,
   'definition',pg_get_triggerdef(oid))),'[]'::jsonb)
   FROM pg_trigger WHERE tgrelid='supabase_migrations.schema_migrations'::regclass AND NOT tgisinternal),
 'privileges',jsonb_build_object(
   'schema_usage',has_schema_privilege(current_user,'supabase_migrations','USAGE'),
   'ledger_select',has_table_privilege(current_user,'supabase_migrations.schema_migrations','SELECT'),
   'ledger_insert',has_table_privilege(current_user,'supabase_migrations.schema_migrations','INSERT'),
   'database_temp',has_database_privilege(current_user,current_database(),'TEMP'),
   'can_act_as_function_owner',pg_has_role(current_user,'postgres','USAGE'))
);
COMMIT;
