begin read only; set local lock_timeout='1s';set local statement_timeout='15s';
select jsonb_build_object(
'ledger',(select jsonb_agg(jsonb_build_object('version',version,'name',name,'statements_md5',md5(coalesce(statements::text,''))) order by version) from supabase_migrations.schema_migrations),
'event_triggers',(select coalesce(jsonb_agg(jsonb_build_object('name',evtname,'enabled',evtenabled,'function',evtfoid::regprocedure::text,'body',p.prosrc)),'[]'::jsonb) from pg_event_trigger e join pg_proc p on p.oid=e.evtfoid),
'ledger_required_columns',(select jsonb_agg(jsonb_build_object('name',column_name,'nullable',is_nullable,'default',column_default)) from information_schema.columns where table_schema='supabase_migrations' and table_name='schema_migrations'),
'roles',(select jsonb_agg(jsonb_build_object('name',rolname,'superuser',rolsuper,'create_role',rolcreaterole,'bypassrls',rolbypassrls)) from pg_roles where rolname in ('postgres','authenticated','anon','service_role'))
) as safety;
rollback;
