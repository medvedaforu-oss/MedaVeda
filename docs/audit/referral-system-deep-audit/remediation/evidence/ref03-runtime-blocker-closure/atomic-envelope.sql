-- REF-03 REVIEW ARTIFACT. Production execution is NOT authorized.
-- psql -X -v ON_ERROR_STOP=1; caller pins the ledger-manifest bytes and SHA256.
-- ref03_ledger_baseline is JSON from that reviewed manifest, never a live auto-baseline.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL lock_timeout='2s';
SET LOCAL statement_timeout='30s';
SET LOCAL idle_in_transaction_session_timeout='30s';
SET LOCAL transaction_timeout='90s';
LOCK TABLE supabase_migrations.schema_migrations IN EXCLUSIVE MODE;
CREATE TEMP TABLE ref03_expected_ledger(value jsonb) ON COMMIT DROP;
INSERT INTO ref03_expected_ledger VALUES (:'ref03_ledger_baseline'::jsonb);
DO $ref03_preflight$
BEGIN
 IF (SELECT jsonb_agg(jsonb_build_object('version',r->>'version','name',r->>'name') ORDER BY r->>'version')
     FROM ref03_expected_ledger CROSS JOIN LATERAL jsonb_array_elements(value) r)
    IS DISTINCT FROM '[{"version": "20260701000000", "name": "baseline_live_schema"}, {"version": "20260718", "name": "payment_backend"}, {"version": "20260721", "name": "admin_orders_purchases_access"}, {"version": "20260801", "name": "razorpay_webhook_atomic_grant"}, {"version": "20260801150000", "name": "razorpay_webhook_atomic_grant"}, {"version": "20260919120000", "name": "multi_course_and_referrals"}, {"version": "20260919130000", "name": "referral_history_rpc"}, {"version": "20260920120000", "name": "null_year_course_fallback"}, {"version": "20260920130000", "name": "app_config"}, {"version": "20260920140000", "name": "default_new_profile_course"}, {"version": "20260921120000", "name": "analytics_retention"}, {"version": "20260921130000", "name": "account_deletion_support"}, {"version": "20260922100000", "name": "phase1a_sync_and_order_security"}, {"version": "20260923100000", "name": "signup_profile_fields"}, {"version": "20260924100000", "name": "critical1_lock_settlement_functions"}, {"version": "20260924110000", "name": "critical2_orders_server_only"}, {"version": "20260924120000", "name": "critical3_storage_profiles_rls"}, {"version": "20260924130000", "name": "signup_name_phone_and_backfill"}, {"version": "20260924140000", "name": "auth_rate_limits"}, {"version": "20260924150000", "name": "free_preview"}, {"version": "20260925100000", "name": "phase2_referral_config_and_product_type"}, {"version": "20260925110000", "name": "phase2_wallet_ledger"}, {"version": "20260925120000", "name": "phase2_orders_pricing_and_settlement"}, {"version": "20260925130000", "name": "drop_debug_whoami"}, {"version": "20260925140000", "name": "phase2_single_use_friend_discount"}, {"version": "20260926100000", "name": "batch1_refund_dispute_revoke_access"}, {"version": "20260926110000", "name": "batch1_settle_wallet_and_flags"}, {"version": "20260926120000", "name": "batch1_block_owned_product"}, {"version": "20260926130000", "name": "batch1_hygiene"}, {"version": "20260927100000", "name": "f7_drop_legacy_admin_policies"}, {"version": "20260927110000", "name": "f8_revoke_excess_grants"}, {"version": "20260927120000", "name": "batch3_referral_hardening"}, {"version": "20260927130000", "name": "batch3b_antifarming"}, {"version": "20260928100000", "name": "referral_settings_limits_and_audit"}, {"version": "20260928110000", "name": "referral_off_blocks_wallet"}, {"version": "20260929100000", "name": "high_phone_change_rpc_and_notes_storage"}, {"version": "20260930100000", "name": "medium_db_hardening"}, {"version": "20260930110000", "name": "low_grants_tightening"}, {"version": "20261001100000", "name": "admin_mfa_aal2"}, {"version": "20261012100000", "name": "google_play_ucb"}, {"version": "20261012110000", "name": "google_play_refunds"}, {"version": "20261012120000", "name": "ucb_partial_refunds"}, {"version": "20261013090000", "name": "ucb_atomic_completion"}, {"version": "20261013100000", "name": "wallet_reservations"}, {"version": "20261013110000", "name": "play_void_cursor"}, {"version": "20261014100000", "name": "payment_audit_capture_inbox"}, {"version": "20261014110000", "name": "payment_job_leases"}, {"version": "20261015100000", "name": "play_payment_jobs"}, {"version": "20261015120000", "name": "play_entitlement_order_snapshot"}, {"version": "20261016090000", "name": "free_video_access"}, {"version": "20261016100000", "name": "play_catalog_sync"}, {"version": "20261018100000", "name": "verified_quiz_attempts"}, {"version": "20261018110000", "name": "trusted_note_uploads"}, {"version": "20261018120000", "name": "note_upload_deleted_retry"}, {"version": "20261018130000", "name": "note_pdf_quarantine"}, {"version": "20261019150000", "name": "play_catalog_queue_fences"}, {"version": "20261019151000", "name": "play_duplicate_settlement_result"}, {"version": "20261020100000", "name": "notes_service_reads"}, {"version": "20261020101000", "name": "maintenance_mode_read"}, {"version": "20261020102000", "name": "correct_stale_store_url"}, {"version": "20261020103000", "name": "first_purchase_identity_retention"}, {"version": "20261020104000", "name": "course_wide_content_browsing"}, {"version": "20261020105000", "name": "quiz_answer_read_boundary"}, {"version": "20261020110000", "name": "admin_url_mfa"}, {"version": "20261104100000", "name": "razorpay_snapshot_discount_retry"}, {"version": "20261104110000", "name": "course_year_profile_confirmation"}, {"version": "20261108100000", "name": "notes_choice_checkout"}, {"version": "20261109100000", "name": "billing_settlement_recovery"}, {"version": "20261109120000", "name": "isolated_nonplay_test"}, {"version": "20261110100000", "name": "mv003_razorpay_entitlement_commitment"}, {"version": "20261110120000", "name": "mv005_razorpay_order_transitions"}, {"version": "20261110130000", "name": "mv006_purchase_ownership_guard"}, {"version": "20261111100000", "name": "phase_c_final_mv003_commitment"}, {"version": "20261111110000", "name": "phase_c_play_entitlement_snapshot"}, {"version": "20261111120000", "name": "p0_classified_reversal_commitment"}, {"version": "20261111175746", "name": "all_row_foreign_key_indexes"}, {"version": "20261112104610", "name": "audit_batch1_refund_revocation"}, {"version": "20261112150427", "name": "audit_checkout_publication_guard"}, {"version": "20261114040000", "name": "fix3_content_push_and_delete_guards"}, {"version": "20261114040100", "name": "fix3_flag_resolution_row_count"}, {"version": "20261114050000", "name": "fix4_new_sales_disabled"}, {"version": "20261114050200", "name": "fix4_notification_requests"}, {"version": "20261114050300", "name": "fix4_snapshot_rpcs"}, {"version": "20261114050400", "name": "fix4_identity_retention_schedule"}, {"version": "20261114090000", "name": "fix5_wallet_expiry_facts"}, {"version": "20261118172019", "name": "question_papers"}, {"version": "20261124063324", "name": "play_terminal_recovery"}, {"version": "20261124064112", "name": "admin_catalog_readiness_and_revisions"}, {"version": "20261124142010", "name": "play_india_price_validation"}, {"version": "20261125134113", "name": "question_papers_exam_sessions"}, {"version": "20261125210000", "name": "restore_admin_product_entrypoint_privileges"}, {"version": "20261125210100", "name": "drop_redundant_play_sku_unique_constraint"}, {"version": "20261126084815", "name": "razorpay_compensation_consumer_fence"}, {"version": "20261126160000", "name": "question_paper_public_catalog"}, {"version": "20261126190000", "name": "private_purchase_history"}, {"version": "20261127130000", "name": "purchase_content_destinations"}]'::jsonb THEN
   RAISE EXCEPTION 'STOP: manifest version/name inventory';
 END IF;
 IF (select jsonb_agg(jsonb_build_object('version',version,'name',name,
 'statement_count',cardinality(statements),
 'statements_sha256',encode(sha256(convert_to(array_to_string(statements,E'\n'),'UTF8')),'hex'))
 order by version) from supabase_migrations.schema_migrations) IS DISTINCT FROM (SELECT value FROM ref03_expected_ledger) THEN
   RAISE EXCEPTION 'STOP: ledger baseline or already installed version';
 END IF;
 IF (select jsonb_agg(jsonb_build_object(
 'signature', p.oid::regprocedure::text,
 'sha256', encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex'),
 'owner',pg_get_userbyid(p.proowner),'acl',p.proacl::text,
 'volatility',p.provolatile,'definer',p.prosecdef,'settings',p.proconfig)
 order by p.oid::regprocedure::text) from pg_proc p
 where p.oid in ('public.apply_referral_code(text)'::regprocedure,
                'public.wallet_lock_order_parties(text)'::regprocedure)) IS DISTINCT FROM '[{"acl": "{postgres=X/postgres,authenticated=X/postgres,service_role=X/postgres}", "owner": "postgres", "sha256": "59c80fa05438f5f7db799a17e876262ff9103d759b0c9799d79154426b920fe4", "definer": true, "settings": ["search_path=public"], "signature": "apply_referral_code(text)", "volatility": "v"}, {"acl": "{postgres=X/postgres}", "owner": "postgres", "sha256": "3e671f9e73d369bbfee4a02e5a9b4d528120505d1459239937e279a520613e84", "definer": true, "settings": ["search_path=public"], "signature": "wallet_lock_order_parties(text)", "volatility": "v"}]'::jsonb THEN
   RAISE EXCEPTION 'STOP: function baseline';
 END IF;
END $ref03_preflight$;
CREATE TEMP TABLE ref03_ledger_before ON COMMIT DROP AS
 SELECT * FROM supabase_migrations.schema_migrations;
-- BEGIN EXACT VERIFIED FUNCTION BYTES
create or replace function public.apply_referral_code(p_code text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := auth.uid();
  v_settings public.referral_settings%rowtype;
  v_referrer public.profiles%rowtype;
  v_caller public.profiles%rowtype;
  v_referral_count integer;
  v_code text;
begin
  if v_uid is null then
    return jsonb_build_object('status', 'error', 'message', 'Not authenticated.');
  end if;
  if p_code is null or length(trim(p_code)) = 0 then
    return jsonb_build_object('status', 'invalid_code', 'message', 'Please enter a referral code.');
  end if;
  v_code := upper(trim(p_code));

  -- 10 attempts per user per hour: enough for typos, useless for guessing codes.
  if not public.rate_limit_hit('apply-referral:' || v_uid::text, 10, 3600) then
    return jsonb_build_object('status', 'rate_limited', 'message', 'Too many attempts. Please try again later.');
  end if;

  select * into v_settings from public.referral_settings where id = true;
  if v_settings is null or not v_settings.enabled then
    return jsonb_build_object('status', 'disabled', 'message', 'Referrals are not available right now.');
  end if;

  perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_uid::text, 0));

  select * into v_caller from public.profiles where id = v_uid;
  if v_caller is null then
    return jsonb_build_object('status', 'error', 'message', 'Profile not found.');
  end if;
  if v_settings.require_verified_phone and not v_caller.mobile_verified then
    return jsonb_build_object('status', 'phone_not_verified', 'message', 'Verify your mobile number to use a referral code.');
  end if;

  select * into v_referrer from public.profiles where referral_code = v_code;
  if v_referrer is null then
    return jsonb_build_object('status', 'invalid_code', 'message', 'That referral code was not found.');
  end if;
  if v_referrer.id = v_uid then
    return jsonb_build_object('status', 'self_referral', 'message', 'You cannot refer yourself.');
  end if;
  if v_referrer.blocked then
    return jsonb_build_object('status', 'referrer_blocked', 'message', 'That referral code is no longer active.');
  end if;
  -- An unverified referrer's code behaves exactly like an unknown one.
  if v_settings.require_verified_phone and not v_referrer.mobile_verified then
    return jsonb_build_object('status', 'invalid_code', 'message', 'That referral code was not found.');
  end if;
  if exists (select 1 from public.referrals where referred_id = v_uid) then
    return jsonb_build_object('status', 'already_referred', 'message', 'A referral code has already been applied to your account.');
  end if;
  if v_caller.created_at < now() - make_interval(days => v_settings.apply_window_days) then
    return jsonb_build_object('status', 'too_late', 'message', 'Referral codes can only be used when you sign up.');
  end if;
  if exists (select 1 from public.purchases where user_id = v_uid and status = 'success')
     or exists (select 1 from public.orders where user_id = v_uid and status = 'paid') then
    return jsonb_build_object('status', 'already_purchased', 'message', 'Referral codes must be applied before your first purchase.');
  end if;

  -- same email / phone already bought under another (maybe deleted) account: not a first purchase
  if public.has_prior_purchase_identity(v_uid) then
    return jsonb_build_object('status', 'already_purchased', 'message', 'Referral codes must be applied before your first purchase.');
  end if;

  if v_settings.max_referrals_per_user is not null then
    -- One applier at a time per referrer, so the count below cannot go stale.
    perform pg_advisory_xact_lock(hashtextextended('referrer:' || v_referrer.id::text, 0));
    select count(*) into v_referral_count from public.referrals
     where referrer_id = v_referrer.id and status <> 'rejected';
    if v_referral_count >= v_settings.max_referrals_per_user then
      return jsonb_build_object('status', 'referrer_limit_reached', 'message', 'That referral code has reached its usage limit.');
    end if;
  end if;

  insert into public.referrals (referrer_id, referred_id, code_used, status)
  values (v_referrer.id, v_uid, v_code, 'pending');

  return jsonb_build_object('status', 'success', 'message', 'Referral applied successfully.');
exception
  when unique_violation then
    return jsonb_build_object('status', 'already_referred', 'message', 'A referral code has already been applied to your account.');
end;
$$;

create or replace function public.wallet_lock_order_parties(p_order text)
returns void language plpgsql security definer set search_path=public as $$
declare u uuid; v_buyer uuid;
begin
 select user_id into v_buyer from public.orders where id=p_order;
 if v_buyer is not null then
  perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_buyer::text, 0));
 end if;
 for u in select uid from (
  select user_id uid from public.orders where id=p_order
  union select r.referrer_id from public.referrals r join public.orders o on o.user_id=r.referred_id where o.id=p_order
  union select user_id from public.wallet_ledger where order_id=p_order and entry_type='credit' and source='referral_reward'
 ) parties where uid is not null order by uid
 loop perform pg_advisory_xact_lock(hashtextextended('wallet:'||u::text,0)); end loop;
end $$;
-- END EXACT VERIFIED FUNCTION BYTES
INSERT INTO supabase_migrations.schema_migrations(version,name,statements)
VALUES ('20261129210503','ref03_transaction_coordination',ARRAY[$ref03_payload$-- PROPOSAL FOR OWNER REVIEW ONLY. NOT A MIGRATION. DO NOT DEPLOY.
-- Tested only in disposable PostgreSQL, READ COMMITTED.
BEGIN;
create or replace function public.apply_referral_code(p_code text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := auth.uid();
  v_settings public.referral_settings%rowtype;
  v_referrer public.profiles%rowtype;
  v_caller public.profiles%rowtype;
  v_referral_count integer;
  v_code text;
begin
  if v_uid is null then
    return jsonb_build_object('status', 'error', 'message', 'Not authenticated.');
  end if;
  if p_code is null or length(trim(p_code)) = 0 then
    return jsonb_build_object('status', 'invalid_code', 'message', 'Please enter a referral code.');
  end if;
  v_code := upper(trim(p_code));

  -- 10 attempts per user per hour: enough for typos, useless for guessing codes.
  if not public.rate_limit_hit('apply-referral:' || v_uid::text, 10, 3600) then
    return jsonb_build_object('status', 'rate_limited', 'message', 'Too many attempts. Please try again later.');
  end if;

  select * into v_settings from public.referral_settings where id = true;
  if v_settings is null or not v_settings.enabled then
    return jsonb_build_object('status', 'disabled', 'message', 'Referrals are not available right now.');
  end if;

  perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_uid::text, 0));

  select * into v_caller from public.profiles where id = v_uid;
  if v_caller is null then
    return jsonb_build_object('status', 'error', 'message', 'Profile not found.');
  end if;
  if v_settings.require_verified_phone and not v_caller.mobile_verified then
    return jsonb_build_object('status', 'phone_not_verified', 'message', 'Verify your mobile number to use a referral code.');
  end if;

  select * into v_referrer from public.profiles where referral_code = v_code;
  if v_referrer is null then
    return jsonb_build_object('status', 'invalid_code', 'message', 'That referral code was not found.');
  end if;
  if v_referrer.id = v_uid then
    return jsonb_build_object('status', 'self_referral', 'message', 'You cannot refer yourself.');
  end if;
  if v_referrer.blocked then
    return jsonb_build_object('status', 'referrer_blocked', 'message', 'That referral code is no longer active.');
  end if;
  -- An unverified referrer's code behaves exactly like an unknown one.
  if v_settings.require_verified_phone and not v_referrer.mobile_verified then
    return jsonb_build_object('status', 'invalid_code', 'message', 'That referral code was not found.');
  end if;
  if exists (select 1 from public.referrals where referred_id = v_uid) then
    return jsonb_build_object('status', 'already_referred', 'message', 'A referral code has already been applied to your account.');
  end if;
  if v_caller.created_at < now() - make_interval(days => v_settings.apply_window_days) then
    return jsonb_build_object('status', 'too_late', 'message', 'Referral codes can only be used when you sign up.');
  end if;
  if exists (select 1 from public.purchases where user_id = v_uid and status = 'success')
     or exists (select 1 from public.orders where user_id = v_uid and status = 'paid') then
    return jsonb_build_object('status', 'already_purchased', 'message', 'Referral codes must be applied before your first purchase.');
  end if;

  -- same email / phone already bought under another (maybe deleted) account: not a first purchase
  if public.has_prior_purchase_identity(v_uid) then
    return jsonb_build_object('status', 'already_purchased', 'message', 'Referral codes must be applied before your first purchase.');
  end if;

  if v_settings.max_referrals_per_user is not null then
    -- One applier at a time per referrer, so the count below cannot go stale.
    perform pg_advisory_xact_lock(hashtextextended('referrer:' || v_referrer.id::text, 0));
    select count(*) into v_referral_count from public.referrals
     where referrer_id = v_referrer.id and status <> 'rejected';
    if v_referral_count >= v_settings.max_referrals_per_user then
      return jsonb_build_object('status', 'referrer_limit_reached', 'message', 'That referral code has reached its usage limit.');
    end if;
  end if;

  insert into public.referrals (referrer_id, referred_id, code_used, status)
  values (v_referrer.id, v_uid, v_code, 'pending');

  return jsonb_build_object('status', 'success', 'message', 'Referral applied successfully.');
exception
  when unique_violation then
    return jsonb_build_object('status', 'already_referred', 'message', 'A referral code has already been applied to your account.');
end;
$$;

create or replace function public.wallet_lock_order_parties(p_order text)
returns void language plpgsql security definer set search_path=public as $$
declare u uuid; v_buyer uuid;
begin
 select user_id into v_buyer from public.orders where id=p_order;
 if v_buyer is not null then
  perform pg_advisory_xact_lock(hashtextextended('referral-eligibility:' || v_buyer::text, 0));
 end if;
 for u in select uid from (
  select user_id uid from public.orders where id=p_order
  union select r.referrer_id from public.referrals r join public.orders o on o.user_id=r.referred_id where o.id=p_order
  union select user_id from public.wallet_ledger where order_id=p_order and entry_type='credit' and source='referral_reward'
 ) parties where uid is not null order by uid
 loop perform pg_advisory_xact_lock(hashtextextended('wallet:'||u::text,0)); end loop;
end $$;
COMMIT;
$ref03_payload$]);
DO $ref03_postflight$
BEGIN
 IF (select jsonb_agg(jsonb_build_object(
 'signature', p.oid::regprocedure::text,
 'sha256', encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex'),
 'owner',pg_get_userbyid(p.proowner),'acl',p.proacl::text,
 'volatility',p.provolatile,'definer',p.prosecdef,'settings',p.proconfig)
 order by p.oid::regprocedure::text) from pg_proc p
 where p.oid in ('public.apply_referral_code(text)'::regprocedure,
                'public.wallet_lock_order_parties(text)'::regprocedure)) IS DISTINCT FROM '[{"acl": "{postgres=X/postgres,authenticated=X/postgres,service_role=X/postgres}", "owner": "postgres", "sha256": "b3b52263186eb6f8edec7fe67cf8f0f1e5739a1dc4b65987986e4d45e50121a7", "definer": true, "settings": ["search_path=public"], "signature": "apply_referral_code(text)", "volatility": "v"}, {"acl": "{postgres=X/postgres}", "owner": "postgres", "sha256": "782e1249449a6cd6d5ea2f34a5c09b08fbaff0312cb3ecae746bc9e80b7f024c", "definer": true, "settings": ["search_path=public"], "signature": "wallet_lock_order_parties(text)", "volatility": "v"}]'::jsonb THEN
   RAISE EXCEPTION 'STOP: replacement hashes or permissions';
 END IF;
 IF (SELECT count(*) FROM supabase_migrations.schema_migrations) <> 97
    OR EXISTS ((SELECT * FROM ref03_ledger_before EXCEPT
                SELECT * FROM supabase_migrations.schema_migrations WHERE version<>'20261129210503')
               UNION ALL
               (SELECT * FROM supabase_migrations.schema_migrations WHERE version<>'20261129210503'
                EXCEPT SELECT * FROM ref03_ledger_before)) THEN
   RAISE EXCEPTION 'STOP: historical ledger changed';
 END IF;
 IF NOT EXISTS (SELECT 1 FROM supabase_migrations.schema_migrations
    WHERE version='20261129210503' AND name='ref03_transaction_coordination' AND cardinality(statements)=1
    AND encode(sha256(convert_to(statements[1],'UTF8')),'hex')='2a4fe2f77bdf33296b51ba9a6747c1906ee75f5294e11d7cb12d4ab06985a878') THEN
   RAISE EXCEPTION 'STOP: original payload ledger evidence';
 END IF;
END $ref03_postflight$;
COMMIT;
