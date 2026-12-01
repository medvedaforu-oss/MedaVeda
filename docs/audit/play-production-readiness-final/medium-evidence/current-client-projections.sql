begin;
do $$ begin assert inet_server_addr() is null and current_database() ~ '^ap_ci_'; end $$;
set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated","aal":"aal1"}';
-- Current mobile ordersRepository.ts ORDER_FIELDS, unchanged by Phase 3.
select id,user_id,product_id,amount,status,provider,play_sku,razorpay_order_id,razorpay_payment_id,created_at,updated_at,scope,chapter_id,subject_id,year_id,year_ids,course_id from public.orders limit 0;
-- Current PaymentSuccess projection and token-free legacy restore relation fields.
select id,user_id,status,amount from public.orders limit 0;
select o.id,p.status from public.orders o left join public.purchases p on p.order_id=o.id limit 0;
select product_title,amount from public.purchases limit 0;
reset role;
-- Admin projections also depend only on these grants; RLS remains independent.
set local role authenticated;
select o.id,o.user_id,o.product_id,o.amount,o.status,o.razorpay_order_id,o.razorpay_payment_id,o.created_at,o.updated_at,o.scope,o.chapter_id,o.subject_id,o.year_id,o.year_ids,o.course_id,o.provider,o.play_sku,p.title,c.name
from public.orders o left join public.products p on p.id=o.product_id left join public.courses c on c.id=o.course_id limit 0;
reset role;
rollback;
