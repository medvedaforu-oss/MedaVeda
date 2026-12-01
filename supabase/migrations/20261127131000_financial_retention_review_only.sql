-- Non-destructive review infrastructure. No retention duration is approved here.
-- No financial row is changed, expired, anonymised or deleted; no job is created.
begin;
set local lock_timeout='5s';
create table public.financial_retention_hold_events (
  id bigint generated always as identity primary key,
  case_ref text not null check(length(trim(case_ref)) between 1 and 160),
  action text not null check(action in ('hold','release')),
  decision_ref text not null check(length(trim(decision_ref)) between 1 and 160),
  recorded_at timestamptz not null default clock_timestamp()
);
create table public.financial_retention_reviews (
  id bigint generated always as identity primary key,
  decision_ref text not null check(length(trim(decision_ref)) between 1 and 160),
  review_before timestamptz not null,
  report jsonb not null,
  recorded_at timestamptz not null default clock_timestamp()
);
alter table public.financial_retention_hold_events enable row level security;
alter table public.financial_retention_reviews enable row level security;
revoke all on public.financial_retention_hold_events,public.financial_retention_reviews from public,anon,authenticated,service_role;
grant select,insert on public.financial_retention_hold_events to service_role;
grant select on public.financial_retention_reviews to service_role;
grant usage on sequence public.financial_retention_hold_events_id_seq to service_role;

create function public.financial_retention_dry_run(p_review_before timestamptz)
returns jsonb language plpgsql stable security definer
set search_path=pg_catalog,public,pg_temp as $$
declare item record; counts jsonb; inventory jsonb:='[]'; active_holds bigint;
begin
  if p_review_before is null or p_review_before>now() then raise exception 'Explicit past review date required'; end if;
  select count(*) into active_holds from (
    select distinct on (case_ref) action from public.financial_retention_hold_events order by case_ref,id desc
  ) h where action='hold';
  -- Fixed identifiers only, no caller-provided table names. Auxiliary tables
  -- without their own clock are counted as undated and protected in full.
  for item in select * from (values
    ('orders','created_at','status not in (''cancelled'',''failed'',''refunded'')'),
    ('payments','verified_at','status is distinct from ''refunded'''),
    ('purchases','created_at','status is distinct from ''refunded'''),
    ('play_void_tokens','first_seen_at','true'),
    ('provider_events','received_at','status<>''applied'' or event_type like ''payment.dispute.%'''),
    ('payment_captures','received_at','status not in (''granted'',''compensated'',''reversed'')'),
    ('payment_compensations','created_at','status<>''refunded'''),
    ('ucb_external_refunds','created_at','status<>''reported'''),
    ('wallet_ledger','created_at','true'),('referrals','created_at','true'),
    ('referral_settings_audit','changed_at','true'),('order_review_flags','created_at','true'),
    ('payment_jobs','created_at','status<>''done'''),('play_payment_jobs','created_at','status<>''done'''),
    ('wallet_credit_policy',null,'true'),('wallet_credit_consumption',null,'true'),
    ('wallet_order_reservations',null,'true'),('first_discount_reservations','created_at','true'),
    ('first_purchase_identities',null,'true'),('payment_sessions','created_at','true')
  ) v(tab,clock_column,unresolved) loop
    execute format('select jsonb_build_object(''table'',%L,''total'',count(*),''oldest'',min(%s),''age_review_count'',count(*) filter(where %s<$1),''unresolved_or_dependency_protected'',count(*) filter(where %s)) from public.%I',
      item.tab,case when item.clock_column is null then 'null::timestamptz' else quote_ident(item.clock_column) end,
      case when item.clock_column is null then 'null::timestamptz' else quote_ident(item.clock_column) end,item.unresolved,item.tab)
      into counts using p_review_before;
    inventory:=inventory||jsonb_build_array(counts);
  end loop;
  return jsonb_build_object('mode','REVIEW_ONLY','policy_status','NOT_APPROVED','review_before',p_review_before,
    'active_global_holds',active_holds,'eligible_for_deletion',0,
    'reason',case when active_holds>0 then 'LEGAL_HOLD_AND_POLICY_NOT_APPROVED' else 'POLICY_NOT_APPROVED' end,
    'inventory',inventory);
end $$;
create function public.record_financial_retention_review(p_review_before timestamptz,p_decision_ref text)
returns jsonb language plpgsql security definer set search_path=pg_catalog,public,pg_temp as $$
declare report jsonb;
begin
  report:=public.financial_retention_dry_run(p_review_before);
  insert into public.financial_retention_reviews(decision_ref,review_before,report) values(p_decision_ref,p_review_before,report);
  return report;
end $$;
revoke all on function public.financial_retention_dry_run(timestamptz),public.record_financial_retention_review(timestamptz,text) from public,anon,authenticated;
grant execute on function public.financial_retention_dry_run(timestamptz),public.record_financial_retention_review(timestamptz,text) to service_role;
commit;
