-- Approval B-shared metadata preflight only. No customer rows, auth claims, function invocation or secret values.
begin read only;
set local lock_timeout='1s';
set local statement_timeout='15s';
select version,name from supabase_migrations.schema_migrations order by version;
select column_name,data_type,udt_name from information_schema.columns where table_schema='supabase_migrations' and table_name='schema_migrations' order by ordinal_position;
select to_regprocedure('public.get_my_purchase_history(text)') as history,to_regprocedure('public.get_my_purchase_destinations(text)') as destinations;
select table_name,column_name,data_type,udt_name from information_schema.columns where table_schema='public' and table_name in ('purchases','orders','products','profiles','chapters','subjects','years') order by table_name,ordinal_position;
select current_user, p.oid::regprocedure::text as signature,pg_get_userbyid(p.proowner) as owner,p.proargnames,p.proacl from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.proname in ('get_my_purchase_history','get_my_purchase_destinations');
rollback;
