-- Prepared local-only assertions. Requires an ALREADY prepared disposable DB.
-- This file never applies a migration. Every fixture is rolled back.
begin;
do $$ begin
  assert inet_server_addr() is null and current_database() ~ '^ap_(ci|play_lane)_',
    'Disposable local Unix-socket test database required';
end $$;
create function pg_temp.financial_state() returns jsonb language sql as $$
  select jsonb_object_agg(name, rows) from (
    select 'orders' name, coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') rows from public.orders t
    union all select 'payments',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.payments t
    union all select 'purchases',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.purchases t
    union all select 'referrals',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.referrals t
    union all select 'wallet',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.wallet_ledger t
    union all select 'identities',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.first_purchase_identities t
    union all select 'reservations',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.first_discount_reservations t
    union all select 'captures',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.payment_captures t
    union all select 'compensations',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.payment_compensations t
    union all select 'jobs',coalesce(jsonb_agg(to_jsonb(t) order by to_jsonb(t)::text),'[]') from public.play_payment_jobs t
  ) s;
$$;
do $$
declare buyer constant uuid := '5eed0000-0000-0000-0000-00000000000b';
  j record; prod jsonb; result jsonb; o public.orders%rowtype; before_state jsonb; test_status text;
begin
  insert into auth.users(id,email) values
    ('5eed0000-0000-0000-0000-00000000000c','isolation-referrer@example.invalid');
  update public.referral_settings set enabled=true,referrer_credit_amount=25,
    require_verified_phone=false where id=true;
  insert into public.referrals(referrer_id,referred_id,code_used,status) values
    ('5eed0000-0000-0000-0000-00000000000c',buyer,'ISOLATION','pending');
  select * into j from public.claim_play_price_sync();
  assert public.finish_play_price_sync(49,j.lease_id,j.candidate_sku,'buy');
  prod := public.create_play_order(buyer,'seed_product','production');
  assert prod->>'ok' = 'true';
  before_state := pg_temp.financial_state();
  for i in 1..3 loop
    result := public.create_play_order(buyer,'seed_product','standalone_test');
    assert result->>'code' = 'standalone_test_isolation_hold';
    assert pg_temp.financial_state() = before_state, 'test creation mutated shared state or cancelled production checkout';
  end loop;
  select * into o from public.orders where id=prod->>'order_id';
  -- A pre-existing explicitly classified test attempt; no guessed legacy lane.
  insert into public.orders select (jsonb_populate_record(null::public.orders,
    to_jsonb(o) || jsonb_build_object('id','qa_isolated_test','play_order_lane','standalone_test'))).*;
  -- Paid replay and cancelled recovery must not shortcut the test hold. These
  -- status changes are synthetic fixture setup, never historical relabeling.
  foreach test_status in array array['created','cancelled','paid'] loop
    update public.orders set status=test_status where id='qa_isolated_test';
    before_state := pg_temp.financial_state();
    for i in 1..3 loop
      result := public.settle_play_purchase(buyer,'qa_isolated_test','seed_product',o.play_sku,
        'synthetic-test-isolation-token',now(),'standalone_test');
      assert result->>'code' = 'standalone_test_isolation_hold';
      assert pg_temp.financial_state() = before_state,
        'test retry changed ownership, referral, wallet, first purchase or worker/compensation state';
    end loop;
  end loop;
  update public.orders set status='created' where id='qa_isolated_test';
  assert not public.play_entitlement_committed('qa_isolated_test','synthetic-test-isolation-token');
  assert not public.play_duplicate_recorded('qa_isolated_test','synthetic-test-isolation-token');
  before_state := pg_temp.financial_state();
  result := public.reverse_play_payment('synthetic-test-isolation-token');
  assert result->>'status' = 'unknown_payment';
  assert pg_temp.financial_state() = before_state, 'unsettled test reversal created a financial effect';
  perform public.enqueue_play_payment_jobs();
  assert not exists(select 1 from public.play_payment_jobs where order_id='qa_isolated_test');
  assert not exists(select 1 from public.payment_compensations where order_id='qa_isolated_test');
  -- Clean production first grant and idempotent replay still succeed after test denial.
  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'synthetic-production-isolation-token',now(),'production');
  assert result->>'ok' = 'true' and result->>'duplicate' = 'false';
  assert public.play_entitlement_committed(prod->>'order_id','synthetic-production-isolation-token');
  result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
    'synthetic-production-isolation-token',now(),'production');
  assert result->>'already_settled' = 'true';
  assert (select count(*)=1 from public.wallet_ledger where order_id=prod->>'order_id'
    and source='referral_reward'), 'production referral positive control failed';
  assert (select count(*)=1 from public.payments where order_id=prod->>'order_id' and provider='play');
  assert (select count(*)=1 from public.purchases where order_id=prod->>'order_id' and status='success');
  -- The explicitly synthetic test attempt cannot replay an already-used
  -- production receipt, and the paid production shortcut cannot cross lanes.
  before_state := pg_temp.financial_state();
  for i in 1..3 loop
    result := public.settle_play_purchase(buyer,'qa_isolated_test','seed_product',o.play_sku,
      'synthetic-production-isolation-token',now(),'standalone_test');
    assert result->>'code' = 'standalone_test_isolation_hold';
    result := public.settle_play_purchase(buyer,prod->>'order_id','seed_product',o.play_sku,
      'synthetic-production-isolation-token',now(),'standalone_test');
    assert result->>'code' = 'play_order_lane_mismatch';
    assert pg_temp.financial_state() = before_state, 'cross-lane replay mutated financial state';
  end loop;
  -- A test attempt after a real purchase also cannot cancel/change that commitment.
  before_state := pg_temp.financial_state();
  result := public.create_play_order(buyer,'seed_product','standalone_test');
  assert result->>'code' = 'standalone_test_isolation_hold';
  assert pg_temp.financial_state() = before_state, 'test after production changed financial state';
  assert (select sum(amount)=49 from public.payments where user_id=buyer and status='success'),
    'test attempt contributed payment revenue';
  -- Explicit old test accounting facts are synthetic only. No historical lane is inferred.
  update public.orders set status='paid' where id='qa_isolated_test';
  perform set_config('request.jwt.claims',jsonb_build_object('sub',buyer,'role','authenticated','aal','aal2')::text,true);
  assert (select status='pending' from public.get_my_purchase_history() where order_id='qa_isolated_test'),
    'held paid test accounting fact became a successful purchase history entry';
  insert into public.admins(id,email) values(buyer,'isolation-admin@example.invalid');
  result := public.get_admin_analytics('bams');
  assert (result->>'totalRevenue')::numeric=49, 'explicit paid test order inflated production revenue';
  assert (result->>'paidOrders')::integer=1, 'explicit test order inflated production paid count';
  assert (result->'topProducts'->0->>'revenue')::numeric=49, 'test order inflated top-product revenue';
  raise notice 'PASS test creation/settlement held without financial, identity, referral, ownership or queue effects; production preserved';
end $$;
rollback;
