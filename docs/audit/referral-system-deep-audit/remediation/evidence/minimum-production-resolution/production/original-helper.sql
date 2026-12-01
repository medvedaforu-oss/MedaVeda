CREATE OR REPLACE FUNCTION public.wallet_lock_order_parties(p_order text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare u uuid;
begin
 for u in select uid from (
  select user_id uid from public.orders where id=p_order
  union select r.referrer_id from public.referrals r join public.orders o on o.user_id=r.referred_id where o.id=p_order
  union select user_id from public.wallet_ledger where order_id=p_order and entry_type='credit' and source='referral_reward'
 ) parties where uid is not null order by uid
 loop perform pg_advisory_xact_lock(hashtextextended('wallet:'||u::text,0)); end loop;
end $function$
