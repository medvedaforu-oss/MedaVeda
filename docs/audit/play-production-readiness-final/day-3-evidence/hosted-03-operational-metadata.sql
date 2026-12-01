-- PROPOSED ONLY; no job invocation, claims, catalog synchronization, secret reads.
begin read only;
set local lock_timeout='1s';
set local statement_timeout='15s';
select c.relname,c.reltuples::bigint estimated_rows,
 pg_relation_size(c.oid) heap_bytes,pg_total_relation_size(c.oid) total_bytes
from pg_class c join pg_namespace n on n.oid=c.relnamespace
where n.nspname='public' and c.relname in ('orders','payments','play_void_tokens');
select c.relname,l.mode,l.granted,count(*) lock_count
from pg_locks l join pg_class c on c.oid=l.relation
join pg_namespace n on n.oid=c.relnamespace
where n.nspname='public' and c.relname in ('orders','payments','play_void_tokens')
group by c.relname,l.mode,l.granted order by c.relname,l.mode,l.granted;
select count(*) filter(where state='active') active_sessions,
 count(*) filter(where state='idle in transaction') idle_transactions,
 count(*) filter(where xact_start<now()-interval '30 seconds') transactions_over_30s
from pg_stat_activity where datname=current_database() and pid<>pg_backend_pid();
select jobname,schedule,active,md5(command) command_md5,
 command like '%https://xbvenkfmesugrbjuufyw.supabase.co/functions/v1/%' target_ref_matches,
 command like '%/play-payment-worker%' payment_route,
 command like '%/sync-play-catalog%' catalog_route,
 command like '%x-play-payment-cron-secret%' payment_header,
 command like '%x-play-catalog-cron-secret%' catalog_header,
 command like '%PLAY_PAYMENT_CRON_SECRET%' payment_vault_reference,
 command like '%PLAY_CATALOG_CRON_SECRET%' catalog_vault_reference,
 command like '%90000%' expected_http_timeout,
 command like '%consume%' consume_phase,command like '%reconcile%' reconcile_phase,
 command like '%voids%' voids_phase
from cron.job where jobname in ('play-catalog-sync','play-consume','play-reconcile','play-voids')
order by jobname;
-- Metadata only: does not select encrypted/decrypted secret values or digests.
select name,count(*) entry_count from vault.secrets
where name in ('PLAY_PAYMENT_CRON_SECRET','PLAY_CATALOG_CRON_SECRET') group by name;
select kind,status,count(*) job_count,
 count(*) filter(where lease_until>now()) live_lease_count,
 count(*) filter(where next_attempt_at<=now()) due_count
from public.play_payment_jobs group by kind,status order by kind,status;
select count(*) cursor_rows,count(*) filter(where lease_until>now()) live_leases,
 count(*) filter(where next_page_token is not null) continuing_pages,
 max(attempts) max_attempts from public.play_recovery_cursor;
select t.price_inr,t.play_sku,t.purchase_option_id,t.currency_code,t.region_code,t.active,
 t.verified_at>now()-interval '24 hours' fresh,s.status
from public.play_price_tiers t left join public.play_price_sync s on s.candidate_sku=t.play_sku
order by t.price_inr;
select status,count(*) tier_jobs from public.play_price_sync group by status order by status;
rollback;
