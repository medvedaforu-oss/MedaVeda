from hosted_readonly import OUT,REF,request,sql_request,save
import json
sql="""SELECT pg_catalog.clock_timestamp() AS observed_at,current_user AS role,
 pg_catalog.current_setting('transaction_read_only') AS transaction_read_only,
 (SELECT pg_catalog.count(*) FROM supabase_migrations.schema_migrations) AS migration_count,
 (SELECT new_orders_enabled FROM public.purchase_settings WHERE id=true) AS new_orders_enabled,
 (SELECT require_mfa FROM public.admin_settings WHERE id=true) AS admin_mfa_required;"""
d=sql_request('hosted-postflight',sql)
if d is not None:save('hosted-postflight.json',d)
inventory=request('edge-inventory-postflight',f'/v1/projects/{REF}/functions')
if inventory is not None:
 allow={'id','slug','name','status','version','created_at','updated_at','verify_jwt','entrypoint_path','import_map_path','import_map','ezbr_sha256'}
 clean=[{k:v for k,v in f.items() if k in allow} for f in inventory]
 save('edge-inventory-postflight.json',clean)
 before={x['slug']:x for x in json.loads((OUT/'edge-inventory.json').read_text())}
 after={x['slug']:x for x in clean}
 save('edge-inventory-observation-consistency.json',{'metadata_unchanged':before==after,
   'differences':[{'name':k,'before':before.get(k),'after':after.get(k)} for k in before.keys()|after.keys() if before.get(k)!=after.get(k)],
   'note':'Matching bracketing metadata is not an atomic cross-service snapshot or signed source provenance.'})
