begin;
do $$ begin assert inet_server_addr() is null and current_database() ~ '^ap_ci_master_'; end $$;
insert into auth.users(id,email) values('11111111-1111-4111-8111-111111111111','master-foreign@example.invalid');
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status)
select 'master-'||s,'5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49,s
from unnest(array['paid','created','cancelled','failed','refunded']) s;
insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price,status)
values('master-foreign','11111111-1111-4111-8111-111111111111','seed_product','chapter','seed_c','bams',49,49,'paid');
insert into public.purchases(id,user_id,order_id,product_id,product_title,scope,chapter_id,course_id,amount,status)
values('master-refund','5eed0000-0000-0000-0000-00000000000b','master-refunded','seed_product','Original title','chapter','seed_c','bams',49,'success');
insert into public.purchases(id,user_id,scope,chapter_id,course_id,status,created_at)
select 'master-page-'||lpad(i::text,4,'0'),'5eed0000-0000-0000-0000-00000000000b','chapter','seed_c','bams','success','2026-01-01'::timestamptz from generate_series(1,253) i;
set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated"}';
do $$ declare ids text[]:='{}'; last_id text; n integer; r record; expected text[]; begin
  assert (select count(*)=250 from public.get_my_purchase_history(p_after_id=>null));
  loop
    n:=0;
    for r in select * from public.get_my_purchase_history(p_after_id=>last_id) loop
      assert not r.id=any(ids) and (last_id is null or r.id>last_id);
      ids:=array_append(ids,r.id);last_id:=r.id;n:=n+1;
      assert r.order_id is distinct from 'master-foreign';
      assert (select array_agg(k order by k)=array['amount','created_at','id','order_id','product_title','scope','status'] from jsonb_object_keys(to_jsonb(r)) k);
      if r.id='master-refund' then assert r.status='refunded' and r.product_title='Original title'; end if;
      if r.id='order:master-paid' then assert r.status='pending'; end if;
    end loop;
    exit when n=0;
  end loop;
  select array_agg(id order by id) into expected from (
    select 'master-page-'||lpad(i::text,4,'0') id from generate_series(1,253) i
    union all select unnest(array['master-refund','order:master-paid','order:master-created','order:master-cancelled','order:master-failed','seed_purchase'])
  ) e;
  assert ids=expected,'exact ordered history IDs differ';
  -- Retained old wildcard clients remain compatible: privacy migration not required.
  assert has_column_privilege('authenticated','public.orders','purchase_token','SELECT');
  perform * from public.orders;
end $$;
set local request.jwt.claims='{"sub":"11111111-1111-4111-8111-111111111111","role":"authenticated"}';
do $$ begin assert (select array_agg(id)=array['order:master-foreign'] from public.get_my_purchase_history()); end $$;
set local request.jwt.claims='{"role":"authenticated"}';
do $$ begin assert (select count(*)=0 from public.get_my_purchase_history()); end $$;
reset role;
set local role anon;
do $$ begin
  assert not has_function_privilege(current_user,'public.get_my_purchase_history(text)','EXECUTE');
  begin perform public.get_my_purchase_history(); raise exception 'anonymous bypass'; exception when insufficient_privilege then null; end;
end $$;
reset role;
do $$ declare p record; begin
  select * into p from pg_proc where oid='public.get_my_purchase_history(text)'::regprocedure;
  assert p.prosecdef and p.provolatile='s' and p.proargnames[1]='p_after_id';
  assert has_function_privilege('authenticated',p.oid,'EXECUTE');
  assert has_function_privilege('service_role',p.oid,'EXECUTE');
  assert p.proowner=(select oid from pg_roles where rolname='postgres');
  assert replace(p.proconfig[1],' ','')='search_path=pg_catalog,public,pg_temp';
end $$;
rollback;
select 'PASS exact 259-row keyset history, all statuses, null/foreign/anonymous, named args, ACL and old clients';
