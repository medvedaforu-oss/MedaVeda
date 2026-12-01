from hosted_readonly import sql_request, save
from capture_metadata import redact
import json

QUERIES = {
 'hosted-jobs-corrected': """SELECT jobid,jobname,schedule,active,
 pg_catalog.substring(command,'https://[a-z0-9.-]+/functions/v1/[a-z0-9-]+') AS endpoint,
 pg_catalog.strpos(command,'x-play-payment-cron-secret')>0 AS payment_header_present,
 pg_catalog.strpos(command,'x-play-catalog-cron-secret')>0 AS catalog_header_present,
 pg_catalog.strpos(command,'x-razorpay-compensation-secret')>0 AS compensation_header_present,
 pg_catalog.strpos(command,'x-ucb-cron-secret')>0 AS ucb_header_present,
 pg_catalog.strpos(command,'vault.decrypted_secrets')>0 AS vault_reference_present,
 pg_catalog.substring(command,$rx$'phase'[^a-z]+'([a-z]+)'$rx$) AS phase
 FROM cron.job ORDER BY jobid;""",
 'hosted-security-switches': """SELECT 'admin_mfa' AS setting,pg_catalog.count(*) AS singleton_rows,
 pg_catalog.bool_and(require_mfa) AS enabled FROM public.admin_settings WHERE id=true
 UNION ALL SELECT 'new_orders',pg_catalog.count(*),pg_catalog.bool_and(new_orders_enabled)
 FROM public.purchase_settings WHERE id=true;""",
 'hosted-play-queue-aggregate': """SELECT kind,status,pg_catalog.count(*) AS count,
 pg_catalog.min(created_at) AS oldest_created_at,pg_catalog.max(attempts) AS max_attempts,
 pg_catalog.count(*) FILTER(WHERE next_attempt_at<=now()) AS due_count,
 pg_catalog.count(*) FILTER(WHERE lease_until<now()) AS expired_lease_count,
 pg_catalog.min(next_attempt_at) AS earliest_next_attempt,
 pg_catalog.count(*) FILTER(WHERE attempts>=12) AS exhausted_count
 FROM public.play_payment_jobs GROUP BY kind,status ORDER BY kind,status;""",
 'hosted-compensation-aggregate': """SELECT status,pg_catalog.count(*) AS count,
 pg_catalog.min(created_at) AS oldest_created_at,pg_catalog.max(attempts) AS max_attempts,
 pg_catalog.count(*) FILTER(WHERE next_attempt_at<=now()) AS due_count,
 pg_catalog.count(*) FILTER(WHERE lease_until<now()) AS expired_lease_count,
 pg_catalog.count(*) FILTER(WHERE refund_dispatched_at IS NOT NULL) AS dispatched_count
 FROM public.payment_compensations GROUP BY status ORDER BY status;""",
 'hosted-payment-queue-aggregate': """SELECT kind,status,pg_catalog.count(*) AS count,
 pg_catalog.min(created_at) AS oldest_created_at,pg_catalog.max(attempts) AS max_attempts,
 pg_catalog.count(*) FILTER(WHERE next_attempt_at<=now()) AS due_count,
 pg_catalog.count(*) FILTER(WHERE lease_until<now()) AS expired_lease_count,
 pg_catalog.min(next_attempt_at) AS earliest_next_attempt
 FROM public.payment_jobs GROUP BY kind,status ORDER BY kind,status;""",
 'hosted-catalog-aggregate': """SELECT status,pg_catalog.count(*) AS count,
 pg_catalog.max(attempts) AS max_attempts,pg_catalog.min(updated_at) AS oldest_updated_at,
 pg_catalog.count(*) FILTER(WHERE next_attempt_at<=now()) AS due_count,
 pg_catalog.count(*) FILTER(WHERE lease_until<now()) AS expired_lease_count,
 pg_catalog.min(last_synced_at) AS oldest_last_synced_at,pg_catalog.max(last_synced_at) AS latest_last_synced_at
 FROM public.play_price_sync GROUP BY status ORDER BY status;""",
 'hosted-recovery-cursor-metadata': """SELECT start_time_ms,end_time_ms,
 (next_page_token IS NOT NULL AND next_page_token<>'') AS page_token_present,
 lease_until,attempts,next_attempt_at,(last_error IS NOT NULL) AS error_present,updated_at
 FROM public.play_recovery_cursor WHERE id=true;""",
 'hosted-net-history-metadata': """SELECT r.id AS request_id,r.status_code,r.timed_out,
 (r.error_msg IS NOT NULL) AS error_present,r.created
 FROM net._http_response AS r WHERE r.created>now()-interval '24 hours'
 ORDER BY r.created DESC LIMIT 100;""",
 'hosted-job-history-summary': """SELECT j.jobname,j.active,pg_catalog.count(d.runid) AS retained_runs,
 pg_catalog.count(*) FILTER(WHERE d.status='succeeded') AS sql_succeeded,
 pg_catalog.count(*) FILTER(WHERE d.status='failed') AS sql_failed,
 pg_catalog.min(d.start_time) AS earliest_retained_run,pg_catalog.max(d.start_time) AS latest_retained_run,
 pg_catalog.max(d.end_time-d.start_time)::text AS longest_sql_duration
 FROM cron.job AS j LEFT JOIN cron.job_run_details AS d ON d.jobid=j.jobid
 WHERE j.jobname LIKE 'play-%' OR j.jobname LIKE 'ucb-%' OR j.jobname='razorpay-compensation'
 GROUP BY j.jobname,j.active ORDER BY j.jobname;""",
 'hosted-target-size-estimates': """SELECT c.relname,pg_catalog.pg_relation_size(c.oid) AS heap_bytes,
 pg_catalog.pg_total_relation_size(c.oid) AS total_bytes,c.reltuples::bigint AS estimated_rows
 FROM pg_catalog.pg_class AS c JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 WHERE n.nspname='public' AND c.relname IN ('orders','payments','play_void_tokens');""",
}
for label,sql in QUERIES.items():
    data=sql_request(label,sql)
    if data is not None:
        save(label+'.json',redact(data))
        print(json.dumps({'capture':label,'rows':len(data)}))
