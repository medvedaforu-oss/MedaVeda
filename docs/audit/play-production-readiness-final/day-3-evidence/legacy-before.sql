-- Synthetic fixtures on actual pre-lane financial bodies; persist only locally.
create schema day3_test;
create table day3_test.ids(kind text primary key, id text);
do $$ declare j record; r jsonb; o public.orders%rowtype;
begin
  assert inet_server_addr() is null and current_database()='ap_ci_day3_subset';
  select * into j from public.claim_play_price_sync();
  assert public.finish_play_price_sync(49,j.lease_id,j.candidate_sku,'buy');
  r:=public.create_play_order('5eed0000-0000-0000-0000-00000000000b','seed_product');
  assert r->>'ok'='true';
  insert into day3_test.ids values('paid',r->>'order_id');
  select * into o from public.orders where id=r->>'order_id';
  r:=public.settle_play_purchase(o.user_id,o.id,o.product_id,o.play_sku,'day3-synthetic-paid-token',now());
  assert r->>'ok'='true';
  assert public.play_entitlement_committed(o.id,'day3-synthetic-paid-token');
  insert into auth.users(id,email) values('d3333333-3333-4333-8333-333333333333','day3-synthetic@example.invalid');
  update public.profiles set course_id='bams' where id='d3333333-3333-4333-8333-333333333333';
  r:=public.create_play_order('d3333333-3333-4333-8333-333333333333','seed_product');
  assert r->>'ok'='true';
  insert into day3_test.ids values('unpaid',r->>'order_id');
  update public.orders set purchase_token='day3-synthetic-pending-token' where id=r->>'order_id';
end $$;
create table day3_test.rows_before as
select 'orders' kind, coalesce(jsonb_agg(to_jsonb(x) order by id),'[]') rows from public.orders x
union all select 'purchases',coalesce(jsonb_agg(to_jsonb(x) order by id),'[]') from public.purchases x
union all select 'payments',coalesce(jsonb_agg(to_jsonb(x) order by id),'[]') from public.payments x
union all select 'wallet',coalesce(jsonb_agg(to_jsonb(x) order by id),'[]') from public.wallet_ledger x
union all select 'referrals',coalesce(jsonb_agg(to_jsonb(x) order by to_jsonb(x)::text),'[]') from public.referrals x;
create table day3_test.protected_functions as
select p.oid,p.proname,p.prosrc,p.proacl,p.proconfig from pg_proc p
join pg_namespace n on n.oid=p.pronamespace where n.nspname='public'
and (p.proname like '%razorpay%' or p.proname like '%wallet%' or p.proname like '%referral%'
     or p.proname in ('create_priced_order','reverse_play_payment','handle_payment_refund'));
create table day3_test.settlement_before as select prosrc from pg_proc
where oid='public.settle_play_purchase(uuid,text,text,text,text,timestamptz)'::regprocedure;
select 'PASS real old creator and six-argument settlement with committed entitlement; pending fixture retained';
