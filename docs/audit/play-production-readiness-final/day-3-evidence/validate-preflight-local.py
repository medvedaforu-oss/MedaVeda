"""Parse/run proposed read-only queries on synthetic local platform metadata.
Platform metadata stand-ins are not hosted evidence or financial predecessors.
"""
from pathlib import Path
import json
import os
import subprocess

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
state=json.loads((OUT/'local-instance.json').read_text())
work=Path(state['work'])
assert work.parent == Path('/tmp') and work.name.startswith('medveda-day3-subset-')
assert state['stopped'] and state['pass_all'] and not state['network_listener']
env={k:os.environ[k] for k in ['PATH','LANG'] if k in os.environ}
env.update(PGHOST=str(work/'socket'),PGPORT='55473',PGUSER='postgres',PGPASSFILE='/dev/null',PGCONNECT_TIMEOUT='2')
pg=Path('/usr/lib/postgresql/17/bin')
records=[]


def run(label,args,sql=None):
    r=subprocess.run([str(x) for x in args],input=sql,env=env,text=True,capture_output=True,timeout=45)
    (OUT/(label+'.log')).write_text(r.stdout+r.stderr)
    records.append(dict(label=label,exit=r.returncode))
    assert r.returncode==0,label+': '+r.stderr[-1800:]
    return r.stdout


p=[pg/'psql','-XqAtw','-v','ON_ERROR_STOP=1','-d','ap_ci_day3_subset']
run('query-check-start',[pg/'pg_ctl','-D',work/'data','-l',work/'server.log','-w','start'])
try:
    # Only mirrors platform catalogs absent in plain PostgreSQL. No real scheduler.
    run('query-check-platform-fixtures',p,"""
      create schema if not exists supabase_migrations;
      create table if not exists supabase_migrations.schema_migrations(version text,name text,statements text[]);
      alter table cron.job add column if not exists active boolean default false;
      create schema if not exists vault;create table if not exists vault.secrets(name text);
    """)
    for n in ['hosted-01-schema-contracts','hosted-02-legacy-aggregates','hosted-03-operational-metadata','hosted-04-postdeployment']:
        run('local-validation-'+n,p+['-f',OUT/(n+'.sql')])
    source=json.loads((OUT/'play-release-inputs.json').read_text())
    definitions={c['definition']['signature']:c['definition'] for f in source['edge_functions'].values() for c in f['rpc_calls']}
    definitions.update({c['definition']['signature']:c['definition'] for client in source['clients'] for c in client['rpc_calls']})
    checks=[]
    for signature,definition in sorted(definitions.items()):
        result=json.loads(run('contract-'+definition['name'],p,
            "select json_build_object('hash',encode(sha256(convert_to(prosrc,'UTF8')),'hex'),'names',proargnames) from pg_proc where oid='public."+signature+"'::regprocedure;"))
        assert result['hash']==definition['body_sha256'],signature
        assert (result['names'] or [])[:len(definition['parameters'])]==[x['name'] for x in definition['parameters']],signature
        checks.append(dict(signature=signature,body_sha256=result['hash'],named_inputs_match=True))
    (OUT/'executed-function-contracts.json').write_text(json.dumps(checks,indent=2)+'\n')
finally:
    run('query-check-stop',[pg/'pg_ctl','-D',work/'data','-m','fast','-w','stop'])
    (OUT/'query-validation.json').write_text(json.dumps(records,indent=2)+'\n')
print('PASS proposed SQL on synthetic local platform catalogs; exact named inputs/body hashes for all selected Edge/client RPCs')
