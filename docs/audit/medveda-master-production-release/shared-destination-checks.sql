begin;
do $$ begin assert inet_server_addr() is null and current_database()='ap_ci_master_shared'; end $$;
insert into auth.users(id,email) values('11111111-1111-4111-8111-111111111111','master-other@example.invalid'),('33333333-3333-4333-8333-333333333333','master-buyer@example.invalid');
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status)
values('matrix-order-paid','33333333-3333-4333-8333-333333333333','seed_product','chapter','seed_c','bams',49,49,'paid');
insert into public.purchases(id,user_id,order_id,product_id,amount,scope,chapter_id,course_id,status)
values('matrix-paid','33333333-3333-4333-8333-333333333333','matrix-order-paid','seed_product',49,'chapter','seed_c','bams','success');
set local role authenticated;
set local request.jwt.claims='{"sub":"33333333-3333-4333-8333-333333333333","role":"authenticated"}';
select public.set_my_course_year('bams','seed_y');
do $$ declare s text; begin
  assert public.get_my_purchase_destinations(p_history_id=>'matrix-paid')->0->'params'->>'chapterId'='seed_c';
  assert public.get_my_purchase_destinations('order:matrix-order-paid')->0->>'route'='ChapterDetails';
  foreach s in array array[null::text,'',repeat('x',257),'missing','order:missing'] loop
    begin perform public.get_my_purchase_destinations(s); raise exception 'invalid id accepted'; exception when insufficient_privilege then null; end;
  end loop;
end $$;
reset role;
do $$ declare s text; begin
  -- Pending/failed/cancelled are order states; the purchase CHECK prevents them.
  foreach s in array array['pending','failed','cancelled'] loop
    begin
      update public.purchases set status=s where id='matrix-paid';
      raise exception 'invalid purchase status admitted';
    exception when check_violation then null; end;
  end loop;
  foreach s in array array['refunded','disputed','chargeback','duplicate'] loop
    update public.purchases set status=s where id='matrix-paid';
    set local role authenticated;
    begin perform public.get_my_purchase_destinations('matrix-paid'); raise exception 'unverified purchase accepted'; exception when insufficient_privilege then null; end;
    reset role;
  end loop;
  update public.purchases set status='refunded' where id='matrix-paid';
  foreach s in array array['created','cancelled','failed','refunded'] loop
    -- Keep actual transition/duplicate guards enabled. Each fixture starts in
    -- its intended order state, and only one success scope exists at a time.
    insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status)
      values('negative-order-'||s,'33333333-3333-4333-8333-333333333333','seed_product','chapter','seed_c','bams',49,49,s);
    insert into public.purchases(id,user_id,order_id,product_id,amount,scope,chapter_id,course_id,status)
      values('negative-purchase-'||s,'33333333-3333-4333-8333-333333333333','negative-order-'||s,'seed_product',49,'chapter','seed_c','bams','success');
    assert (select status=s from public.orders where id='negative-order-'||s);
    set local role authenticated;
    begin perform public.get_my_purchase_destinations('negative-purchase-'||s); raise exception 'unpaid order accepted'; exception when insufficient_privilege then null; end;
    reset role;
    update public.purchases set status='refunded' where id='negative-purchase-'||s;
  end loop;
  update public.purchases set status='success' where id='matrix-paid';
  assert (select status='success' from public.purchases where id='matrix-paid');
end $$;
set local role authenticated;
set local request.jwt.claims='{"sub":"11111111-1111-4111-8111-111111111111","role":"authenticated"}';
do $$ begin
  begin perform public.get_my_purchase_destinations('matrix-paid'); raise exception 'foreign purchase accepted'; exception when insufficient_privilege then null; end;
  begin perform public.get_my_purchase_destinations('order:matrix-order-paid'); raise exception 'foreign order accepted'; exception when insufficient_privilege then null; end;
end $$;
reset role;
update public.profiles set course_id='bhms' where id='33333333-3333-4333-8333-333333333333';
set local role authenticated;
set local request.jwt.claims='{"sub":"33333333-3333-4333-8333-333333333333","role":"authenticated"}';
do $$ begin
  begin perform public.get_my_purchase_destinations('matrix-paid'); raise exception 'wrong course accepted';
  exception when raise_exception then assert sqlerrm='Select the purchased course in Profile, then retry'; end;
end $$;
reset role;
do $$ declare p record; begin
  select * into p from pg_proc where oid='public.get_my_purchase_destinations(text)'::regprocedure;
  assert p.prosecdef and p.provolatile='s' and p.proargnames[1]='p_history_id';
  assert has_function_privilege('authenticated',p.oid,'EXECUTE');
  assert not has_function_privilege('anon',p.oid,'EXECUTE');
  assert not exists(select 1 from aclexplode(p.proacl) where grantee=0 and privilege_type='EXECUTE');
  assert p.proowner=(select oid from pg_roles where rolname='postgres');
  assert replace(p.proconfig[1],' ','')='search_path=pg_catalog,public,pg_temp';
end $$;
rollback;
select 'PASS destination order/payment-state/owner/course/identifier matrix, legacy entitlement, named args and ACL';
