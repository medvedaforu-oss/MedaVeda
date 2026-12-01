do $$ declare k text; expected jsonb; actual jsonb; o public.orders%rowtype; r jsonb;
begin
  assert inet_server_addr() is null and current_database()='ap_ci_day3_subset';
  for k,expected in select kind,rows from day3_test.rows_before loop
    if k='orders' then select coalesce(jsonb_agg(to_jsonb(x)-'play_order_lane' order by id),'[]') into actual from public.orders x;
    elsif k='purchases' then select coalesce(jsonb_agg(to_jsonb(x) order by id),'[]') into actual from public.purchases x;
    elsif k='payments' then select coalesce(jsonb_agg(to_jsonb(x) order by id),'[]') into actual from public.payments x;
    elsif k='wallet' then select coalesce(jsonb_agg(to_jsonb(x) order by id),'[]') into actual from public.wallet_ledger x;
    else select coalesce(jsonb_agg(to_jsonb(x) order by to_jsonb(x)::text),'[]') into actual from public.referrals x;
    end if;
    assert expected=actual,'migration changed existing financial rows: '||k;
  end loop;
  assert not exists(select 1 from day3_test.protected_functions b left join pg_proc p on p.oid=b.oid
    where p.oid is null or p.prosrc is distinct from b.prosrc or p.proacl is distinct from b.proacl
      or p.proconfig is distinct from b.proconfig),'protected financial function changed';
  assert (select prosrc from pg_proc where oid='public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)'::regprocedure)
     =(select prosrc from day3_test.settlement_before),'retained settlement body changed';
  select * into o from public.orders where id=(select id from day3_test.ids where kind='paid');
  assert o.play_order_lane is null;
  assert public.play_entitlement_committed(o.id,'day3-synthetic-paid-token');
  perform set_config('request.jwt.claim.sub',o.user_id::text,true);
  r:=public.get_my_play_fulfillment(o.id);
  assert r->>'success'='true','already paid legacy recovery lost';
  perform set_config('request.jwt.claim.sub','d3333333-3333-4333-8333-333333333333',true);
  assert public.get_my_play_fulfillment(o.id)->>'success' is distinct from 'true';
  select * into o from public.orders where id=(select id from day3_test.ids where kind='unpaid');
  r:=public.settle_play_purchase(o.user_id,o.id,o.product_id,o.play_sku,o.purchase_token,now(),'production');
  assert r->>'code'='play_order_lane_unknown';
  r:=public.settle_play_purchase(o.user_id,o.id,o.product_id,o.play_sku,o.purchase_token,now());
  assert r->>'code'='play_order_lane_required';
  assert public.create_play_order(o.user_id,o.product_id)->>'code'='play_order_lane_required';
  assert not exists(select 1 from public.purchases where order_id=o.id);
  assert not exists(select 1 from public.payments where order_id=o.id);
  assert (select status='created' and play_order_lane is null from public.orders where id=o.id);
  assert has_column_privilege('authenticated','public.orders','purchase_token','SELECT');
  assert has_column_privilege('authenticated','public.orders','play_order_lane','SELECT');
  assert not has_function_privilege('service_role','public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)','EXECUTE');
end $$;
select 'PASS paid legacy recovery, foreign-owner denial, unknown unpaid rejection, old signature denial, financial row/body preservation, deferred privacy';
