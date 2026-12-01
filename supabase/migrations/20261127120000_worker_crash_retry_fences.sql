-- Worker crash recovery only. No scheduler activation, provider call or financial backfill.
-- Preserve dispatch fences, candidate SKU identity and all completed financial facts.
begin;
set local lock_timeout='5s';
create or replace function public.claim_play_payment_jobs(p_kind text,p_limit integer default 20)
returns table(order_id text,lease_id uuid,attempts integer)
language plpgsql security definer set search_path=public as $$
begin
  if p_kind not in ('consume','reconcile') or p_limit < 1 or p_limit > 20 then
    raise exception 'invalid Play job claim';
  end if;
  -- Crashed workers never reach finish; exhausted expired claims must still park.
  update public.play_payment_jobs j set status='parked',lease_id=null,lease_until=null,
    last_error='Retry limit reached after worker lease expiry',updated_at=now()
    where j.kind=p_kind and j.attempts>=12 and
      (j.status='pending' or (j.status='leased' and j.lease_until<now()));
  return query with due as (
    select j.kind,j.order_id from public.play_payment_jobs j
    where j.kind=p_kind and j.attempts<12 and j.next_attempt_at<=now()
      and (j.status='pending' or (j.status='leased' and j.lease_until<now()))
    order by j.next_attempt_at,j.created_at,j.order_id
    for update skip locked limit p_limit
  ), claimed as (
    update public.play_payment_jobs j set status='leased',lease_id=gen_random_uuid(),
      lease_until=now()+interval '3 minutes',attempts=j.attempts+1,updated_at=now()
    from due d where j.kind=d.kind and j.order_id=d.order_id
    returning j.order_id,j.lease_id,j.attempts
  ) select c.order_id,c.lease_id,c.attempts from claimed c;
end $$;

create or replace function public.claim_play_price_sync()
returns table(price_inr numeric, candidate_sku text, purchase_option_id text, lease_id uuid)
language plpgsql security definer set search_path = public as $$
declare v_row public.play_price_sync%rowtype; v_lease uuid := gen_random_uuid();
begin
  with exhausted as (
    update public.play_price_sync s set status='failed',lease_id=null,lease_until=null,
      last_error='Retry limit reached after worker lease expiry',updated_at=now()
    where s.attempts>=12 and
      (s.status='pending' or (s.status='running' and s.lease_until<now()))
    returning s.price_inr,s.candidate_sku
  ) insert into public.play_price_sync_logs(price_inr,play_sku,event,detail)
    select e.price_inr,e.candidate_sku,'failed','Retry limit reached after worker lease expiry'
    from exhausted e;
  select * into v_row from public.play_price_sync s
    where ((s.status = 'pending' and s.next_attempt_at <= now())
       or (s.status='running' and s.lease_until < now()))
    and s.attempts<12
    and exists(select 1 from public.products p where p.price=s.price_inr
      and public.play_notes_product_eligible(p))
    order by s.next_attempt_at, s.price_inr for update skip locked limit 1;
  if not found then return; end if;
  update public.play_price_sync s set status='running', lease_id=v_lease,
    lease_until=now()+interval '3 minutes', attempts=s.attempts+1, updated_at=now()
    where s.price_inr=v_row.price_inr;
  insert into public.play_price_sync_logs(price_inr,play_sku,event)
    values(v_row.price_inr,v_row.candidate_sku,'claimed');
  price_inr:=v_row.price_inr; candidate_sku:=v_row.candidate_sku;
  purchase_option_id:=v_row.purchase_option_id; lease_id:=v_lease;
  return next;
end; $$;

create or replace function public.requeue_stale_play_price_sync()
returns integer language plpgsql security definer set search_path=public as $$
declare v_count integer;
begin
  update public.play_price_sync s set status='pending',attempts=0,next_attempt_at=now(),updated_at=now()
    where s.status='ready' and s.last_synced_at < now()-interval '24 hours'
      and exists(select 1 from public.products p where p.price=s.price_inr
        and public.play_notes_product_eligible(p));
  get diagnostics v_count = row_count;
  return v_count;
end; $$;

create or replace function public.retry_play_price_sync(p_price numeric)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not public.am_i_admin() then raise exception 'Admin access required' using errcode='42501'; end if;
  if not exists(select 1 from public.products p where p.price=p_price
    and public.play_notes_product_eligible(p)) then return false; end if;
  update public.play_price_sync set status='pending', attempts=0, next_attempt_at=now(), last_error=null, updated_at=now()
    where price_inr=p_price and (lease_until is null or lease_until < now());
  if not found then return false; end if;
  insert into public.play_price_sync_logs(price_inr,play_sku,event,detail)
    select price_inr,candidate_sku,'queued','admin retry' from public.play_price_sync where price_inr=p_price;
  return true;
end; $$;

create or replace function public.finish_razorpay_compensation(p_payment_id text,p_lease_id uuid,p_refund_id text default null)
returns boolean language plpgsql security definer set search_path='' as $$
begin
  if p_refund_id is not null then
    if p_refund_id !~ '^rfnd_[a-zA-Z0-9]+$' or
        public.prepare_razorpay_compensation(p_payment_id,p_lease_id,false) is null then return false; end if;
    -- Existing reversal handles wallet/referral accounting and preserves an
    -- original purchase when this is an additional capture. No Google reporting.
    perform public.reverse_refunded_capture(p_payment_id);
    update public.payment_captures set status='compensated' where payment_id=p_payment_id;
    update public.payment_compensations set status='refunded',provider_refund_id=p_refund_id,
      worker_lease_id=null,lease_until=null,last_error=null where payment_id=p_payment_id;
    -- Retire only an already-existing legacy compensation job, without enqueueing other phases.
    update public.payment_jobs set status='done',lease_id=null,lease_until=null,last_error=null
      where kind='compensate' and target_id=p_payment_id;
    return true;
  end if;
  update public.payment_compensations set status=case when attempts>=12 then 'parked' else 'pending' end,
    worker_lease_id=null,lease_until=null,last_error='Compensation recovery requires retry or reconciliation',
    next_attempt_at=now()+make_interval(secs=>least(3600,60*power(2,least(attempts-1,6)))::integer)
    where payment_id=p_payment_id and worker_lease_id=p_lease_id and p_lease_id is not null and status='processing' and lease_until>now();
  return found;
end $$;
revoke all on function public.claim_play_payment_jobs(text,integer), public.claim_play_price_sync(),
  public.requeue_stale_play_price_sync(), public.finish_razorpay_compensation(text,uuid,text)
  from public,anon,authenticated;
grant execute on function public.claim_play_payment_jobs(text,integer), public.claim_play_price_sync(),
  public.requeue_stale_play_price_sync(), public.finish_razorpay_compensation(text,uuid,text) to service_role;
revoke all on function public.retry_play_price_sync(numeric) from public,anon,authenticated;
grant execute on function public.retry_play_price_sync(numeric) to authenticated;
commit;
