from hosted_readonly import REF, request, save
import hashlib,json
data=request('source-probe',f'/v1/projects/{REF}/functions/create-play-order/body',raw=True)
if data is None: raise SystemExit(2)
meta={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'prefix_hex':data[:8].hex()}
try:
    parsed=json.loads(data)
    meta['json_type']=type(parsed).__name__
    if isinstance(parsed,dict): meta['top_level_keys']=list(parsed)
except Exception: meta['json_type']=None
save('source-probe-format.json',meta)
print(json.dumps(meta))
