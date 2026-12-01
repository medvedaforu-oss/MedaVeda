-- PROPOSAL FOR OWNER REVIEW ONLY. NOT A MIGRATION. DO NOT DEPLOY.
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
