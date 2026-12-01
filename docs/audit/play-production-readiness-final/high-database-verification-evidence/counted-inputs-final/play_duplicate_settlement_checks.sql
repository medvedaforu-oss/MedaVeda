set plpgsql.check_asserts=on;
create temporary table phase2_assertions(n integer);
insert into phase2_assertions values(0);
create function pg_temp.phase2_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.phase2_assertions set n=n+1;
$count$;
begin;
do $$
declare j record; first_order jsonb; second_order jsonb; result jsonb;
begin
  select * into j from public.claim_play_price_sync();
  assert public.finish_play_price_sync(49,j.lease_id,j.candidate_sku,'buy'); perform pg_temp.phase2_assertion_passed();
  first_order:=public.create_play_order('5eed0000-0000-0000-0000-00000000000b','seed_product','production');
  second_order:=public.create_play_order('5eed0000-0000-0000-0000-00000000000b','seed_product','production');
  result:=public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b',
    first_order->>'order_id','seed_product',j.candidate_sku,'qa-first-duplicate-token',now(),'production');
  assert (result->>'ok')::boolean and not (result->>'duplicate')::boolean; perform pg_temp.phase2_assertion_passed();
  result:=public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b',
    second_order->>'order_id','seed_product',j.candidate_sku,'qa-second-duplicate-token',now(),'production');
  assert (result->>'ok')::boolean and (result->>'duplicate')::boolean; perform pg_temp.phase2_assertion_passed();
  result:=public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b',
    second_order->>'order_id','seed_product',j.candidate_sku,'qa-second-duplicate-token',now(),'production');
  assert (result->>'already_settled')::boolean and coalesce((result->>'duplicate')::boolean,false),
    'duplicate purchase replay was reported as ordinary success'; perform pg_temp.phase2_assertion_passed();
  assert (select count(*)=1 from public.purchases where product_id='seed_product' and status='success'),
    'duplicate created another entitlement'; perform pg_temp.phase2_assertion_passed();
end $$;
select 'EXECUTED_ASSERTIONS='||n from pg_temp.phase2_assertions;
rollback;
