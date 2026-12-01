from pathlib import Path
import datetime, json, urllib.request, urllib.error

REF = 'xbvenkfmesugrbjuufyw'
OUT = Path('/tmp/medveda-approval-a-platform-permitted.json')
assert not OUT.exists()
records = []
for suffix in ('database/backups', 'secrets'):
    path = f'/v1/projects/{REF}/{suffix}'
    record = {'project_ref': REF, 'method': 'GET', 'path': path,
              'started_at': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        credential = (Path.home()/'.supabase/access-token').read_text().strip()
        assert credential.startswith('sbp_') and not any(c.isspace() for c in credential)
        request = urllib.request.Request('https://api.supabase.com'+path,
            headers={'Authorization': 'Bearer '+credential}, method='GET')
        with urllib.request.urlopen(request, timeout=20) as response:
            body = response.read(2000001)
            assert len(body) <= 2000000
            payload = json.loads(body)
            record['http_status'] = response.status
        if suffix == 'secrets':
            # Names only: never access, compare, hash, print or persist value fields.
            names = {'PLAY_PAYMENT_CRON_SECRET', 'PLAY_CATALOG_CRON_SECRET',
                     'GOOGLE_PLAY_PACKAGE_NAME', 'GOOGLE_PLAY_SERVICE_ACCOUNT_JSON'}
            record['metadata'] = {'names': sorted(x['name'] for x in payload if x.get('name') in names)}
        else:
            allowed = {'region', 'pitr_enabled', 'walg_enabled',
                       'earliest_physical_backup_date_unix', 'latest_physical_backup_date_unix',
                       'retention_period', 'retention_days'}
            metadata = {k: v for k, v in payload.items() if k in allowed and not isinstance(v, (dict, list))}
            metadata['physical_backup_data'] = {k: v for k, v in payload.get('physical_backup_data', {}).items()
                if k in {'earliest_physical_backup_date_unix', 'latest_physical_backup_date_unix'}}
            metadata['backups'] = [{k: v for k, v in x.items()
                if k in {'inserted_at', 'status', 'is_physical_backup', 'type', 'updated_at'}}
                for x in payload.get('backups', [])]
            record['metadata'] = metadata
        del payload, body, credential, request
        record['result'] = 'SUCCESS'
    except urllib.error.HTTPError as error:
        record.update(result='HTTP_ERROR', http_status=error.code, raw_error_retained=False)
    except Exception as error:
        record.update(result='UNAVAILABLE', error_class=type(error).__name__, raw_error_retained=False)
    record['finished_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    records.append(record)
OUT.write_text(json.dumps(records, indent=2)+'\n')
print(json.dumps(records, indent=2))
