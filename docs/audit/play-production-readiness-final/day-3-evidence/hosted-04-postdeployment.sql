-- PROPOSED POST-DEPLOYMENT READ-ONLY CHECKS. No financial RPC invocation.
begin read only;
set local lock_timeout='1s';
set local statement_timeout='15s';
select current_database() database,current_setting('server_version') server_version,
 current_setting('transaction_read_only') read_only,clock_timestamp() observed_at;
-- Project reference MUST be verified with control-plane identity, not inferred here.
select extname,extversion from pg_extension
where extname in ('pgcrypto','pg_cron','pg_net','supabase_vault');
select version,name,cardinality(statements) statement_count,
 md5(array_to_string(statements,E'\n')) statements_md5,
 encode(sha256(convert_to(coalesce(array_to_string(statements,E'\n'),''),'UTF8')),'hex') ledger_statements_sha256
from supabase_migrations.schema_migrations order by version;
with expected(signature) as (values ('public.claim_play_payment_jobs(text,integer)'),('public.claim_play_price_sync()'),('public.claim_play_recovery_cursor()'),('public.create_play_order(uuid,text)'),('public.create_play_order(uuid,text,text)'),('public.enqueue_play_payment_jobs()'),('public.fail_play_price_sync(numeric,uuid,text,boolean)'),('public.finish_play_payment_job(text,text,uuid,boolean,text)'),('public.finish_play_price_sync(numeric,uuid,text,text)'),('public.finish_play_recovery_cursor(uuid,boolean,text,text)'),('public.get_my_play_fulfillment(text)'),('public.get_my_purchase_destinations(text)'),('public.get_my_purchase_history(text)'),('public.lock_checkout_publication(text)'),('public.play_duplicate_recorded(text,text)'),('public.play_entitlement_committed(text,text)'),('public.play_price_has_eligible_product(numeric)'),('public.play_price_validation(numeric)'),('public.rate_limit_hit(text,integer,integer)'),('public.record_play_void_tokens(text[])'),('public.requeue_stale_play_price_sync()'),('public.reverse_play_payment(text)'),('public.settle_play_purchase(uuid,text,text,text,text,timestamptz)'),('public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)'),('public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)'),('public.wallet_lock_order_parties(text)'))
select e.signature,p.oid is not null present,p.proargnames,p.pronargdefaults default_argument_count,
 pg_get_function_identity_arguments(p.oid) identity_arguments,
 pg_get_function_result(p.oid) result_type,p.prosecdef security_definer,
 array(select s from unnest(p.proconfig) s where s like 'search_path=%') search_path,
 encode(sha256(convert_to(p.prosrc,'UTF8')),'hex') body_sha256,
 case when p.oid is not null then has_function_privilege('anon',p.oid,'EXECUTE') end anon_execute,
 case when p.oid is not null then has_function_privilege('authenticated',p.oid,'EXECUTE') end authenticated_execute,
 case when p.oid is not null then has_function_privilege('service_role',p.oid,'EXECUTE') end service_execute
from expected e left join pg_proc p on p.oid=to_regprocedure(e.signature) order by e.signature;
select table_name,column_name,data_type,column_default is not null has_default,is_generated
from information_schema.columns where table_schema='public' and table_name in
 ('orders','payments','purchases','products','profiles','years','subjects','chapters',
 'play_price_tiers','play_price_sync','play_payment_jobs','play_void_tokens','play_recovery_cursor')
order by table_name,ordinal_position;
select tablename,indexname,indexdef from pg_indexes where schemaname='public'
 and tablename in ('orders','payments','play_void_tokens') order by tablename,indexname;
select c.relname,k.conname,k.contype,k.convalidated,pg_get_constraintdef(k.oid) definition
from pg_constraint k join pg_class c on c.oid=k.conrelid
where k.conrelid in ('public.orders'::regclass,'public.payments'::regclass,'public.play_void_tokens'::regclass)
order by c.relname,k.conname;
select t.tgname,t.tgenabled,p.proname,
 encode(sha256(convert_to(p.prosrc,'UTF8')),'hex') trigger_body_sha256
from pg_trigger t join pg_proc p on p.oid=t.tgfoid
where t.tgrelid in ('public.orders'::regclass,'public.purchases'::regclass) and not t.tgisinternal
order by t.tgname;
select c.relname,c.relrowsecurity,
 has_table_privilege('authenticated',c.oid,'SELECT') authenticated_select,
 has_table_privilege('authenticated',c.oid,'INSERT') authenticated_insert,
 has_table_privilege('authenticated',c.oid,'UPDATE') authenticated_update
from pg_class c where c.oid in ('public.orders'::regclass,'public.payments'::regclass,'public.purchases'::regclass);
select tablename,policyname,roles,cmd,qual,with_check from pg_policies
where schemaname='public' and tablename in ('orders','payments','purchases') order by tablename,policyname;
select has_column_privilege('authenticated','public.orders','purchase_token','SELECT') order_token_readable,
 has_column_privilege('authenticated','public.payments','purchase_token','SELECT') payment_token_readable;
select has_column_privilege('authenticated','public.orders','play_order_lane','SELECT') lane_readable;
select t.tgname,t.tgenabled from pg_trigger t where t.tgrelid='public.orders'::regclass
 and t.tgname='orders_play_lane_guard';
select c.relname,i.indisvalid,i.indisready,i.indisunique from pg_index i
 join pg_class c on c.oid=i.indexrelid where c.relname in
 ('orders_play_purchase_token_unique','payments_play_purchase_token_unique',
 'orders_play_token_lookup','payments_play_token_lookup','play_void_token_lookup','play_void_tokens_pkey');
-- Scoped preservation fingerprints only; no protected function execution or source return.
select p.proname,pg_get_function_identity_arguments(p.oid) identity_arguments,
 encode(sha256(convert_to(p.prosrc,'UTF8')),'hex') body_sha256,array(select s from unnest(p.proconfig) s where s like 'search_path=%') search_path,
 has_function_privilege('anon',p.oid,'EXECUTE') anon_execute,
 has_function_privilege('authenticated',p.oid,'EXECUTE') authenticated_execute,
 has_function_privilege('service_role',p.oid,'EXECUTE') service_execute
from pg_proc p join pg_namespace n on n.oid=p.pronamespace
where n.nspname='public' and (p.proname like '%razorpay%' or p.proname like '%wallet%'
 or p.proname like '%referral%' or p.proname in ('create_priced_order','reverse_play_payment','handle_payment_refund'))
order by p.proname,identity_arguments;
select a.attname,a.attgenerated,pg_get_expr(d.adbin,d.adrelid) generated_expression
from pg_attribute a join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum
where a.attrelid='public.play_void_tokens'::regclass and a.attname='token_sha256';
rollback;
