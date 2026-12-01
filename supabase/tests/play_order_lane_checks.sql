-- Focused C4.1 database regressions, PREPARED ONLY; not run in this task.
-- Requires the candidate migration on a separately authorized disposable local
-- database with support/seed.sql. Does not apply any migration. All fixtures roll back.
begin;
do $$ begin
  assert inet_server_addr() is null and current_database() ~ '^ap_(ci|play_lane)_',
    'Disposable local Unix-socket test database required';
end $$;

do $$
declare j record; prod jsonb; standalone jsonb; result jsonb; o public.orders%rowtype;
  buyer constant uuid := '5eed0000-0000-0000-0000-00000000000b';
begin
  -- Existing synthetic seed tier only: no provider request or catalog write.
  select * into j from public.claim_play_price_sync();
  assert public.finish_play_price_sync(49,j.lease_id,j.candidate_sku,'buy');
  result := public.create_play_order(buyer,'seed_product');
  assert result->>'code' = 'play_order_lane_required', 'old creator accepted an absent lane';
  result := public.create_play_order(buyer,'seed_product',null);
  assert result->>'code' = 'play_order_lane_required', 'NULL creation lane accepted';
  result := public.create_play_order(buyer,'seed_product','invalid');
  assert result->>'code' = 'play_order_lane_required', 'invalid creation lane accepted';

  prod := public.create_play_order(buyer,'seed_product','production');
  result := public.create_play_order(buyer,'seed_product','standalone_test');
  assert result->>'code' = 'standalone_test_isolation_hold', 'test creation was not held';
  assert prod->>'ok' = 'true', 'production creation unavailable';
  select * into o from public.orders where id = prod->>'order_id';
  standalone := jsonb_build_object('order_id','qa_lane_standalone');
  insert into public.orders select (jsonb_populate_record(null::public.orders,
    to_jsonb(o) || jsonb_build_object('id',standalone->>'order_id','play_order_lane','standalone_test'))).*;
  assert (select play_order_lane = 'production' from public.orders where id = prod->>'order_id');
  assert (select play_order_lane = 'standalone_test' from public.orders where id = standalone->>'order_id');
  select * into o from public.orders where id = prod->>'order_id';

  begin
    update public.orders set play_order_lane='standalone_test' where id=o.id;
    raise exception 'FAIL lane changed after creation';
  exception when insufficient_privilege then null; end;
  begin
    insert into public.orders select (jsonb_populate_record(null::public.orders,
      to_jsonb(o) || jsonb_build_object('id','qa_lane_missing','play_order_lane',null))).*;
    raise exception 'FAIL new unmarked Play order inserted';
  exception when check_violation then null; end;
  begin
    insert into public.orders select (jsonb_populate_record(null::public.orders,
      to_jsonb(o) || jsonb_build_object('id','qa_lane_invalid','play_order_lane','invalid'))).*;
    raise exception 'FAIL invalid lane inserted';
  exception when check_violation then null; end;

  -- Model a row that existed before the new column was added. This exception
  -- is test-fixture setup only; application roles have no such relabeling path.
  alter table public.orders disable trigger orders_play_lane_guard;
  insert into public.orders select (jsonb_populate_record(null::public.orders,
    to_jsonb(o) || jsonb_build_object('id','qa_lane_legacy','play_order_lane',null))).*;
  alter table public.orders enable trigger orders_play_lane_guard;
  begin
    update public.orders set play_order_lane='production' where id='qa_lane_legacy';
    raise exception 'FAIL unknown legacy lane guessed';
  exception when insufficient_privilege then null; end;

  result := public.settle_play_purchase(buyer,'qa_lane_legacy','seed_product',o.play_sku,
    'qa-lane-legacy-token',now(),'production');
  assert result->>'code' = 'play_order_lane_unknown', 'unknown order settled';
  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'qa-lane-production-token',now(),'standalone_test');
  assert result->>'code' = 'play_order_lane_mismatch', 'production order accepted standalone settlement';
  result := public.settle_play_purchase(buyer,standalone->>'order_id','seed_product',o.play_sku,
    'qa-lane-standalone-token',now(),'production');
  assert result->>'code' = 'play_order_lane_mismatch', 'standalone order accepted production settlement';
  assert not exists(select 1 from public.payments where order_id in
    ('qa_lane_legacy',prod->>'order_id',standalone->>'order_id')), 'rejection wrote payment';
  assert not exists(select 1 from public.purchases where order_id in
    ('qa_lane_legacy',prod->>'order_id',standalone->>'order_id')), 'rejection granted access';

  -- Simulate a legacy commitment made BEFORE rollout using the owner-only
  -- retained implementation. This is not available to any Edge/client role.
  result := public.settle_play_purchase_lane_internal(buyer,'qa_lane_legacy','seed_product',
    o.play_sku,'qa-lane-legacy-token',now());
  assert result->>'ok' = 'true';
  assert public.play_entitlement_committed('qa_lane_legacy','qa-lane-legacy-token'),
    'legacy committed entitlement lost';
  perform set_config('request.jwt.claim.sub',buyer::text,true);
  result := public.get_my_play_fulfillment('qa_lane_legacy');
  assert result->>'success' = 'true', 'owner cannot recover existing legacy fulfillment';
  assert (select play_order_lane is null from public.orders where id='qa_lane_legacy'), 'legacy lane inferred';
  perform set_config('request.jwt.claim.sub','00000000-0000-0000-0000-000000000001',true);
  result := public.get_my_play_fulfillment('qa_lane_legacy');
  assert result->>'success' <> 'true', 'foreign buyer recovered legacy fulfillment';
  perform set_config('request.jwt.claim.sub','',true);
  perform set_config('request.jwt.claims','{}',true);

  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'qa-lane-production-token',now(),null);
  assert result->>'code' = 'play_order_lane_required', 'NULL settlement lane accepted';
  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'qa-lane-production-token',now(),'invalid');
  assert result->>'code' = 'play_order_lane_required', 'invalid settlement lane accepted';

  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'qa-lane-production-token',now(),'production');
  assert result->>'ok' = 'true' and result->>'duplicate' = 'true', 'production settlement/duplicate guard changed';
  result := public.settle_play_purchase(buyer,standalone->>'order_id','seed_product',o.play_sku,
    'qa-lane-standalone-token',now(),'standalone_test');
  assert result->>'code' = 'standalone_test_isolation_hold', 'standalone settlement was not held';
  assert not exists(select 1 from public.payments where order_id=standalone->>'order_id');
  assert not exists(select 1 from public.purchases where order_id=standalone->>'order_id');
  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'qa-lane-production-token',now(),'production');
  assert result->>'already_settled' = 'true', 'paid replay recovery lost';
  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'qa-lane-production-token',now(),'standalone_test');
  assert result->>'code' = 'play_order_lane_mismatch', 'paid shortcut bypassed lane guard';
  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'qa-lane-production-token',now());
  assert result->>'code' = 'play_order_lane_required', 'old verifier can bypass lane guard';
  assert (select count(*)=1 from public.purchases where user_id=buyer and product_id='seed_product' and status='success'),
    'same-lane retries granted duplicate access';

  assert not has_function_privilege('service_role',
    'public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)','EXECUTE'),
    'Edge role can bypass settlement wrapper';
  assert not has_function_privilege('authenticated','public.create_play_order(uuid,text,text)','EXECUTE');
  assert not has_function_privilege('anon','public.create_play_order(uuid,text,text)','EXECUTE');
  assert not has_function_privilege('authenticated',
    'public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)','EXECUTE');
  assert not has_function_privilege('anon',
    'public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)','EXECUTE');
  assert not has_table_privilege('authenticated','public.orders','INSERT');
  assert not has_table_privilege('authenticated','public.orders','UPDATE');
  raise notice 'PASS explicit creation, lane immutability, cross-lane/unknown denial, same-lane settlement, legacy fulfillment and service-only ACLs';
end $$;

-- Execute attacks as actual application roles, not only privilege predicates.
set local role anon;
do $$ begin
  begin
    perform public.create_play_order(null,'seed_product','production');
    raise exception 'FAIL anon invoked creator';
  exception when insufficient_privilege then null; end;
  begin
    perform public.settle_play_purchase(null,'x','x','x','synthetic-token',now(),'production');
    raise exception 'FAIL anon invoked settlement';
  exception when insufficient_privilege then null; end;
end $$;
reset role;
set local role authenticated;
do $$ begin
  begin
    perform public.create_play_order(null,'seed_product','production');
    raise exception 'FAIL authenticated invoked creator';
  exception when insufficient_privilege then null; end;
  begin
    perform public.settle_play_purchase(null,'x','x','x','synthetic-token',now(),'production');
    raise exception 'FAIL authenticated invoked settlement';
  exception when insufficient_privilege then null; end;
  begin
    update public.orders set play_order_lane='production';
    raise exception 'FAIL authenticated updated provenance';
  exception when insufficient_privilege then null; end;
end $$;
reset role;
set local role service_role;
do $$ begin
  begin
    perform public.settle_play_purchase_lane_internal(null,'x','x','x','synthetic-token',now());
    raise exception 'FAIL service role bypassed wrapper';
  exception when insufficient_privilege then null; end;
end $$;
reset role;
rollback;
