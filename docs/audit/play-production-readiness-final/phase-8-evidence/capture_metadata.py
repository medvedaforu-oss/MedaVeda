"""Fixed metadata SELECTs only; no customer financial rows or worker calls."""
from hosted_readonly import OUT, REF, request, sql_request, save, utc
import hashlib
import json
import re

QUERIES = {
 'hosted-ledger': """SELECT version,name,pg_catalog.array_length(statements,1) AS statement_count,
 pg_catalog.md5(pg_catalog.array_to_string(statements,E'\\n')) AS statements_md5
 FROM supabase_migrations.schema_migrations ORDER BY version;""",
 'hosted-functions': """SELECT p.oid::pg_catalog.regprocedure::text AS signature,
 p.proname AS name, pg_catalog.pg_get_userbyid(p.proowner) AS owner,
 p.prosecdef AS definer,p.provolatile AS volatility,p.proconfig AS settings,
 p.proacl::text AS acl,p.proargnames AS argument_names,
 pg_catalog.pg_get_function_arguments(p.oid) AS arguments,
 pg_catalog.pg_get_function_result(p.oid) AS returns,
 pg_catalog.has_function_privilege('anon',p.oid,'EXECUTE') AS anon,
 pg_catalog.has_function_privilege('authenticated',p.oid,'EXECUTE') AS authenticated,
 pg_catalog.has_function_privilege('service_role',p.oid,'EXECUTE') AS service,
 p.prosrc AS source,pg_catalog.pg_get_functiondef(p.oid) AS definition
 FROM pg_catalog.pg_proc AS p JOIN pg_catalog.pg_namespace AS n ON n.oid=p.pronamespace
 WHERE n.nspname='public' AND p.prokind='f' ORDER BY signature;""",
 'hosted-relations': """SELECT n.nspname AS schema,c.relname AS name,c.relkind AS kind,
 c.relrowsecurity AS rls,c.relforcerowsecurity AS force_rls,c.relacl::text AS acl,
 pg_catalog.pg_get_userbyid(c.relowner) AS owner,c.reloptions,
 pg_catalog.pg_total_relation_size(c.oid) AS total_bytes
 FROM pg_catalog.pg_class AS c JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 WHERE n.nspname IN ('public','storage') AND c.relkind IN ('r','p','v','m') ORDER BY n.nspname,c.relname;""",
 'hosted-columns': """SELECT n.nspname AS schema,c.relname AS relation,a.attname AS column,
 pg_catalog.format_type(a.atttypid,a.atttypmod) AS type,a.attnotnull AS not_null,
 a.attgenerated,a.attidentity,a.attacl::text AS acl,
 pg_catalog.pg_get_expr(d.adbin,d.adrelid) AS default_expression,
 pg_catalog.has_column_privilege('anon',c.oid,a.attnum,'SELECT') AS anon_select,
 pg_catalog.has_column_privilege('authenticated',c.oid,a.attnum,'SELECT') AS authenticated_select,
 pg_catalog.has_column_privilege('service_role',c.oid,a.attnum,'SELECT') AS service_select
 FROM pg_catalog.pg_attribute AS a JOIN pg_catalog.pg_class AS c ON c.oid=a.attrelid
 JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 LEFT JOIN pg_catalog.pg_attrdef AS d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
 WHERE n.nspname IN ('public','storage') AND c.relkind IN ('r','p','v','m')
 AND a.attnum>0 AND NOT a.attisdropped ORDER BY n.nspname,c.relname,a.attnum;""",
 'hosted-constraints': """SELECT n.nspname AS schema,c.relname AS relation,k.conname AS name,
 k.contype AS type,k.convalidated AS validated,pg_catalog.pg_get_constraintdef(k.oid) AS definition
 FROM pg_catalog.pg_constraint AS k JOIN pg_catalog.pg_class AS c ON c.oid=k.conrelid
 JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 WHERE n.nspname IN ('public','storage') ORDER BY n.nspname,c.relname,k.conname;""",
 'hosted-indexes': """SELECT n.nspname AS schema,t.relname AS relation,i.relname AS name,
 x.indisvalid AS valid,x.indisready AS ready,x.indisunique AS unique,
 pg_catalog.pg_get_indexdef(i.oid) AS definition
 FROM pg_catalog.pg_index AS x JOIN pg_catalog.pg_class AS i ON i.oid=x.indexrelid
 JOIN pg_catalog.pg_class AS t ON t.oid=x.indrelid JOIN pg_catalog.pg_namespace AS n ON n.oid=t.relnamespace
 WHERE n.nspname IN ('public','storage') ORDER BY n.nspname,t.relname,i.relname;""",
 'hosted-triggers': """SELECT n.nspname AS schema,c.relname AS relation,t.tgname AS name,
 t.tgenabled AS enabled,pg_catalog.pg_get_triggerdef(t.oid) AS definition
 FROM pg_catalog.pg_trigger AS t JOIN pg_catalog.pg_class AS c ON c.oid=t.tgrelid
 JOIN pg_catalog.pg_namespace AS n ON n.oid=c.relnamespace
 WHERE n.nspname IN ('public','storage') AND NOT t.tgisinternal ORDER BY n.nspname,c.relname,t.tgname;""",
 'hosted-policies': "SELECT * FROM pg_catalog.pg_policies WHERE schemaname IN ('public','storage') ORDER BY schemaname,tablename,policyname;",
 'hosted-schema-acls': """SELECT n.nspname,pg_catalog.pg_get_userbyid(n.nspowner) AS owner,n.nspacl::text AS acl,
 pg_catalog.has_schema_privilege('anon',n.oid,'CREATE') AS anon_create,
 pg_catalog.has_schema_privilege('authenticated',n.oid,'CREATE') AS authenticated_create,
 pg_catalog.has_schema_privilege('service_role',n.oid,'CREATE') AS service_create
 FROM pg_catalog.pg_namespace AS n WHERE n.nspname IN ('public','storage','extensions');""",
 'hosted-buckets': "SELECT id,name,public,file_size_limit,allowed_mime_types FROM storage.buckets ORDER BY id;",
 'hosted-extension-inventory': """SELECT e.extname,e.extversion,n.nspname AS schema FROM pg_catalog.pg_extension AS e
 JOIN pg_catalog.pg_namespace AS n ON n.oid=e.extnamespace ORDER BY e.extname;""",
 'hosted-jobs': """SELECT jobid,jobname,schedule,active,
 pg_catalog.substring(command FROM 'https://[a-z0-9.-]+/functions/v1/[a-z0-9-]+') AS endpoint,
 pg_catalog.position('x-play-payment-cron-secret' IN command)>0 AS payment_header_present,
 pg_catalog.position('x-play-catalog-cron-secret' IN command)>0 AS catalog_header_present,
 pg_catalog.position('x-razorpay-compensation-secret' IN command)>0 AS compensation_header_present,
 pg_catalog.position('x-ucb-cron-secret' IN command)>0 AS ucb_header_present,
 pg_catalog.position('vault.decrypted_secrets' IN command)>0 AS vault_reference_present,
 pg_catalog.substring(command FROM '''phase''[^a-z]+''([a-z]+)''') AS phase
 FROM cron.job ORDER BY jobid;""",
 'hosted-job-history': """SELECT j.jobname,d.runid,d.jobid,d.status,d.start_time,d.end_time,
 EXTRACT(epoch FROM (d.end_time-d.start_time)) AS execution_seconds,
 CASE WHEN d.status='succeeded' THEN 'SQL succeeded; HTTP/provider outcome separate'
 ELSE 'SQL did not succeed; raw message omitted' END AS outcome_note
 FROM cron.job_run_details AS d JOIN cron.job AS j ON j.jobid=d.jobid
 WHERE d.start_time>now()-interval '7 days'
 AND (j.jobname LIKE 'play-%' OR j.jobname LIKE 'ucb-%' OR j.jobname='razorpay-compensation')
 ORDER BY d.start_time DESC LIMIT 200;""",
}

def redact(value):
    if isinstance(value,list): return [redact(x) for x in value]
    if isinstance(value,dict): return {k:redact(v) for k,v in value.items()}
    if not isinstance(value,str): return value
    for pattern in [r'\bsbp_[A-Za-z0-9_]+',r'\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',
                    r'postgres(?:ql)?://[^\s\'\"]+',r'-----BEGIN[ A-Z]*PRIVATE KEY-----[\s\S]*?-----END[ A-Z]*PRIVATE KEY-----']:
        value=re.sub(pattern,'[REDACTED]',value)
    return value

if __name__=='__main__':
    for label,sql in QUERIES.items():
        data=sql_request(label,sql)
        if data is None: continue
        if label=='hosted-functions':
            for f in data:
                f['body_sha256']=hashlib.sha256(f.pop('source').encode()).hexdigest()
                f['definition_sha256']=hashlib.sha256(f['definition'].encode()).hexdigest()
        cleaned=redact(data)
        save(label+'.json',cleaned)
        print(json.dumps({'capture':label,'rows':len(data),'redaction_changed':data!=cleaned}))
    routes={'edge-inventory':'functions','auth-config':'config/auth',
            'auth-signing-metadata':'config/auth/signing-keys','postgrest-config':'postgrest'}
    auth_allow={'jwt_exp','jwt_aud','jwt_default_group','disable_signup','external_anonymous_users_enabled',
      'mfa_max_enrolled_factors','mfa_totp_enroll_enabled','mfa_totp_verify_enabled',
      'mfa_phone_enroll_enabled','mfa_phone_verify_enabled','sessions_timebox','sessions_inactivity_timeout',
      'sessions_single_per_user','refresh_token_rotation_enabled','security_refresh_token_reuse_interval',
      'password_min_length','password_required_characters','password_hibp_enabled','mailer_autoconfirm',
      'security_manual_linking_enabled','site_url','uri_allow_list','external_email_enabled',
      'external_phone_enabled','security_captcha_enabled','security_update_password_require_reauthentication'}
    for label,route in routes.items():
        data=request(label,f'/v1/projects/{REF}/{route}')
        if data is None: continue
        if label=='auth-config':
            data={'configuration':{k:v for k,v in data.items() if k in auth_allow},
                  'omitted_field_names':sorted(k for k in data if k not in auth_allow)}
        elif label=='postgrest-config':
            data={k:v for k,v in data.items() if k in {'max_rows','db_schema','db_extra_search_path','db_pool'}}
        elif label=='auth-signing-metadata':
            data={'keys':[{k:v for k,v in item.items() if k in {'id','algorithm','status','created_at','updated_at'}}
                          for item in data.get('keys',[])]}
        elif label=='edge-inventory':
            allow={'id','slug','name','status','version','created_at','updated_at','verify_jwt',
                   'entrypoint_path','import_map_path','import_map','ezbr_sha256'}
            data=[{k:v for k,v in f.items() if k in allow} for f in data]
        save(label+'.json',redact(data))
        print(json.dumps({'capture':label,'status':'retained allowlisted metadata'}))
