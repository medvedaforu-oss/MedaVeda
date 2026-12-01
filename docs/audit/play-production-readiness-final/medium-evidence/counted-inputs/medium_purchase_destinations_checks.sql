set plpgsql.check_asserts=on;
create temporary table medium_assertions(n integer);
insert into medium_assertions values(0);
create function pg_temp.medium_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.medium_assertions set n=n+1;
$count$;
begin;
do $$ begin assert inet_server_addr() is null and current_database() ~ '^ap_ci_'; perform pg_temp.medium_assertion_passed(); end $$;
set local role authenticated;
set local request.jwt.claims='{"sub":"5eed0000-0000-0000-0000-00000000000b","role":"authenticated"}';
select public.set_my_course_year('bams','seed_y');
do $$ declare r jsonb; begin
  r:=public.get_my_purchase_destinations('seed_purchase');
  assert r->0->>'route'='ChapterDetails'; perform pg_temp.medium_assertion_passed(); assert r->0->'params'->>'chapterId'='seed_c'; perform pg_temp.medium_assertion_passed();
  assert not(r::text like '%token%'); perform pg_temp.medium_assertion_passed();
  begin perform public.get_my_purchase_destinations('nonexistent'); raise exception 'missing accepted'; exception when insufficient_privilege then null; end;
end $$;
reset role;
insert into auth.users(id,email) values('22222222-2222-4222-8222-222222222222','medium-foreign@example.invalid');
insert into public.purchases(id,user_id,scope,status,chapter_id,subject_id,year_id,year_ids,course_id)
values('medium-foreign','22222222-2222-4222-8222-222222222222','chapter','success','seed_c',null,null,null,'bams'),
('medium-subject','5eed0000-0000-0000-0000-00000000000b','subject','success',null,'seed_s',null,null,'bams'),
('medium-year','5eed0000-0000-0000-0000-00000000000b','year','success',null,null,'seed_y',null,'bams'),
('medium-bundle','5eed0000-0000-0000-0000-00000000000b','bundle','success',null,null,null,array['seed_y'],'bams');
insert into public.purchases(id,user_id,scope,status,chapter_id,course_id)
select 'medium-'||s,'5eed0000-0000-0000-0000-00000000000b','chapter',s,'seed_c','bams'
from unnest(array['refunded','duplicate']) s;
set local role authenticated;
do $$ declare state text; begin
  assert public.get_my_purchase_destinations('medium-subject')->0->>'route'='Chapters'; perform pg_temp.medium_assertion_passed();
  assert public.get_my_purchase_destinations('medium-year')->0->>'route'='Subjects'; perform pg_temp.medium_assertion_passed();
  assert jsonb_array_length(public.get_my_purchase_destinations('medium-bundle'))=1; perform pg_temp.medium_assertion_passed();
  foreach state in array array['foreign','pending','failed','cancelled','refunded','duplicate'] loop
    begin perform public.get_my_purchase_destinations('medium-'||state); raise exception 'unauthorized entitlement accepted'; exception when insufficient_privilege then null; end;
  end loop;
end $$;
reset role;
update public.chapters set active=false where id='seed_c';
set local role authenticated;
do $$ begin
  begin perform public.get_my_purchase_destinations('seed_purchase'); raise exception 'inactive content navigated';
  exception when raise_exception then if sqlerrm='inactive content navigated' then raise; end if; end;
end $$;
reset role;
set local role anon;
do $$ begin assert not has_function_privilege('anon','public.get_my_purchase_destinations(text)','EXECUTE'); perform pg_temp.medium_assertion_passed(); end $$;
reset role;
set local role authenticated;
set local request.jwt.claims='{"role":"authenticated"}';
do $$ begin
  begin perform public.get_my_purchase_destinations('seed_purchase'); raise exception 'missing identity accepted'; exception when insufficient_privilege then null; end;
end $$;
reset role;
select 'EXECUTED_ASSERTIONS='||n from pg_temp.medium_assertions;
rollback;
