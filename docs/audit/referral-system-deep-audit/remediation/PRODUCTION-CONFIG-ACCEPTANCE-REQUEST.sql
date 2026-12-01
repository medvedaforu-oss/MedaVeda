-- PREPARED REQUEST ONLY. Owner approval for a named project/read-only identity required.
-- Do not run as part of local remediation. No customer/financial row retrieval.
begin read only;
set local statement_timeout = '10s';
set local lock_timeout = '1s';
select enabled, friend_discount_percent, friend_discount_max, referrer_credit_amount,
       credit_hold_days, credit_expiry_days, wallet_max_percent, wallet_product_types,
       apply_window_days, checkout_expiry_minutes, max_referrals_per_user, require_verified_phone
from public.referral_settings where id = true;
select version from supabase_migrations.schema_migrations
where version in ('20261126190100','20261126190200','20261127090000') order by version;
select p.oid::regprocedure::text as signature,
       encode(sha256(convert_to(p.prosrc,'UTF8')),'hex') as body_sha256,
       p.prosecdef,
       has_function_privilege('anon',p.oid,'execute') as anon_execute,
       has_function_privilege('authenticated',p.oid,'execute') as authenticated_execute,
       has_function_privilege('service_role',p.oid,'execute') as service_execute
from pg_proc p join pg_namespace n on n.oid=p.pronamespace
where n.nspname='public' and p.proname in
 ('apply_referral_code','wallet_lock_order_parties','settle_razorpay_payment',
  'create_play_order','settle_play_purchase','settle_play_purchase_lane_internal',
  'get_my_wallet','release_due_wallet_credits');
rollback;
