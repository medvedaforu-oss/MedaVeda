set plpgsql.check_asserts=on;
create temporary table medium_assertions(n integer);
insert into medium_assertions values(0);
create function pg_temp.medium_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.medium_assertions set n=n+1;
$count$;
begin;
do $$ begin assert inet_server_addr() is null and current_database() ~ '^ap_ci_'; perform pg_temp.medium_assertion_passed(); end $$;
set local role authenticated;
do $$ begin
  assert not has_function_privilege('authenticated','public.financial_retention_dry_run(timestamptz)','EXECUTE'); perform pg_temp.medium_assertion_passed();
  assert not has_table_privilege('authenticated','public.financial_retention_hold_events','INSERT'); perform pg_temp.medium_assertion_passed();
  assert not has_table_privilege('authenticated','public.financial_retention_reviews','SELECT'); perform pg_temp.medium_assertion_passed();
end $$;
reset role;
set local role anon;
do $$ begin assert not has_function_privilege('anon','public.financial_retention_dry_run(timestamptz)','EXECUTE'); perform pg_temp.medium_assertion_passed(); end $$;
reset role;
create temporary table medium_financial_fingerprints as
select 'orders' as tab,md5(coalesce(string_agg(to_jsonb(t)::text,'' order by t.id),'')) as fingerprint from public.orders t
union all select 'payments',md5(coalesce(string_agg(to_jsonb(t)::text,'' order by t.id),'')) from public.payments t
union all select 'purchases',md5(coalesce(string_agg(to_jsonb(t)::text,'' order by t.id),'')) from public.purchases t;
set local role service_role;
do $$ declare r jsonb; begin
  r:=public.financial_retention_dry_run(now()-interval '1 day');
  assert r->>'mode'='REVIEW_ONLY'; perform pg_temp.medium_assertion_passed();
  assert r->>'policy_status'='NOT_APPROVED'; perform pg_temp.medium_assertion_passed();
  assert (r->>'eligible_for_deletion')::int=0; perform pg_temp.medium_assertion_passed();
  assert jsonb_array_length(r->'inventory')=20; perform pg_temp.medium_assertion_passed();
  assert not(r::text like '%purchase_token%'); perform pg_temp.medium_assertion_passed();
  assert r->>'reason'='POLICY_NOT_APPROVED'; perform pg_temp.medium_assertion_passed();
  insert into public.financial_retention_hold_events(case_ref,action,decision_ref) values('synthetic-case','hold','synthetic-owner-ticket');
  r:=public.record_financial_retention_review(now()-interval '1 day','synthetic-review');
  assert r->>'reason'='LEGAL_HOLD_AND_POLICY_NOT_APPROVED'; perform pg_temp.medium_assertion_passed();
  assert (r->>'active_global_holds')::int=1; perform pg_temp.medium_assertion_passed();
  assert (select count(*)=1 from public.financial_retention_reviews); perform pg_temp.medium_assertion_passed();
  assert not has_table_privilege('service_role','public.financial_retention_hold_events','DELETE'); perform pg_temp.medium_assertion_passed();
  assert not has_table_privilege('service_role','public.financial_retention_hold_events','UPDATE'); perform pg_temp.medium_assertion_passed();
  assert not has_table_privilege('service_role','public.financial_retention_reviews','DELETE'); perform pg_temp.medium_assertion_passed();
  assert not has_table_privilege('service_role','public.financial_retention_reviews','INSERT'); perform pg_temp.medium_assertion_passed();
  insert into public.financial_retention_hold_events(case_ref,action,decision_ref) values('synthetic-case','release','synthetic-release-approval');
  r:=public.financial_retention_dry_run(now());
  assert (r->>'active_global_holds')::int=0; perform pg_temp.medium_assertion_passed();
  assert (r->>'eligible_for_deletion')::int=0,'hold release must never approve deletion'; perform pg_temp.medium_assertion_passed();
  assert (select count(*)=2 from public.financial_retention_hold_events),'hold history was lost'; perform pg_temp.medium_assertion_passed();
  begin perform public.financial_retention_dry_run(null); raise exception 'null accepted'; exception when raise_exception then if sqlerrm='null accepted' then raise; end if; end;
  begin perform public.financial_retention_dry_run(now()+interval '1 day'); raise exception 'future accepted'; exception when raise_exception then if sqlerrm='future accepted' then raise; end if; end;
end $$;
reset role;
do $$ declare t record; actual text; begin
  for t in select * from medium_financial_fingerprints loop
    execute format('select md5(coalesce(string_agg(to_jsonb(r)::text,'''' order by r.id),'''')) from public.%I r',t.tab) into actual;
    assert actual=t.fingerprint,'dry run modified financial records'; perform pg_temp.medium_assertion_passed();
  end loop;
end $$;
select 'EXECUTED_ASSERTIONS='||n from pg_temp.medium_assertions;
rollback;
