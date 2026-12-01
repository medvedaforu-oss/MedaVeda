-- PROPOSED ONLY. Owner approval and exact project identity required first.
-- Works before/after lane addition. No customer identifiers, tokens or amounts returned.
begin read only;
set local lock_timeout='1s';
set local statement_timeout='15s';
with legacy as (
 select o.status,
   case when to_jsonb(o)->>'play_order_lane' in ('production','standalone_test')
     then to_jsonb(o)->>'play_order_lane' else 'unknown' end lane,
   o.purchase_token is not null token_present,
   o.play_purchase_option_id is not null buy_option_present,
   (o.external_transaction_token is not null or o.external_choice_bound_order_id is not null) external_choice,
   o.expires_at<now() expired,
   exists(select 1 from public.purchases p where p.order_id=o.id and p.user_id=o.user_id
     and p.product_id=o.product_id and p.status='success') recorded_success_purchase,
   exists(select 1 from public.payments p where p.order_id=o.id and p.user_id=o.user_id
     and p.provider='play' and p.status='success') recorded_success_payment
 from public.orders o where o.provider='play'
)
select status,lane,token_present,buy_option_present,external_choice,
 count(*) order_count,
 count(*) filter(where expired) expired_count,
 count(*) filter(where recorded_success_purchase) recorded_success_purchase_count,
 count(*) filter(where recorded_success_payment) recorded_success_payment_count
from legacy group by status,lane,token_present,buy_option_present,external_choice
order by status,lane,token_present,buy_option_present,external_choice;
-- These counts establish accounting status, never production/test provenance.
-- Token-less and cancelled/expired rows can still have external pending callbacks.
-- Zero rows cannot establish installed-client inventory or quiescent Edge handlers.
rollback;
