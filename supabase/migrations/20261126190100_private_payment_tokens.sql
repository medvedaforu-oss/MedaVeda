-- Client read access retains RLS and payment metadata, excludes provider tokens.
-- Backend service_role privileges and all financial rows remain unchanged.
begin;
revoke select on public.orders,public.payments from public,anon,authenticated;
revoke select(purchase_token,external_transaction_token) on public.orders from public,anon,authenticated;
revoke select(purchase_token) on public.payments from public,anon,authenticated;
do $$
declare tab text; cols text;
begin
  foreach tab in array array['orders','payments'] loop
    select string_agg(quote_ident(column_name),',' order by ordinal_position) into cols
    from information_schema.columns where table_schema='public' and table_name=tab
      and column_name not in ('purchase_token','external_transaction_token');
    execute format('grant select(%s) on public.%I to authenticated',cols,tab);
  end loop;
end $$;
commit;
