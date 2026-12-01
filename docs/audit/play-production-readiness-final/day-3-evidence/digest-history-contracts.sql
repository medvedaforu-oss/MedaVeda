begin;
do $$ declare token text; r record; constraint_name text;
begin
  assert inet_server_addr() is null and current_database()='ap_ci_day3_clean';
  select string_agg(md5(g::text),'') into token from generate_series(1,128) g;
  assert length(token)=4096;
  perform public.record_play_void_tokens(array[token,token]);
  assert (select count(*)=1 from public.play_void_tokens where purchase_token=token);
  assert (select token_sha256=extensions.digest(token,'sha256') from public.play_void_tokens where purchase_token=token);
  insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status,provider,play_sku,purchase_token,play_order_lane)
    values('day3-long','5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,'created','play','day3_sku',token,'production');
  insert into public.payments(order_id,user_id,amount,provider,play_sku,purchase_token)
    values('day3-long','5eed0000-0000-0000-0000-00000000000b',49,'play','day3_sku',token);
  begin
    insert into public.orders select (jsonb_populate_record(null::public.orders,
      to_jsonb(o)||jsonb_build_object('id','day3-long-duplicate'))).* from public.orders o where id='day3-long';
    raise exception 'duplicate order token allowed';
  exception when unique_violation then
    get stacked diagnostics constraint_name=CONSTRAINT_NAME;
    assert constraint_name='orders_play_purchase_token_unique';
  end;
  insert into public.orders select (jsonb_populate_record(null::public.orders,
    to_jsonb(o)||jsonb_build_object('id','day3-payment-other-order','purchase_token',null))).*
    from public.orders o where id='day3-long';
  begin
    insert into public.payments(order_id,user_id,amount,provider,play_sku,purchase_token)
      values('day3-payment-other-order','5eed0000-0000-0000-0000-00000000000b',49,'play','day3_sku',token);
    raise exception 'duplicate payment token allowed';
  exception when unique_violation then
    get stacked diagnostics constraint_name=CONSTRAINT_NAME;
    assert constraint_name='payments_play_purchase_token_unique';
  end;
  assert (select purchase_token=token from public.orders where id='day3-long');
  assert (select purchase_token=token from public.payments where order_id='day3-long');
  assert (select count(*)=1 from public.orders where extensions.digest(purchase_token,'sha256')=extensions.digest(token,'sha256'));
  assert not has_function_privilege('anon','public.get_my_purchase_history(text)','EXECUTE');
  assert not has_function_privilege('anon','public.get_my_purchase_destinations(text)','EXECUTE');
end $$;
set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated"}';
do $$ declare row record;
begin
  assert (select count(*)=3 from public.get_my_purchase_history());
  for row in select * from public.get_my_purchase_history() loop
    assert not(to_jsonb(row) ?| array['purchase_token','user_id','play_order_lane','external_transaction_token']);
  end loop;
  assert has_column_privilege('authenticated','public.orders','purchase_token','SELECT');
  assert has_column_privilege('authenticated','public.orders','play_order_lane','SELECT');
  perform * from public.orders; -- Old wildcard client still resolves under RLS.
end $$;
set local request.jwt.claims='{"sub":"11111111-1111-4111-8111-111111111111","role":"authenticated"}';
do $$ begin
  assert (select count(*)=0 from public.get_my_purchase_history());
  assert (select count(*)=0 from public.orders);
end $$;
set local request.jwt.claims='{"role":"authenticated"}';
do $$ begin assert (select count(*)=0 from public.get_my_purchase_history()); end $$;
reset role;
rollback;
select 'PASS long token storage/uniqueness, void deduplication, history owner scope and retained token/lane visibility';
