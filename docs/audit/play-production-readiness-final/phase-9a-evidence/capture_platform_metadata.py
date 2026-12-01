"""Phase 9A: fixed GET-only metadata fallback; never saves secrets or backups."""
from pathlib import Path
import datetime, hashlib, json, urllib.request, urllib.error

OUT = Path(__file__).resolve().parent
REF = 'xbvenkfmesugrbjuufyw'

def capture(label, suffix):
    assert suffix in ('database/backups', 'secrets')
    path = f'/v1/projects/{REF}/{suffix}'
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    token = (Path.home()/'.supabase/access-token').read_text().strip()
    assert token.startswith('sbp_') and not any(c.isspace() for c in token)
    req = urllib.request.Request('https://api.supabase.com'+path,
        headers={'Authorization':'Bearer '+token}, method='GET')
    meta = {'project':REF, 'method':'GET','path':path,'started_at':started}
    result = None
    try:
        with urllib.request.urlopen(req,timeout=25) as response:
            payload = json.loads(response.read(2000000))
            meta['http_status'] = response.status
        if suffix == 'secrets':
            result = [{'name':x.get('name'),'updated_at':x.get('updated_at'),
                'equals_true':x.get('value')==hashlib.sha256(b'true').hexdigest()
                    if x.get('name','').endswith('_ENABLED') else None}
                for x in payload]
        else:
            allow = {'region','pitr_enabled','walg_enabled','physical_backup_data',
                'earliest_physical_backup_date_unix','latest_physical_backup_date_unix'}
            result = {k:v for k,v in payload.items() if k in allow and not isinstance(v,(dict,list))}
            physical = payload.get('physical_backup_data')
            if isinstance(physical,dict):
                result['physical_backup_data']={k:v for k,v in physical.items()
                    if k in {'earliest_physical_backup_date_unix','latest_physical_backup_date_unix'}}
            result['backups']=[{k:v for k,v in x.items()
                if k in {'inserted_at','status','is_physical_backup','type','updated_at'}}
                for x in payload.get('backups',[])]
            result['omitted_field_names'] = sorted(set(payload)-set(result))
        meta['result']='SUCCESS'
    except urllib.error.HTTPError as e:
        meta.update(http_status=e.code,result='HTTP_ERROR',raw_body_retained=False)
    except Exception as e:
        meta.update(result='TRANSPORT_ERROR',error_class=type(e).__name__)
    meta['finished_at']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    target=OUT/(label+'.json')
    assert not target.exists(), 'Evidence overwrite refused'
    target.write_text(json.dumps({'request':meta,'metadata':result},indent=2)+'\n')
    print(json.dumps(meta))

if __name__=='__main__':
    capture('platform-backup-metadata','database/backups')
    capture('platform-secret-name-metadata','secrets')
