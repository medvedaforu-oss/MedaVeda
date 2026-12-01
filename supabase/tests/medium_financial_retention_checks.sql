begin;
do $$ begin assert inet_server_addr() is null and current_database() ~ '^ap_ci_'; end $$;
set local role authenticated;
do $$ begin
  assert not has_function_privilege('authenticated','public.financial_retention_dry_run(timestamptz)','EXECUTE');
  assert not has_table_privilege('authenticated','public.financial_retention_hold_events','INSERT');
  assert not has_table_privilege('authenticated','public.financial_retention_reviews','SELECT');
end $$;
reset role;
set local role anon;
do $$ begin assert not has_function_privilege('anon','public.financial_retention_dry_run(timestamptz)','EXECUTE'); end $$;
reset role;
create temporary table medium_financial_fingerprints as
select 'orders' as tab,md5(coalesce(string_agg(to_jsonb(t)::text,'' order by t.id),'')) as fingerprint from public.orders t
union all select 'payments',md5(coalesce(string_agg(to_jsonb(t)::text,'' order by t.id),'')) from public.payments t
union all select 'purchases',md5(coalesce(string_agg(to_jsonb(t)::text,'' order by t.id),'')) from public.purchases t;
set local role service_role;
do $$ declare r jsonb; begin
  r:=public.financial_retention_dry_run(now()-interval '1 day');
  assert r->>'mode'='REVIEW_ONLY';
  assert r->>'policy_status'='NOT_APPROVED';
  assert (r->>'eligible_for_deletion')::int=0;
  assert jsonb_array_length(r->'inventory')=20;
  assert not(r::text like '%purchase_token%');
  assert r->>'reason'='POLICY_NOT_APPROVED';
  insert into public.financial_retention_hold_events(case_ref,action,decision_ref) values('synthetic-case','hold','synthetic-owner-ticket');
  r:=public.record_financial_retention_review(now()-interval '1 day','synthetic-review');
  assert r->>'reason'='LEGAL_HOLD_AND_POLICY_NOT_APPROVED';
  assert (r->>'active_global_holds')::int=1;
  assert (select count(*)=1 from public.financial_retention_reviews);
  assert not has_table_privilege('service_role','public.financial_retention_hold_events','DELETE');
  assert not has_table_privilege('service_role','public.financial_retention_hold_events','UPDATE');
  assert not has_table_privilege('service_role','public.financial_retention_reviews','DELETE');
  assert not has_table_privilege('service_role','public.financial_retention_reviews','INSERT');
  insert into public.financial_retention_hold_events(case_ref,action,decision_ref) values('synthetic-case','release','synthetic-release-approval');
  r:=public.financial_retention_dry_run(now());
  assert (r->>'active_global_holds')::int=0;
  assert (r->>'eligible_for_deletion')::int=0,'hold release must never approve deletion';
  assert (select count(*)=2 from public.financial_retention_hold_events),'hold history was lost';
  begin perform public.financial_retention_dry_run(null); raise exception 'null accepted'; exception when raise_exception then if sqlerrm='null accepted' then raise; end if; end;
  begin perform public.financial_retention_dry_run(now()+interval '1 day'); raise exception 'future accepted'; exception when raise_exception then if sqlerrm='future accepted' then raise; end if; end;
end $$;
reset role;
do $$ declare t record; actual text; begin
  for t in select * from medium_financial_fingerprints loop
    execute format('select md5(coalesce(string_agg(to_jsonb(r)::text,'''' order by r.id),'''')) from public.%I r',t.tab) into actual;
    assert actual=t.fingerprint,'dry run modified financial records';
  end loop;
end $$;
rollback;
