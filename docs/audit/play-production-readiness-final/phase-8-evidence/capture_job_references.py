from hosted_readonly import sql_request,save
sql="""SELECT j.jobid,j.jobname,
 ARRAY(SELECT m[1] FROM pg_catalog.regexp_matches(j.command,$rx$name\s*=\s*'([A-Za-z0-9_-]+)'$rx$,'g') AS m) AS referenced_vault_names,
 pg_catalog.substring(j.command,$rx$'phase'[^a-z]+'([a-z]+)'$rx$) AS phase,
 pg_catalog.strpos(j.command,'net.http_post')>0 AS calls_http_post
 FROM cron.job AS j WHERE j.jobname LIKE 'play-%' OR j.jobname='razorpay-compensation' OR j.jobname LIKE 'ucb-%'
 ORDER BY j.jobid;"""
data=sql_request('job-vault-name-references',sql)
if data is not None:save('job-vault-name-references.json',data)
