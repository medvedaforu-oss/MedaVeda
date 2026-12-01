set plpgsql.check_asserts=on;
create temporary table phase2_assertions(n integer);
insert into phase2_assertions values(0);
create function pg_temp.phase2_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.phase2_assertions set n=n+1;
$count$;
begin;
do $$ begin
  assert inet_server_addr() is null and current_database() ~ '^ap_(ci|play_lane)_',
    'Disposable local Unix-socket test database required'; perform pg_temp.phase2_assertion_passed();
end $$;
insert into auth.users(id,email) values ('11111111-1111-4111-8111-111111111111','history-fixture@example.invalid');
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status)
select 'history-'||s,'5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,s
from unnest(array['paid','created','cancelled','failed','refunded']) s;
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status)
values('history-foreign','11111111-1111-4111-8111-111111111111','seed_product','chapter','seed_c','bams',49,49,'paid');
insert into public.purchases(id,user_id,order_id,product_id,product_title,scope,chapter_id,course_id,amount,status)
values('history-receipt','5eed0000-0000-0000-0000-00000000000b','history-refunded','seed_product','Original title','chapter','seed_c','bams',49,'refunded');
insert into public.purchases(id,user_id,scope,chapter_id,course_id,status,created_at)
select 'history-page-'||lpad(i::text,4,'0'),'5eed0000-0000-0000-0000-00000000000b','chapter','seed_c','bams','success','2026-01-01'::timestamptz
from generate_series(1,253) i;

set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated"}';
do $$
declare ids text[]:='{}'; last_id text; page_count integer; record_row record;
begin
  loop
    page_count:=0;
    for record_row in select * from public.get_my_purchase_history(last_id) loop
      assert not record_row.id=any(ids),'duplicate history record'; perform pg_temp.phase2_assertion_passed();
      ids:=array_append(ids,record_row.id);last_id:=record_row.id;page_count:=page_count+1;
      assert record_row.order_id is distinct from 'history-foreign','cross-user history leaked'; perform pg_temp.phase2_assertion_passed();
      assert not (to_jsonb(record_row) ?| array['purchase_token','external_transaction_token','user_id']), 'private data in history'; perform pg_temp.phase2_assertion_passed();
      if record_row.id='history-receipt' then
        assert record_row.product_title='Original title' and record_row.status='refunded'; perform pg_temp.phase2_assertion_passed();
      end if;
      if record_row.id='order:history-paid' then
        assert record_row.status='pending','paid accounting fact without entitlement must be pending'; perform pg_temp.phase2_assertion_passed();
      end if;
    end loop;
    exit when page_count=0;
  end loop;
  assert cardinality(ids)=259,'history omitted an order or legacy entitlement'; perform pg_temp.phase2_assertion_passed();
  assert 'history-receipt'=any(ids) and not 'order:history-refunded'=any(ids),'order duplicated its purchase'; perform pg_temp.phase2_assertion_passed();
  assert 'order:history-created'=any(ids) and 'order:history-failed'=any(ids) and 'order:history-cancelled'=any(ids); perform pg_temp.phase2_assertion_passed();
  assert has_column_privilege('authenticated','public.orders','id','SELECT'); perform pg_temp.phase2_assertion_passed();
  assert not has_column_privilege('authenticated','public.orders','purchase_token','SELECT'); perform pg_temp.phase2_assertion_passed();
  assert not has_column_privilege('authenticated','public.orders','external_transaction_token','SELECT'); perform pg_temp.phase2_assertion_passed();
  assert not has_column_privilege('authenticated','public.payments','purchase_token','SELECT'); perform pg_temp.phase2_assertion_passed();
  begin
    perform purchase_token from public.orders;
    raise exception 'receipt token was readable';
  exception when insufficient_privilege then null; end;
  assert (select count(*)=0 from public.orders where id='history-foreign'),'order RLS crossed owner'; perform pg_temp.phase2_assertion_passed();
end $$;
reset role;
set local role anon;
do $$ begin
  assert not has_function_privilege('anon','public.get_my_purchase_history(text)','EXECUTE'); perform pg_temp.phase2_assertion_passed();
  begin
    perform public.get_my_purchase_history();
    raise exception 'anonymous role invoked private history';
  exception when insufficient_privilege then null; end;
end $$;
reset role;
set local role authenticated;
set local request.jwt.claims='{"role":"authenticated"}';
do $$ begin
  assert (select count(*)=0 from public.get_my_purchase_history()),'absent identity returned history'; perform pg_temp.phase2_assertion_passed();
end $$;
reset role;
select 'EXECUTED_ASSERTIONS='||n from pg_temp.phase2_assertions;
rollback;
