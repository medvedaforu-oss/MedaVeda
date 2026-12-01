-- PROPOSED ONLY; explicit B-shared approval required for xbvenkfmesugrbjuufyw.
-- Original function/grant SQL unchanged; outer boundary adds atomic ledger recording.
-- Stop if version/function already exists. Never reapply automatically.
begin;
set local lock_timeout='5s';
set local statement_timeout='30s';
select pg_advisory_xact_lock(2711261900);
lock table supabase_migrations.schema_migrations in share row exclusive mode;
do $guard$ begin
  if exists(select 1 from supabase_migrations.schema_migrations where version='20261126190000')
     or exists(select 1 from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.proname='get_my_purchase_history') then
    raise exception 'STOP: installed version or function; reconcile hashes without reapplying';
  end if;
end $guard$;
-- Add a token-free history API. Entitlement reads remain success-only.
-- No historical or customer records are changed.
create or replace function public.get_my_purchase_history(p_after_id text default null)
returns table(id text,order_id text,product_title text,scope text,amount numeric,status text,created_at timestamptz)
language sql stable security definer
set search_path=pg_catalog,public,pg_temp as $$
  with history as (
    select p.id,p.order_id,coalesce(p.product_title,pr.title,'Package') as product_title,
      p.scope,p.amount,
      case when o.status='refunded' then 'refunded' else p.status end as status,
      coalesce(o.payment_completed_at,p.created_at) as created_at
    from public.purchases p
    left join public.orders o on o.id=p.order_id and o.user_id=auth.uid()
    left join public.products pr on pr.id=p.product_id
    where p.user_id=auth.uid()
    union all
    select 'order:'||o.id,o.id,coalesce(pr.title,'Package'),o.scope,o.amount,
      case when o.status='paid' then 'pending' else o.status end,
      coalesce(o.payment_completed_at,o.created_at)
    from public.orders o left join public.products pr on pr.id=o.product_id
    where o.user_id=auth.uid() and not exists (
      select 1 from public.purchases p where p.order_id=o.id and p.user_id=auth.uid())
  )
  select h.* from history h where p_after_id is null or h.id>p_after_id
  order by h.id limit 250;
$$;
revoke all on function public.get_my_purchase_history(text) from public,anon;
grant execute on function public.get_my_purchase_history(text) to authenticated,service_role;

do $verify$ declare p record; begin
  select * into strict p from pg_proc where oid='public.get_my_purchase_history(text)'::regprocedure;
  assert encode(sha256(convert_to(p.prosrc,'UTF8')),'hex')='5a82058becc37d0e9e5cd58f80621150494c93ea010983d606594bae1edb1a78','Unexpected function source';
  assert p.proowner=(select oid from pg_roles where rolname=current_user),'Unexpected function owner';
  assert p.prosecdef and p.provolatile='s','Unexpected function attributes';
  assert replace(p.proconfig[1],' ','')='search_path=pg_catalog,public,pg_temp','Unexpected search path';
  assert not has_function_privilege('anon',p.oid,'EXECUTE'),'Anonymous execution allowed';
  assert has_function_privilege('authenticated',p.oid,'EXECUTE'),'Authenticated execution missing';
  assert not exists(select 1 from aclexplode(p.proacl) where grantee=0 and privilege_type='EXECUTE'),'PUBLIC execution allowed';
end $verify$;
insert into supabase_migrations.schema_migrations(version,name,statements)
values('20261126190000','private_purchase_history',array[$original$-- Add a token-free history API. Entitlement reads remain success-only.
-- No historical or customer records are changed.
begin;
create or replace function public.get_my_purchase_history(p_after_id text default null)
returns table(id text,order_id text,product_title text,scope text,amount numeric,status text,created_at timestamptz)
language sql stable security definer
set search_path=pg_catalog,public,pg_temp as $$
  with history as (
    select p.id,p.order_id,coalesce(p.product_title,pr.title,'Package') as product_title,
      p.scope,p.amount,
      case when o.status='refunded' then 'refunded' else p.status end as status,
      coalesce(o.payment_completed_at,p.created_at) as created_at
    from public.purchases p
    left join public.orders o on o.id=p.order_id and o.user_id=auth.uid()
    left join public.products pr on pr.id=p.product_id
    where p.user_id=auth.uid()
    union all
    select 'order:'||o.id,o.id,coalesce(pr.title,'Package'),o.scope,o.amount,
      case when o.status='paid' then 'pending' else o.status end,
      coalesce(o.payment_completed_at,o.created_at)
    from public.orders o left join public.products pr on pr.id=o.product_id
    where o.user_id=auth.uid() and not exists (
      select 1 from public.purchases p where p.order_id=o.id and p.user_id=auth.uid())
  )
  select h.* from history h where p_after_id is null or h.id>p_after_id
  order by h.id limit 250;
$$;
revoke all on function public.get_my_purchase_history(text) from public,anon;
grant execute on function public.get_my_purchase_history(text) to authenticated,service_role;
commit;
$original$]::text[]);
commit;
