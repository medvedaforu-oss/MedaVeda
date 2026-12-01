set plpgsql.check_asserts=on;
create temporary table medium_assertions(n integer);
insert into medium_assertions values(0);
create function pg_temp.medium_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.medium_assertions set n=n+1;
$count$;
-- Run against disposable local DB with 20261015120000 applied. Roll back fixtures.
begin;
insert into public.chapters(id,title,subject_id) values
  ('qa_new_chapter','Changed chapter','seed_s');
insert into public.play_price_tiers(price_inr,play_sku,active,purchase_option_id,verified_at)
  values(49,'notes_49',true,'buy',now())
  on conflict (play_sku) do update set active=true,verified_at=now();
update public.play_price_sync set candidate_sku='notes_49',status='ready',last_synced_at=now()
  where price_inr=49;

do $$
declare v_order text; v_result jsonb;
begin
  v_result:=public.create_play_order('5eed0000-0000-0000-0000-00000000000b','seed_product','production');
  assert v_result->>'ok'='true','Play order was not created'; perform pg_temp.medium_assertion_passed();
  v_order:=v_result->>'order_id';
  update public.products set chapter_id='qa_new_chapter' where id='seed_product';
  perform public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b',
    v_order,'seed_product','notes_49','qa-snapshot-token-000001',now(),'production');
  assert (select chapter_id='seed_c' and scope='chapter' and course_id='bams'
    from public.purchases where order_id=v_order), 'Play entitlement changed with catalog'; perform pg_temp.medium_assertion_passed();
  raise notice 'PASS Play entitlement uses immutable order snapshot';
end $$;

-- Both providers now use the authorized order entitlement snapshot.
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,
  amount,list_price,status,provider,razorpay_order_id)
values('qa_razor_snapshot','5eed0000-0000-0000-0000-00000000000b','seed_product',
  'chapter','seed_c','bams',49,49,'paid','razorpay','order_qa_razor_snapshot');
insert into public.purchases(id,user_id,order_id,product_id,scope,chapter_id,course_id,amount,status)
values('qa_razor_snapshot_purchase','5eed0000-0000-0000-0000-00000000000b',
  'qa_razor_snapshot','seed_product','chapter','qa_new_chapter','bams',49,'duplicate');
do $$ begin
  assert (select chapter_id='seed_c' from public.purchases
    where id='qa_razor_snapshot_purchase'), 'Razorpay order snapshot was not used'; perform pg_temp.medium_assertion_passed();
  raise notice 'PASS Razorpay entitlement insert uses order snapshot';
end $$;
select 'EXECUTED_ASSERTIONS='||n from pg_temp.medium_assertions;
rollback;
