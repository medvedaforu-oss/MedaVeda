from hosted_readonly import REF,request,save
import hashlib,json,re
data=request('edge-secret-names-final',f'/v1/projects/{REF}/secrets')
if data is None:raise SystemExit(2)
mapping={x.get('name'):x.get('value') for x in data}
flags=[]
for name in ['PLAY_STANDALONE_TEST_ENABLED','RAZORPAY_COMPENSATION_ENABLED','RAZORPAY_COMPENSATION_AFTER','PLAY_CATALOG_WRITE_APPROVALS','PLAY_STANDALONE_TEST_USER_IDS']:
 digest=mapping.get(name)
 flags.append({'name':name,'present':name in mapping,
    'equals_true':digest==hashlib.sha256(b'true').hexdigest() if name.endswith('_ENABLED') else None,
    'equals_false':digest==hashlib.sha256(b'false').hexdigest() if name.endswith('_ENABLED') else None})
save('edge-control-flag-booleans.json',flags)
pairs=[('PLAY_CATALOG_CRON_SECRET','PLAY_CATALOG_CRON_SECRET'),('PLAY_PAYMENT_CRON_SECRET','PLAY_PAYMENT_CRON_SECRET'),
       ('RAZORPAY_COMPENSATION_WORKER_SECRET','razorpay_compensation_worker_secret')]
rows=[]
for edge,vault in pairs:
 digest=mapping.get(edge);record={'edge_name':edge,'vault_name':vault,'match':None}
 if isinstance(digest,str) and re.fullmatch('[a-f0-9]{64}',digest):
  template="""BEGIN READ ONLY; SET LOCAL statement_timeout='10s';
SELECT pg_catalog.count(*) AS vault_rows,
 pg_catalog.bool_and(pg_catalog.encode(extensions.digest(decrypted_secret,'sha256'),'hex')='[DIGEST_PARAMETER]') AS match
FROM vault.decrypted_secrets WHERE name='[VAULT_NAME_PARAMETER]'; ROLLBACK;"""
  save('secret-agreement-final-'+edge+'-sql.json',{'redacted_query_template':template,'digest_retained':False})
  sql=template.replace('[DIGEST_PARAMETER]',digest).replace('[VAULT_NAME_PARAMETER]',vault)
  result=request('secret-agreement-final-'+edge,f'/v1/projects/{REF}/database/query/read-only',sql)
  if result is not None:
   record['vault_rows']=result[0]['vault_rows'];record['match']=result[0]['match'] if result[0]['vault_rows']==1 else False
 rows.append(record)
save('worker-secret-agreement-final.json',rows)
print(json.dumps({'flags':flags,'agreements':rows}))
