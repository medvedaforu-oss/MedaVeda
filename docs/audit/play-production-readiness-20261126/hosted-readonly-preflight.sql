-- Owner-run metadata read only. No queue claims, RPC settlement, cron invocation,
-- Vault values, customer identities, purchase tokens or configuration changes.
begin transaction read only;
select now() as evidence_time_utc;
select version from supabase_migrations.schema_migrations
where version in ('20261126190000','20261126190100','20261126190200')
order by version;
select p.id as backend_product_id,p.title,p.price,p.active,p.scope,p.product_type,
  p.course_id,p.chapter_id,p.subject_id,p.year_id,p.year_ids,
  public.play_notes_product_eligible(p) as backend_notes_eligible,
  public.play_price_validation(p.price) as local_price_policy_error,
  s.status as sync_status,s.candidate_sku,s.purchase_option_id,
  t.active as tier_active,t.currency_code,t.region_code,t.verified_at
from public.products p
left join public.play_price_sync s on s.price_inr=p.price
left join public.play_price_tiers t on t.play_sku=s.candidate_sku
where p.id in (
  '22d0ad36-9e30-481f-a884-c7380e2e7270','3ce87bfa-06f3-4f06-9a56-f07f50676708',
  'bd7f49a9-90b2-45a9-b1b3-968968b9da76','be6704dd-0070-46a8-a907-6c8fe6e454e2',
  '05950c11-10c1-45d7-b32c-e28d25957949','5318dd99-c3f1-4277-8fbf-f4dbcde9bae4',
  '7003d6b3-e3c7-46e6-85a2-0324d5a8f9fe','9ac5b8c9-f511-43c3-91d8-3be337b6b19d',
  'b3da0fe4-ccb3-403c-a133-be7b04771cd0','c561ae42-5616-4690-97fa-cfbbd8bd7cbc',
  'fbceed65-1f8f-492a-bac7-0c90292c32a4','65607154-7aa8-4ee2-a267-aebdebc88bec',
  'e003ae37-5441-4d88-a20e-ba2be49d3326')
order by p.id;
select jobid,jobname,schedule,active from cron.job
where jobname in ('play-catalog-sync','play-consume','play-reconcile','play-voids')
order by jobname;
select kind,status,count(*) from public.play_payment_jobs group by kind,status;
select backlog_count,parked_count,oldest_job_at,cursor_lag_seconds,cursor_failures
from public.play_recovery_metrics;
select new_orders_enabled from public.purchase_settings where id=true;
rollback;
