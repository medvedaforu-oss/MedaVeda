"""Phase 8 allowlisted Management API inspection. Never prints credentials or raw errors."""
from pathlib import Path
import datetime
import hashlib
import json
import re
import sys
import urllib.request
import urllib.error

OUT = Path(__file__).resolve().parent
REF = 'xbvenkfmesugrbjuufyw'
BASE = 'https://api.supabase.com'
PREFIX = 'permitted-' if sys.argv[1:] == ['identity-permitted'] else ''

def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def save(name, value):
    path = OUT / (PREFIX + name)
    if path.exists():
        raise RuntimeError('Refusing evidence overwrite')
    path.write_text(json.dumps(value, indent=2) + '\n')

def request(label, path, query=None, raw=False, parameters=None):
    allowed = ['/v1/profile', f'/v1/projects/{REF}',
               f'/v1/projects/{REF}/database/query/read-only',
               f'/v1/projects/{REF}/functions', f'/v1/projects/{REF}/config/auth',
               f'/v1/projects/{REF}/config/auth/signing-keys', f'/v1/projects/{REF}/postgrest',
               f'/v1/projects/{REF}/secrets']
    source_path = re.fullmatch('/v1/projects/' + REF + '/functions/[a-z0-9-]+/body', path)
    if path not in allowed and not source_path:
        raise RuntimeError('Non-allowlisted endpoint')
    if (query is not None) != path.endswith('/database/query/read-only'):
        raise RuntimeError('Unsafe request mode')
    credential = Path.home() / '.supabase/access-token'
    token = credential.read_text().strip()
    if not token.startswith('sbp_') or any(c.isspace() for c in token):
        save(label + '-request.json', {'at_utc': utc(), 'status': 'BLOCKED',
                                     'reason': 'Existing credential format unavailable; no credential output'})
        return None
    body = json.dumps({'query': query, **({'parameters':parameters} if parameters is not None else {})}).encode() if query is not None else None
    req = urllib.request.Request(BASE + path, data=body,
          headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'},
          method='POST' if query is not None else 'GET')
    meta = {'started_at_utc': utc(), 'method': req.method, 'endpoint': path,
            'credential_source': 'existing CLI account credential, memory only',
            'query_sha256': hashlib.sha256(query.encode()).hexdigest() if query else None}
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            meta['http_status'] = response.status
            meta['content_type'] = response.headers.get('Content-Type')
            limit = 80_000_000 if raw else 20_000_000
            payload = response.read(limit + 1)
            meta['bytes_received'] = len(payload)
            if len(payload) > limit:
                raise ValueError('Response exceeds inspection bound')
            result = payload if raw else json.loads(payload)
        meta['result'] = 'SUCCESS'
    except urllib.error.HTTPError as e:
        meta.update(http_status=e.code, result='HTTP_ERROR', raw_error_body_retained=False)
        try:
            err=json.loads(e.read(100000))
            message=str(err.get('message','')).lower()
            meta['error_category']=next((tag for tag in ['permission denied','syntax error','parameter','does not exist','read-only'] if tag in message),'other; raw omitted')
            code=err.get('code')
            if isinstance(code,str) and re.fullmatch('[A-Z0-9]{5}',code):meta['sqlstate']=code
        except Exception:pass
        result = None
    except Exception as e:
        meta.update(result='TRANSPORT_OR_DECODE_ERROR', error_class=type(e).__name__,
                    raw_error_retained=False)
        result = None
    meta['finished_at_utc'] = utc()
    save(label + '-request.json', meta)
    print(json.dumps({'label': label, **meta}))
    return result

def sql_request(label, sql):
    identity = json.loads((OUT / 'permitted-project-identity.json').read_text())
    preflight = json.loads((OUT / 'sql-preflight-result.json').read_text())
    if not identity.get('ref_matches') or not identity.get('name_matches') or not any(
        r.get('role') == 'supabase_read_only_user' and r.get('transaction_read_only') == 'on'
        and r.get('rolsuper') is False for r in preflight):
        raise RuntimeError('Read-only identity prerequisites unavailable')
    wrapped = "BEGIN READ ONLY; SET LOCAL statement_timeout='15s'; SET LOCAL lock_timeout='2s';\n" + sql + '\nROLLBACK;'
    save(label + '-sql.json', {'query': wrapped})
    return request(label, f'/v1/projects/{REF}/database/query/read-only', wrapped)

if __name__ == '__main__':
    if sys.argv[1:] == ['sql-preflight']:
        identity = json.loads((OUT / 'permitted-project-identity.json').read_text())
        if not identity.get('ref_matches') or not identity.get('name_matches'):
            raise SystemExit('Identity prerequisite not satisfied')
        sql = """BEGIN READ ONLY;
SET LOCAL statement_timeout='10s';
SET LOCAL lock_timeout='2s';
SELECT current_user AS role, session_user AS session_role,
 pg_catalog.current_database() AS database,
 pg_catalog.current_setting('transaction_read_only') AS transaction_read_only,
 pg_catalog.current_setting('server_version') AS server_version,
 r.rolsuper, r.rolbypassrls, r.rolcreaterole, r.rolcreatedb,
 pg_catalog.clock_timestamp() AS observed_at
FROM pg_catalog.pg_roles AS r WHERE r.rolname=current_user;
ROLLBACK;"""
        save('sql-preflight.sql.json', {'query': sql})
        data = request('sql-preflight', f'/v1/projects/{REF}/database/query/read-only', sql)
        if data is None:
            raise SystemExit(2)
        save('sql-preflight-result.json', data)
        print(json.dumps(data))
        raise SystemExit(0)
    if sys.argv[1:] not in (['identity'], ['identity-permitted']):
        raise SystemExit('Only identity preflight currently enabled')
    profile = request('account-identity', '/v1/profile')
    if profile is None:
        raise SystemExit(2)
    account_id = str(profile.get('id', '')) if isinstance(profile, dict) else ''
    save('account-identity.json', {'verified_at_utc': utc(),
          'authenticated_profile_received': True,
          'account_id_sha256': hashlib.sha256(account_id.encode()).hexdigest() if account_id else None,
          'raw_profile_retained': False})
    project = request('project-identity', f'/v1/projects/{REF}')
    if project is None:
        raise SystemExit(2)
    identity = {k: project.get(k) for k in ['id', 'name', 'status', 'region', 'created_at']}
    identity.update(verified_at_utc=utc(), authorized_environment='PRODUCTION',
                    expected_ref=REF, ref_matches=project.get('id') == REF,
                    expected_name='MedVeda', name_matches=str(project.get('name', '')).casefold() == 'medveda')
    save('project-identity.json', identity)
    print(json.dumps(identity))
    if not identity['ref_matches'] or not identity['name_matches']:
        raise SystemExit(3)
