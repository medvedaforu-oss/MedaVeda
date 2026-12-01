set plpgsql.check_asserts=on;
create temporary table medium_assertions(n integer);
insert into medium_assertions values(0);
create function pg_temp.medium_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.medium_assertions set n=n+1;
$count$;
begin;
do $$ begin
  assert inet_server_addr() is null and current_database() ~ '^ap_ci_', 'Disposable local database required'; perform pg_temp.medium_assertion_passed();
end $$;
-- Incompressible synthetic receipts exercise the accepted 4096-character bound.
create temporary table medium_tokens as select string_agg(md5('synthetic-token-'||i),'' order by i) as token from generate_series(1,128) i;
insert into public.play_price_tiers(price_inr,play_sku,active,purchase_option_id,verified_at)
values(49,'notes_49',true,'buy',now()) on conflict(play_sku) do update set active=true,verified_at=now();
update public.play_price_sync set candidate_sku='notes_49',status='ready',last_synced_at=now() where price_inr=49;
do $$
declare tok text; o text; result jsonb;
begin
  select token into tok from medium_tokens;
  assert length(tok)=4096; perform pg_temp.medium_assertion_passed();
  result:=public.create_play_order('5eed0000-0000-0000-0000-00000000000b','seed_product','production');
  o:=result->>'order_id'; assert o is not null; perform pg_temp.medium_assertion_passed();
  perform public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b',o,'seed_product','notes_49',tok,now(),'production');
  assert public.play_entitlement_committed(o,tok),'Long token did not settle'; perform pg_temp.medium_assertion_passed();
  assert (select count(*)=1 from public.orders where purchase_token=tok),'raw equality lookup failed'; perform pg_temp.medium_assertion_passed();
  assert (select count(*)=1 from public.payments where extensions.digest(purchase_token,'sha256')=extensions.digest(tok,'sha256')),'digest lookup failed'; perform pg_temp.medium_assertion_passed();
  perform public.settle_play_purchase('5eed0000-0000-0000-0000-00000000000b',o,'seed_product','notes_49',tok,now(),'production');
  assert (select count(*)=1 from public.payments where purchase_token=tok),'same-order replay duplicated payment'; perform pg_temp.medium_assertion_passed();
  assert (select count(*)=1 from public.purchases where order_id=o and status='success'),'replay duplicated entitlement'; perform pg_temp.medium_assertion_passed();
  perform public.record_play_void_tokens(array[tok,tok]);
  perform public.record_play_void_tokens(array[tok]);
  assert (select count(*)=1 from public.play_void_tokens where purchase_token=tok),'void replay/digest uniqueness failed'; perform pg_temp.medium_assertion_passed();
  begin
    insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status,purchase_token)
    values('medium-duplicate','5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,'created',tok);
    raise exception 'Duplicate token accepted by orders';
  exception when unique_violation then null; end;
  begin
    insert into public.payments(order_id,user_id,product_id,amount,provider,purchase_token,play_sku,status)
    values(o,'5eed0000-0000-0000-0000-00000000000b','seed_product',49,'play',tok,'notes_49','success');
    raise exception 'Duplicate token accepted by payments';
  exception when unique_violation then null; end;
  insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status,external_transaction_token)
  values('medium-external-long','5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,'created',tok);
  assert (select length(external_transaction_token)=4096 from public.orders where id='medium-external-long'); perform pg_temp.medium_assertion_passed();
  begin
    insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status,external_transaction_token)
    values('medium-external-replay','5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,'created',tok);
    raise exception 'External token replay accepted';
  exception when unique_violation then null; end;
  assert (select pg_get_indexdef(indexrelid) like '%digest%' from pg_index where indexrelid='public.orders_play_purchase_token_unique'::regclass); perform pg_temp.medium_assertion_passed();
  assert (select pg_get_indexdef(indexrelid) like '%digest%' from pg_index where indexrelid='public.payments_play_purchase_token_unique'::regclass); perform pg_temp.medium_assertion_passed();
end $$;
-- Real permission errors; SELECT * intentionally fails closed on older clients.
set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated"}';
do $$ declare r record; begin
  for r in select * from public.get_my_purchase_history() loop
    assert not(to_jsonb(r)?|array['purchase_token','external_transaction_token']); perform pg_temp.medium_assertion_passed();
  end loop;
  perform id,amount,status from public.orders;
  perform id,amount,status from public.payments;
  begin perform * from public.orders; raise exception 'orders star leaked tokens'; exception when insufficient_privilege then null; end;
  begin perform * from public.payments; raise exception 'payments star leaked tokens'; exception when insufficient_privilege then null; end;
  begin perform purchase_token from public.payments; raise exception 'payments token readable'; exception when insufficient_privilege then null; end;
  begin perform * from public.play_void_tokens; raise exception 'void tokens readable'; exception when insufficient_privilege then null; end;
  begin perform public.record_play_void_tokens(array['synthetic-attempt']); raise exception 'client stored token'; exception when insufficient_privilege then null; end;
end $$;
reset role;
set local role anon;
do $$ begin
  assert not has_table_privilege('anon','public.orders','SELECT'); perform pg_temp.medium_assertion_passed();
  assert not has_column_privilege('anon','public.orders','purchase_token','SELECT'); perform pg_temp.medium_assertion_passed();
  assert not has_column_privilege('anon','public.payments','purchase_token','SELECT'); perform pg_temp.medium_assertion_passed();
  assert not has_table_privilege('anon','public.play_void_tokens','SELECT'); perform pg_temp.medium_assertion_passed();
end $$;
reset role;
-- Even an AAL2 admin cannot bypass column grants with the client role.
insert into public.admins(id,email) values('5eed0000-0000-0000-0000-00000000000b','medium-admin@example.invalid') on conflict do nothing;
set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated","aal":"aal2"}';
do $$ begin
  begin perform external_transaction_token from public.orders; raise exception 'admin read token'; exception when insufficient_privilege then null; end;
end $$;
reset role;
select 'EXECUTED_ASSERTIONS='||n from pg_temp.medium_assertions;
rollback;
