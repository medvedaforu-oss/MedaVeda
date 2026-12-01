-- Add a token-free history API. Entitlement reads remain success-only.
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
