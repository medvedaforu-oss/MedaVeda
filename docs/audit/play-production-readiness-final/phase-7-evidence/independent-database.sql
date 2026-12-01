-- Audit fixtures only. Full transaction rolls back. Not PostgREST acceptance.
begin;
set local plpgsql.check_asserts=on;
do $$ begin
 assert inet_server_addr() is null and current_database()='ap_ci_phase7';
 assert current_setting('listen_addresses')='';
end $$;
create temporary table p7_counts(n integer);
insert into p7_counts values(0);
create function pg_temp.p7_check(ok boolean, detail text) returns void language plpgsql security definer set search_path=pg_catalog,pg_temp as $$
begin
 if ok is distinct from true then raise exception 'Independent audit failed: %',detail; end if;
 update pg_temp.p7_counts set n=n+1;
end $$;
insert into auth.users(id,email) values ('77777777-7777-4777-8777-777777777777','phase7@example.invalid');
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status,provider,play_sku,play_order_lane,created_at)
select 'p7_'||lpad(i::text,6,'0'),'5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,
 (array['created','paid','cancelled','refunded','failed'])[1+(i%5)],'play','p7_sku','production','2026-01-01'::timestamptz from generate_series(1,1257) i;
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status,provider,play_sku,play_order_lane)
values ('p7_foreign','77777777-7777-4777-8777-777777777777','seed_product','chapter','seed_c','bams',49,49,'paid','play','p7_sku','production'),
 ('p7_held','5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,'created','play','p7_sku','standalone_test');
set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated"}';
select pg_temp.p7_check((select count(*)=1 from public.orders where user_id=auth.uid() and provider='play' and id='p7_001256'),'exact later order visible to owner');
select pg_temp.p7_check((select count(*)=0 from public.orders where id='p7_foreign'),'RLS foreign exact denial');
select pg_temp.p7_check((select count(*)=0 from public.orders where id='p7_missing'),'missing exact order');
-- Actual recovery projection must remain readable without receipt columns.
select pg_temp.p7_check((select count(*)=1 from (select id,user_id,product_id,amount,status,provider,play_sku,razorpay_order_id,razorpay_payment_id,created_at,updated_at,scope,chapter_id,subject_id,year_id,year_ids,course_id from public.orders where id='p7_001256') o),'complete current projection');
select pg_temp.p7_check(not has_column_privilege('authenticated','public.orders','purchase_token','SELECT'),'private token');
select pg_temp.p7_check(not has_column_privilege('authenticated','public.orders','external_transaction_token','SELECT'),'private external token');
select pg_temp.p7_check(not has_function_privilege('authenticated','public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)','EXECUTE'),'client settlement denial');
select pg_temp.p7_check(not has_function_privilege('service_role','public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)','EXECUTE'),'internal settlement inaccessible to service role');
select pg_temp.p7_check(coalesce((public.get_my_play_fulfillment('p7_001256')->>'success')::boolean,false)=false,'paid status without committed fulfillment denies');
do $$
declare cursor_id text; upper_id text; found_ids text[]:='{}'; item record; batch_count integer; cap integer;
begin
 foreach cap in array array[1,17,127,200] loop
  cursor_id:=null;found_ids:='{}';
  select id into upper_id from public.orders where user_id=auth.uid() and provider='play' and play_sku='p7_sku' and id like 'p7_0%' order by id desc limit 1;
  loop
   batch_count:=0;
   for item in select id from public.orders where user_id=auth.uid() and provider='play' and play_sku='p7_sku' and id<=upper_id and (cursor_id is null or id>cursor_id) order by id asc limit cap loop
    perform pg_temp.p7_check(not item.id=any(found_ids),'no duplicate keyset row');
    found_ids:=array_append(found_ids,item.id);cursor_id:=item.id;batch_count:=batch_count+1;
   end loop;
   exit when batch_count=0;
  end loop;
  perform pg_temp.p7_check(cardinality(found_ids)=1257,'same-time keyset completeness with variable explicit limit');
  perform pg_temp.p7_check('p7_001257'=any(found_ids),'late-page target');
 end loop;
end $$;
reset role;
set local role authenticated;
set local request.jwt.claims='{"sub":"77777777-7777-4777-8777-777777777777","role":"authenticated"}';
select pg_temp.p7_check((select count(*)=0 from public.orders where id='p7_001256'),'account switch exact denial');
select pg_temp.p7_check(coalesce((public.get_my_play_fulfillment('p7_001256')->>'success')::boolean,false)=false,'foreign fulfillment denial');
reset role;
-- Financial fingerprints include all rows as JSON, with only digest retained.
create function pg_temp.p7_financial() returns text language sql as $$
 select md5(jsonb_build_array(
 (select coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.orders t),
 (select coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.payments t),
 (select coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.purchases t),
 (select coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.wallet_ledger t),
 (select coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.referrals t),
 (select coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.first_purchase_identities t)
 )::text)
$$;
do $$ declare before_hash text; result jsonb;
begin
 before_hash:=pg_temp.p7_financial();
 result:=public.create_play_order('5eed0000-0000-0000-0000-00000000000b','seed_product','standalone_test');
 perform pg_temp.p7_check(result->>'code'='standalone_test_isolation_hold','creation hold');
 result:=public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b','p7_held','seed_product','p7_sku','p7-synthetic-token',now(),'standalone_test');
 perform pg_temp.p7_check(result->>'code'='standalone_test_isolation_hold','settlement hold');
 result:=public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b','p7_held','seed_product','p7_sku','p7-synthetic-token',now(),'production');
 perform pg_temp.p7_check(result->>'code'='play_order_lane_mismatch','cross-lane denial');
 perform pg_temp.p7_check(before_hash=pg_temp.p7_financial(),'full financial rows unchanged by held/rejected operations');
end $$;
select pg_temp.p7_check((public.financial_retention_dry_run('2020-01-01')->>'mode')='REVIEW_ONLY','retention review only');
select pg_temp.p7_check((public.financial_retention_dry_run('2020-01-01')->>'eligible_for_deletion')='0','no retention deletion authorization');
select 'P7_SUCCESSFUL_CHECKS='||n from pg_temp.p7_counts;
rollback;
