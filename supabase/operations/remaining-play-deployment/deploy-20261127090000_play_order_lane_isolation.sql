-- PREPARATION ONLY. Separate explicit remaining-Play approval required.
-- Exact original migration body; function definitions are not rewritten.
-- STOP on mismatch/error. No retry or automatic rollback after a committed change.
begin;
set local lock_timeout='5s';
set local statement_timeout='120s';
set local idle_in_transaction_session_timeout='15s';
select pg_advisory_xact_lock(2711261900);
lock table supabase_migrations.schema_migrations in share row exclusive mode;
do $guard$ begin
  assert not exists(select 1 from supabase_migrations.schema_migrations where version='20261127090000'), 'STOP: version already installed; reconcile without reapplying';
  assert (select count(*)=97 from supabase_migrations.schema_migrations), 'Migration baseline drift';
  assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='2622a4f4c2860540f77efee20319625fa08f5effc2f4c489fae53a00a20348dd' from supabase_migrations.schema_migrations where version='20261126190000'), 'Shared ledger prerequisite mismatch';
  assert (select encode(sha256(convert_to(prosrc,'UTF8')),'hex')='5a82058becc37d0e9e5cd58f80621150494c93ea010983d606594bae1edb1a78' from pg_proc where oid='public.get_my_purchase_history(text)'::regprocedure), 'Shared RPC prerequisite mismatch';
  assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='0c9f260afba452eb674c6a39b00ab105a6ec4ebfee5b69cd30f43fa5259476ab' from supabase_migrations.schema_migrations where version='20261127130000'), 'Shared ledger prerequisite mismatch';
  assert (select encode(sha256(convert_to(prosrc,'UTF8')),'hex')='4ff90577214438c01c3a902a69e17ef9c8fda637c702d50e6101408c018884f6' from pg_proc where oid='public.get_my_purchase_destinations(text)'::regprocedure), 'Shared RPC prerequisite mismatch';
  assert exists(select 1 from supabase_migrations.schema_migrations where version='20261126190200'), 'Digest predecessor missing';
end $guard$;
-- C4.1 local candidate ONLY: not applied. No default, backfill, financial DML,
-- sales/configuration changes or new client write privileges.
-- Deploy coordination is required: old lane-less checkout/settlement calls deny.
set local lock_timeout = '5s';
set local statement_timeout = '2min';

alter table public.orders add column play_order_lane text;
alter table public.orders add constraint orders_play_order_lane_check
  check (play_order_lane is null or
    (provider = 'play' and play_order_lane in ('production','standalone_test')));
comment on column public.orders.play_order_lane is
  'Immutable server checkout provenance. NULL is unknown legacy origin, never an inferred lane.';

create function public.orders_play_lane_guard()
returns trigger language plpgsql set search_path=pg_catalog,public,pg_temp as $$
begin
  if TG_OP = 'INSERT' then
    if new.provider = 'play' and new.play_order_lane is null then
      raise exception 'Explicit Play order lane required' using errcode='23514';
    end if;
  elsif new.play_order_lane is distinct from old.play_order_lane then
    -- Also blocks NULL -> a guessed lane. Historical adjudication needs its
    -- own evidence and separately reviewed database change.
    raise exception 'orders.play_order_lane is immutable' using errcode='42501';
  end if;
  return new;
end $$;
revoke all on function public.orders_play_lane_guard() from public,anon,authenticated,service_role;
create trigger orders_play_lane_guard before insert or update on public.orders
  for each row execute function public.orders_play_lane_guard();

-- Same publication, eligibility, ownership, price and BUY snapshot logic as
-- 20261112150427; the only new input is explicit, server-selected provenance.
create function public.create_play_order(p_user_id uuid,p_product_id text,p_order_lane text)
returns jsonb language plpgsql security definer set search_path=pg_catalog,public,pg_temp as $$
declare v_product public.products%rowtype; v_profile public.profiles%rowtype;
  v_sku text; v_option text; v_order_id text := gen_random_uuid()::text; v_minutes integer;
begin
  if p_order_lane is null or p_order_lane not in ('production','standalone_test') then
    return jsonb_build_object('ok',false,'code','play_order_lane_required');
  end if;
  -- No isolated Play test entitlement store exists. Do not let a license test
  -- enter shared ownership, first-purchase, referral or wallet accounting.
  -- Deny BEFORE locks, cancellation of prior orders or an INSERT.
  if p_order_lane = 'standalone_test' then
    return jsonb_build_object('ok',false,'code','standalone_test_isolation_hold');
  end if;
  perform pg_advisory_xact_lock(hashtextextended('wallet:' || p_user_id::text,0));
  select * into v_profile from public.profiles where id=p_user_id;
  if not found or v_profile.blocked then return jsonb_build_object('ok',false,'code','account_unavailable'); end if;
  if not public.lock_checkout_publication(p_product_id) then return jsonb_build_object('ok',false,'code','product_unavailable'); end if;
  select * into v_product from public.products where id=p_product_id and active;
  if not found or v_product.course_id is distinct from v_profile.course_id then return jsonb_build_object('ok',false,'code','product_unavailable'); end if;
  if not public.play_notes_product_eligible(v_product) then
    return jsonb_build_object('ok',false,'code','not_billable_notes');
  end if;
  if exists(select 1 from public.purchases where user_id=p_user_id and product_id=p_product_id and status='success') then return jsonb_build_object('ok',false,'code','already_owned'); end if;
  select t.play_sku,t.purchase_option_id into v_sku,v_option
    from public.play_price_tiers t join public.play_price_sync s on s.candidate_sku=t.play_sku
    where t.price_inr=v_product.price and t.active and t.verified_at > now()-interval '24 hours'
      and t.currency_code='INR' and t.region_code='IN' and s.status='ready';
  if v_sku is null then return jsonb_build_object('ok',false,'code','price_tier_pending'); end if;
  select checkout_expiry_minutes into v_minutes from public.referral_settings where id=true;
  update public.orders set status='cancelled',updated_at=now() where user_id=p_user_id and status='created' and provider='play' and purchase_token is null;
  insert into public.orders(id,user_id,product_id,scope,chapter_id,subject_id,year_id,year_ids,course_id,
    amount,list_price,provider,play_sku,play_purchase_option_id,play_order_lane,status,expires_at)
  values(v_order_id,p_user_id,p_product_id,v_product.scope,v_product.chapter_id,v_product.subject_id,v_product.year_id,
    v_product.year_ids,v_product.course_id,v_product.price,v_product.price,'play',v_sku,v_option,p_order_lane,'created',now()+make_interval(mins=>coalesce(v_minutes,30)));
  return jsonb_build_object('ok',true,'order_id',v_order_id,'play_sku',v_sku,'purchase_option_id',v_option);
end $$;
revoke all on function public.create_play_order(uuid,text,text) from public,anon,authenticated;
grant execute on function public.create_play_order(uuid,text,text) to service_role;

-- Keep old signatures resolvable, but never create another unmarked order or
-- let an older verifier settle an order without proving its endpoint lane.
create or replace function public.create_play_order(p_user_id uuid,p_product_id text)
returns jsonb language sql security definer set search_path=pg_catalog,public,pg_temp as $$
  select jsonb_build_object('ok',false,'code','play_order_lane_required');
$$;
revoke all on function public.create_play_order(uuid,text) from public,anon,authenticated;
grant execute on function public.create_play_order(uuid,text) to service_role;

-- Retain the installed settlement implementation unchanged, including its
-- locks, snapshots, token uniqueness, atomic grant/referral logic and retries.
-- Only the guarded SECURITY DEFINER wrapper can invoke this implementation.
alter function public.settle_play_purchase(uuid,text,text,text,text,timestamptz)
  rename to settle_play_purchase_lane_internal;
alter function public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)
  set search_path = pg_catalog,public,pg_temp;
revoke all on function public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)
  from public,anon,authenticated,service_role;

create function public.settle_play_purchase(
  p_user_id uuid,p_order_id text,p_product_id text,p_play_sku text,p_purchase_token text,
  p_paid_at timestamptz,p_order_lane text
)
returns jsonb language plpgsql security definer set search_path=pg_catalog,public,pg_temp as $$
declare o public.orders%rowtype;
begin
  if p_order_lane is null or p_order_lane not in ('production','standalone_test') then
    return jsonb_build_object('ok',false,'code','play_order_lane_required');
  end if;
  -- Preserve the installed settlement lock order: wallet parties, buyer, row.
  perform public.wallet_lock_order_parties((select id from public.orders where id=p_order_id));
  perform pg_advisory_xact_lock(hashtextextended('wallet:' || p_user_id::text,0));
  select * into o from public.orders where id=p_order_id for update;
  if not found or o.user_id is distinct from p_user_id or o.product_id is distinct from p_product_id
     or o.provider <> 'play' or o.play_sku is distinct from p_play_sku
     or o.external_transaction_token is not null or o.external_choice_bound_order_id is not null then
    raise exception 'Play order ownership or product mismatch';
  end if;
  if o.play_order_lane is null then
    return jsonb_build_object('ok',false,'code','play_order_lane_unknown');
  end if;
  if o.play_order_lane is distinct from p_order_lane then
    return jsonb_build_object('ok',false,'code','play_order_lane_mismatch');
  end if;
  -- Includes paid replays: never delegate test receipts to shared settlement.
  -- Existing recorded fulfillment remains readable without re-settlement.
  if o.play_order_lane = 'standalone_test' then
    return jsonb_build_object('ok',false,'code','standalone_test_isolation_hold');
  end if;
  return public.settle_play_purchase_lane_internal(p_user_id,p_order_id,p_product_id,
    p_play_sku,p_purchase_token,p_paid_at);
end $$;
revoke all on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)
  from public,anon,authenticated;
grant execute on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text) to service_role;

create function public.settle_play_purchase(
  p_user_id uuid,p_order_id text,p_product_id text,p_play_sku text,p_purchase_token text,p_paid_at timestamptz
)
returns jsonb language sql security definer set search_path=pg_catalog,public,pg_temp as $$
  select jsonb_build_object('ok',false,'code','play_order_lane_required');
$$;
revoke all on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz)
  from public,anon,authenticated;
grant execute on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz) to service_role;

-- Do not change existing fulfillment/proof RPCs or paid-order recovery workers.
-- They read/recover recorded commitments; they cannot settle an unknown order.

insert into supabase_migrations.schema_migrations(version,name,statements)
values('20261127090000','play_order_lane_isolation',array[$original$-- C4.1 local candidate ONLY: not applied. No default, backfill, financial DML,
-- sales/configuration changes or new client write privileges.
-- Deploy coordination is required: old lane-less checkout/settlement calls deny.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '2min';

alter table public.orders add column play_order_lane text;
alter table public.orders add constraint orders_play_order_lane_check
  check (play_order_lane is null or
    (provider = 'play' and play_order_lane in ('production','standalone_test')));
comment on column public.orders.play_order_lane is
  'Immutable server checkout provenance. NULL is unknown legacy origin, never an inferred lane.';

create function public.orders_play_lane_guard()
returns trigger language plpgsql set search_path=pg_catalog,public,pg_temp as $$
begin
  if TG_OP = 'INSERT' then
    if new.provider = 'play' and new.play_order_lane is null then
      raise exception 'Explicit Play order lane required' using errcode='23514';
    end if;
  elsif new.play_order_lane is distinct from old.play_order_lane then
    -- Also blocks NULL -> a guessed lane. Historical adjudication needs its
    -- own evidence and separately reviewed database change.
    raise exception 'orders.play_order_lane is immutable' using errcode='42501';
  end if;
  return new;
end $$;
revoke all on function public.orders_play_lane_guard() from public,anon,authenticated,service_role;
create trigger orders_play_lane_guard before insert or update on public.orders
  for each row execute function public.orders_play_lane_guard();

-- Same publication, eligibility, ownership, price and BUY snapshot logic as
-- 20261112150427; the only new input is explicit, server-selected provenance.
create function public.create_play_order(p_user_id uuid,p_product_id text,p_order_lane text)
returns jsonb language plpgsql security definer set search_path=pg_catalog,public,pg_temp as $$
declare v_product public.products%rowtype; v_profile public.profiles%rowtype;
  v_sku text; v_option text; v_order_id text := gen_random_uuid()::text; v_minutes integer;
begin
  if p_order_lane is null or p_order_lane not in ('production','standalone_test') then
    return jsonb_build_object('ok',false,'code','play_order_lane_required');
  end if;
  -- No isolated Play test entitlement store exists. Do not let a license test
  -- enter shared ownership, first-purchase, referral or wallet accounting.
  -- Deny BEFORE locks, cancellation of prior orders or an INSERT.
  if p_order_lane = 'standalone_test' then
    return jsonb_build_object('ok',false,'code','standalone_test_isolation_hold');
  end if;
  perform pg_advisory_xact_lock(hashtextextended('wallet:' || p_user_id::text,0));
  select * into v_profile from public.profiles where id=p_user_id;
  if not found or v_profile.blocked then return jsonb_build_object('ok',false,'code','account_unavailable'); end if;
  if not public.lock_checkout_publication(p_product_id) then return jsonb_build_object('ok',false,'code','product_unavailable'); end if;
  select * into v_product from public.products where id=p_product_id and active;
  if not found or v_product.course_id is distinct from v_profile.course_id then return jsonb_build_object('ok',false,'code','product_unavailable'); end if;
  if not public.play_notes_product_eligible(v_product) then
    return jsonb_build_object('ok',false,'code','not_billable_notes');
  end if;
  if exists(select 1 from public.purchases where user_id=p_user_id and product_id=p_product_id and status='success') then return jsonb_build_object('ok',false,'code','already_owned'); end if;
  select t.play_sku,t.purchase_option_id into v_sku,v_option
    from public.play_price_tiers t join public.play_price_sync s on s.candidate_sku=t.play_sku
    where t.price_inr=v_product.price and t.active and t.verified_at > now()-interval '24 hours'
      and t.currency_code='INR' and t.region_code='IN' and s.status='ready';
  if v_sku is null then return jsonb_build_object('ok',false,'code','price_tier_pending'); end if;
  select checkout_expiry_minutes into v_minutes from public.referral_settings where id=true;
  update public.orders set status='cancelled',updated_at=now() where user_id=p_user_id and status='created' and provider='play' and purchase_token is null;
  insert into public.orders(id,user_id,product_id,scope,chapter_id,subject_id,year_id,year_ids,course_id,
    amount,list_price,provider,play_sku,play_purchase_option_id,play_order_lane,status,expires_at)
  values(v_order_id,p_user_id,p_product_id,v_product.scope,v_product.chapter_id,v_product.subject_id,v_product.year_id,
    v_product.year_ids,v_product.course_id,v_product.price,v_product.price,'play',v_sku,v_option,p_order_lane,'created',now()+make_interval(mins=>coalesce(v_minutes,30)));
  return jsonb_build_object('ok',true,'order_id',v_order_id,'play_sku',v_sku,'purchase_option_id',v_option);
end $$;
revoke all on function public.create_play_order(uuid,text,text) from public,anon,authenticated;
grant execute on function public.create_play_order(uuid,text,text) to service_role;

-- Keep old signatures resolvable, but never create another unmarked order or
-- let an older verifier settle an order without proving its endpoint lane.
create or replace function public.create_play_order(p_user_id uuid,p_product_id text)
returns jsonb language sql security definer set search_path=pg_catalog,public,pg_temp as $$
  select jsonb_build_object('ok',false,'code','play_order_lane_required');
$$;
revoke all on function public.create_play_order(uuid,text) from public,anon,authenticated;
grant execute on function public.create_play_order(uuid,text) to service_role;

-- Retain the installed settlement implementation unchanged, including its
-- locks, snapshots, token uniqueness, atomic grant/referral logic and retries.
-- Only the guarded SECURITY DEFINER wrapper can invoke this implementation.
alter function public.settle_play_purchase(uuid,text,text,text,text,timestamptz)
  rename to settle_play_purchase_lane_internal;
alter function public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)
  set search_path = pg_catalog,public,pg_temp;
revoke all on function public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)
  from public,anon,authenticated,service_role;

create function public.settle_play_purchase(
  p_user_id uuid,p_order_id text,p_product_id text,p_play_sku text,p_purchase_token text,
  p_paid_at timestamptz,p_order_lane text
)
returns jsonb language plpgsql security definer set search_path=pg_catalog,public,pg_temp as $$
declare o public.orders%rowtype;
begin
  if p_order_lane is null or p_order_lane not in ('production','standalone_test') then
    return jsonb_build_object('ok',false,'code','play_order_lane_required');
  end if;
  -- Preserve the installed settlement lock order: wallet parties, buyer, row.
  perform public.wallet_lock_order_parties((select id from public.orders where id=p_order_id));
  perform pg_advisory_xact_lock(hashtextextended('wallet:' || p_user_id::text,0));
  select * into o from public.orders where id=p_order_id for update;
  if not found or o.user_id is distinct from p_user_id or o.product_id is distinct from p_product_id
     or o.provider <> 'play' or o.play_sku is distinct from p_play_sku
     or o.external_transaction_token is not null or o.external_choice_bound_order_id is not null then
    raise exception 'Play order ownership or product mismatch';
  end if;
  if o.play_order_lane is null then
    return jsonb_build_object('ok',false,'code','play_order_lane_unknown');
  end if;
  if o.play_order_lane is distinct from p_order_lane then
    return jsonb_build_object('ok',false,'code','play_order_lane_mismatch');
  end if;
  -- Includes paid replays: never delegate test receipts to shared settlement.
  -- Existing recorded fulfillment remains readable without re-settlement.
  if o.play_order_lane = 'standalone_test' then
    return jsonb_build_object('ok',false,'code','standalone_test_isolation_hold');
  end if;
  return public.settle_play_purchase_lane_internal(p_user_id,p_order_id,p_product_id,
    p_play_sku,p_purchase_token,p_paid_at);
end $$;
revoke all on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)
  from public,anon,authenticated;
grant execute on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text) to service_role;

create function public.settle_play_purchase(
  p_user_id uuid,p_order_id text,p_product_id text,p_play_sku text,p_purchase_token text,p_paid_at timestamptz
)
returns jsonb language sql security definer set search_path=pg_catalog,public,pg_temp as $$
  select jsonb_build_object('ok',false,'code','play_order_lane_required');
$$;
revoke all on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz)
  from public,anon,authenticated;
grant execute on function public.settle_play_purchase(uuid,text,text,text,text,timestamptz) to service_role;

-- Do not change existing fulfillment/proof RPCs or paid-order recovery workers.
-- They read/recover recorded commitments; they cannot settle an unknown order.
commit;
$original$]::text[]);
do $verify$ begin
  assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='bb2ffdcfc206cee2ef2879d26b9378775b8da9df7c0af26173590ccc07862451' from supabase_migrations.schema_migrations where version='20261127090000'), 'Ledger source mismatch';
end $verify$;
commit;
