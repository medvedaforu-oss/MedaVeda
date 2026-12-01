from hosted_readonly import REF,request,save
import re,json
data=request('edge-secret-names',f'/v1/projects/{REF}/secrets')
if data is None:raise SystemExit(2)
save('edge-secret-presence.json',[{'name':x.get('name'),'updated_at':x.get('updated_at')} for x in data])
names=['PLAY_CATALOG_CRON_SECRET','PLAY_PAYMENT_CRON_SECRET','RAZORPAY_COMPENSATION_WORKER_SECRET','UCB_REPORT_CRON_SECRET']
result=[]
for name in names:
    item=next((x for x in data if x.get('name')==name),None)
    digest=item.get('value') if item else None
    record={'name':name,'edge_name_present':item is not None,'match':None}
    if isinstance(digest,str) and re.fullmatch('[a-fA-F0-9]{64}',digest):
        sql="""BEGIN READ ONLY; SET LOCAL statement_timeout='10s';
SELECT name, pg_catalog.count(*) AS vault_rows,
 pg_catalog.bool_and(pg_catalog.encode(extensions.digest(decrypted_secret,'sha256'),'hex')=$1::text) AS secret_digest_match
FROM vault.decrypted_secrets WHERE name=$2::text GROUP BY name;
ROLLBACK;"""
        save('secret-agreement-'+name+'-sql.json',{'query':sql,'parameter_values_retained':False})
        agreement=request('secret-agreement-'+name,f'/v1/projects/{REF}/database/query/read-only',sql,parameters=[digest.lower(),name])
        record['digest_shape_supported']=True
        if agreement is not None:
            record['vault_rows']=sum(x.get('vault_rows',0) for x in agreement)
            record['match']=bool(agreement) and all(x.get('secret_digest_match') is True and x.get('vault_rows')==1 for x in agreement)
    else:record['digest_shape_supported']=False
    result.append(record)
save('worker-secret-agreement.json',result)
print(json.dumps(result))
