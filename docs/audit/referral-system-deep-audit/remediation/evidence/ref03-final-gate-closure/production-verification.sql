-- One bounded metadata/configuration verification; no financial function invocation.
BEGIN READ ONLY;
SET LOCAL statement_timeout='10s';
SET LOCAL lock_timeout='2s';
SET LOCAL idle_in_transaction_session_timeout='15s';
SELECT jsonb_build_object(
'functions',(select jsonb_agg(jsonb_build_object('signature',p.oid::regprocedure::text,'sha256',encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex'),'owner',pg_get_userbyid(p.proowner),'acl',p.proacl::text,'volatility',p.provolatile,'definer',p.prosecdef,'settings',p.proconfig) order by p.oid::regprocedure::text) from pg_proc p where p.pronamespace='public'::regnamespace and p.prokind='f'),
'relations',(select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) from (SELECT n.nspname AS schema,c.relname AS name,c.relkind AS kind,
 c.relrowsecurity AS rls,c.relforcerowsecurity AS force_rls,c.relacl::text AS acl,
 pg_catalog.pg_get_userbyid(c.relowner) AS owner,c.reloptions
 FROM pg_catalog.pg_class AS c JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 WHERE n.nspname IN ('public','storage') AND c.relkind IN ('r','p','v','m') ORDER BY n.nspname,c.relname) x where x.schema='public' and x.name in ('profiles','orders','payments','purchases','referrals','referral_settings','wallet_ledger','wallet_credit_policy','wallet_credit_consumption','wallet_order_reservations','first_discount_reservations','first_purchase_identities','payment_captures','payment_compensations')),
'columns',(select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) from (SELECT n.nspname AS schema,c.relname AS relation,a.attname AS column,
 pg_catalog.format_type(a.atttypid,a.atttypmod) AS type,a.attnotnull AS not_null,
 a.attgenerated,a.attidentity,a.attacl::text AS acl,
 pg_catalog.pg_get_expr(d.adbin,d.adrelid) AS default_expression,
 pg_catalog.has_column_privilege('anon',c.oid,a.attnum,'SELECT') AS anon_select,
 pg_catalog.has_column_privilege('authenticated',c.oid,a.attnum,'SELECT') AS authenticated_select,
 pg_catalog.has_column_privilege('service_role',c.oid,a.attnum,'SELECT') AS service_select
 FROM pg_catalog.pg_attribute AS a JOIN pg_catalog.pg_class AS c ON c.oid=a.attrelid
 JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 LEFT JOIN pg_catalog.pg_attrdef AS d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
 WHERE n.nspname IN ('public','storage') AND c.relkind IN ('r','p','v','m')
 AND a.attnum>0 AND NOT a.attisdropped ORDER BY n.nspname,c.relname,a.attnum) x where x.schema='public' and x.relation in ('profiles','orders','payments','purchases','referrals','referral_settings','wallet_ledger','wallet_credit_policy','wallet_credit_consumption','wallet_order_reservations','first_discount_reservations','first_purchase_identities','payment_captures','payment_compensations')),
'constraints',(select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) from (SELECT n.nspname AS schema,c.relname AS relation,k.conname AS name,
 k.contype AS type,k.convalidated AS validated,pg_catalog.pg_get_constraintdef(k.oid) AS definition
 FROM pg_catalog.pg_constraint AS k JOIN pg_catalog.pg_class AS c ON c.oid=k.conrelid
 JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 WHERE n.nspname IN ('public','storage') ORDER BY n.nspname,c.relname,k.conname) x where x.schema='public' and x.relation in ('profiles','orders','payments','purchases','referrals','referral_settings','wallet_ledger','wallet_credit_policy','wallet_credit_consumption','wallet_order_reservations','first_discount_reservations','first_purchase_identities','payment_captures','payment_compensations')),
'indexes',(select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) from (SELECT n.nspname AS schema,t.relname AS relation,i.relname AS name,
 x.indisvalid AS valid,x.indisready AS ready,x.indisunique AS unique,
 pg_catalog.pg_get_indexdef(i.oid) AS definition
 FROM pg_catalog.pg_index AS x JOIN pg_catalog.pg_class AS i ON i.oid=x.indexrelid
 JOIN pg_catalog.pg_class AS t ON t.oid=x.indrelid JOIN pg_catalog.pg_namespace AS n ON n.oid=t.relnamespace
 WHERE n.nspname IN ('public','storage') ORDER BY n.nspname,t.relname,i.relname) x where x.schema='public' and x.relation in ('profiles','orders','payments','purchases','referrals','referral_settings','wallet_ledger','wallet_credit_policy','wallet_credit_consumption','wallet_order_reservations','first_discount_reservations','first_purchase_identities','payment_captures','payment_compensations')),
'triggers',(select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) from (SELECT n.nspname AS schema,c.relname AS relation,t.tgname AS name,
 t.tgenabled AS enabled,pg_catalog.pg_get_triggerdef(t.oid) AS definition
 FROM pg_catalog.pg_trigger AS t JOIN pg_catalog.pg_class AS c ON c.oid=t.tgrelid
 JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 WHERE n.nspname IN ('public','storage') AND NOT t.tgisinternal ORDER BY n.nspname,c.relname,t.tgname) x where x.schema='public' and x.relation in ('profiles','orders','payments','purchases','referrals','referral_settings','wallet_ledger','wallet_credit_policy','wallet_credit_consumption','wallet_order_reservations','first_discount_reservations','first_purchase_identities','payment_captures','payment_compensations')),
'policies',(select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) from (SELECT * FROM pg_catalog.pg_policies WHERE schemaname IN ('public','storage') ORDER BY schemaname,tablename,policyname) x where x.schemaname='public' and x.tablename in ('profiles','orders','payments','purchases','referrals','referral_settings','wallet_ledger','wallet_credit_policy','wallet_credit_consumption','wallet_order_reservations','first_discount_reservations','first_purchase_identities','payment_captures','payment_compensations')),
'session',jsonb_build_object('observed_at',clock_timestamp(),'database',current_database(),'user',current_user,'version',version(),'isolation',current_setting('transaction_isolation'),'default_isolation',current_setting('default_transaction_isolation'),'read_only',current_setting('transaction_read_only'),'statement_timeout',current_setting('statement_timeout'),'lock_timeout',current_setting('lock_timeout'),'idle_timeout',current_setting('idle_in_transaction_session_timeout')),
'ledger',(select jsonb_agg(jsonb_build_object('version',version,'name',name,'statement_count',cardinality(statements),'statements_sha256',encode(sha256(convert_to(array_to_string(statements,E'\n'),'UTF8')),'hex')) order by version) from supabase_migrations.schema_migrations),
'ledger_identity',(select jsonb_build_object('a_version',a.version,'a_name',a.name,'a_count',cardinality(a.statements),'b_version',b.version,'b_name',b.name,'b_count',cardinality(b.statements),'same_stored_statements',a.statements is not distinct from b.statements) from supabase_migrations.schema_migrations a cross join supabase_migrations.schema_migrations b where a.version='20260801' and b.version='20260801150000'),
'settings',(select jsonb_agg(to_jsonb(s)) from (select enabled,friend_discount_percent,friend_discount_max,referrer_credit_amount,credit_hold_days,credit_expiry_days,wallet_max_percent,wallet_product_types,apply_window_days,require_verified_phone,max_referrals_per_user from public.referral_settings where id=true) s),
'role_database_overrides',(select coalesce(jsonb_agg(jsonb_build_object('database',d.datname,'role',r.rolname,'setting',v.setting)),'[]'::jsonb) from pg_db_role_setting s left join pg_database d on d.oid=s.setdatabase left join pg_roles r on r.oid=s.setrole cross join lateral unnest(s.setconfig) v(setting) where split_part(v.setting,'=',1) in ('default_transaction_isolation','transaction_isolation','statement_timeout','lock_timeout','idle_in_transaction_session_timeout','transaction_timeout','pgrst.db_pre_request','pgrst.db_tx_end','pgrst.db_anon_role','pgrst.db_schemas')),
'effective_privileges',(select jsonb_agg(to_jsonb(x)) from (select role,has_function_privilege(role,'public.wallet_lock_order_parties(text)','execute') helper_execute,has_function_privilege(role,'public.apply_referral_code(text)','execute') attribution_execute,has_function_privilege(role,'public.settle_play_purchase(uuid,text,text,text,text,timestamptz)','execute') play_execute,has_function_privilege(role,'public.finish_razorpay_compensation(text,uuid,text)','execute') compensation_execute from (values ('anon'),('authenticated'),('service_role')) v(role)) x),
'caller_scan',(select coalesce(jsonb_agg(jsonb_build_object('signature',p.oid::regprocedure::text,'schema',n.nspname,'sha256',encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex')) order by p.oid::regprocedure::text),'[]'::jsonb) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where p.prokind='f' and n.nspname not in ('pg_catalog','information_schema') and (p.prosrc ilike '%wallet_lock_order_parties%' or p.prosrc ilike '%apply_referral_code%' or p.prosrc ilike '%repeatable read%' or p.prosrc ilike '%serializable%' or p.prosrc ilike '%set transaction%'))
) AS verification;
COMMIT;
