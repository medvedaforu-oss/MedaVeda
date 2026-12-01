from hosted_readonly import sql_request,save
queries={
 'existing-http-outcome-projection':"""SELECT r.id AS request_id,r.status_code,r.created,
 CASE WHEN pg_catalog.pg_input_is_valid(r.content,'jsonb') THEN r.content::jsonb->>'ok' ELSE NULL END AS ok,
 CASE WHEN pg_catalog.pg_input_is_valid(r.content,'jsonb') THEN r.content::jsonb->>'processed' ELSE NULL END AS processed,
 CASE WHEN pg_catalog.pg_input_is_valid(r.content,'jsonb') THEN (r.content::jsonb ? 'error') ELSE NULL END AS response_error_present
 FROM net._http_response AS r WHERE r.created>now()-interval '24 hours' ORDER BY r.created DESC LIMIT 100;""",
 'vault-secret-name-metadata':"""SELECT name,pg_catalog.count(*) AS count FROM vault.secrets
 WHERE name IN ('PLAY_CATALOG_CRON_SECRET','PLAY_PAYMENT_CRON_SECRET','RAZORPAY_COMPENSATION_WORKER_SECRET','UCB_REPORT_CRON_SECRET')
 GROUP BY name ORDER BY name;""",
}
for label,sql in queries.items():
 data=sql_request(label,sql)
 if data is not None:save(label+'.json',data)
