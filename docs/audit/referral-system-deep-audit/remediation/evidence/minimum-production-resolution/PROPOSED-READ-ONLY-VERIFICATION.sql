-- PREPARED ONLY. NOT EXECUTED. Separate explicit production-read approval required.
-- First verify project xbvenkfmesugrbjuufyw / organization wkqgfqmqukvhyyrlarzg.
-- Metadata and singleton policy projection only. No customer rows or RPC execution.
BEGIN READ ONLY;
SET LOCAL statement_timeout='10s';
SET LOCAL lock_timeout='2s';
SET LOCAL idle_in_transaction_session_timeout='15s';
SELECT current_user, current_setting('transaction_isolation') AS metadata_session_isolation,
       current_setting('default_transaction_isolation') AS metadata_default_isolation,
       current_setting('transaction_read_only') AS read_only, version();
SELECT version,name FROM supabase_migrations.schema_migrations ORDER BY version;
-- These two equal hashes in retained evidence do NOT identify the local identity migration.
-- Verify equality directly without exporting stored SQL or altering migration history.
SELECT a.version,a.name,cardinality(a.statements) AS statement_count,
       a.statements IS NOT DISTINCT FROM b.statements AS same_stored_statements
FROM supabase_migrations.schema_migrations a
CROSS JOIN supabase_migrations.schema_migrations b
WHERE a.version='20260801' AND b.version='20260801150000';
SELECT p.oid::regprocedure::text AS signature,pg_get_userbyid(p.proowner) AS owner,
       p.proacl,p.provolatile,p.prosecdef,p.proconfig,
       encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex') AS definition_sha256
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='public' AND p.prokind='f'
ORDER BY signature;
SELECT p.oid::regprocedure::text AS helper_caller
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='public' AND p.prokind='f' AND
 (p.prosrc ILIKE '%wallet_lock_order_parties%' OR p.prosrc ILIKE '%apply_referral_code%')
ORDER BY helper_caller;
SELECT coalesce(d.datname,'ALL') AS database,coalesce(r.rolname,'ALL') AS role,v.setting
FROM pg_db_role_setting s LEFT JOIN pg_database d ON d.oid=s.setdatabase
LEFT JOIN pg_roles r ON r.oid=s.setrole CROSS JOIN LATERAL unnest(s.setconfig) v(setting)
WHERE v.setting LIKE '%transaction_isolation=%' OR v.setting LIKE 'statement_timeout=%'
   OR v.setting LIKE 'lock_timeout=%';
SELECT role,has_function_privilege(role,'public.wallet_lock_order_parties(text)','execute') AS helper_execute,
 has_function_privilege(role,'public.apply_referral_code(text)','execute') AS attribution_execute,
 has_function_privilege(role,'public.settle_play_purchase(uuid,text,text,text,text,timestamptz)','execute') AS play_execute,
 has_function_privilege(role,'public.finish_razorpay_compensation(text,uuid,text)','execute') AS compensation_execute
FROM (VALUES('anon'),('authenticated'),('service_role')) v(role);
SELECT enabled,friend_discount_percent,friend_discount_max,referrer_credit_amount,
 credit_hold_days,credit_expiry_days,wallet_max_percent,wallet_product_types,
 apply_window_days,require_verified_phone,max_referrals_per_user
FROM public.referral_settings WHERE id=true;
SELECT c.relname,k.conname,k.contype,k.convalidated,pg_get_constraintdef(k.oid) AS definition
FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid
WHERE c.relnamespace='public'::regnamespace AND c.relname IN
 ('orders','payments','purchases','referrals','referral_settings','wallet_ledger',
  'wallet_credit_policy','wallet_credit_consumption','wallet_order_reservations',
  'first_discount_reservations','first_purchase_identities','payment_captures','payment_compensations')
ORDER BY c.relname,k.conname;
SELECT c.relname,c.relacl,c.relrowsecurity,c.relforcerowsecurity,
 pg_get_userbyid(c.relowner) AS owner
FROM pg_class c WHERE c.relnamespace='public'::regnamespace AND c.relname IN
 ('orders','payments','purchases','referrals','wallet_ledger','payment_captures','payment_compensations')
ORDER BY c.relname;
SELECT i.indexrelid::regclass::text AS name,i.indisvalid,i.indisready,pg_get_indexdef(i.indexrelid) AS definition
FROM pg_index i JOIN pg_class c ON c.oid=i.indrelid
WHERE c.relnamespace='public'::regnamespace AND c.relname IN
 ('orders','payments','purchases','referrals','wallet_ledger','payment_captures','payment_compensations')
ORDER BY name;
COMMIT;
-- A postgres metadata session cannot establish actual gateway/worker invocation isolation,
-- external privileged transaction ordering, effective deadlines or durable event retention.
-- Review that operational evidence separately; do not infer it from the first SELECT.
