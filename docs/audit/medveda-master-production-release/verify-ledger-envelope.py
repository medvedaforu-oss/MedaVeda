"""Test proposed B-shared wrappers on a task-owned clone, never hosted."""
import hashlib,json,os,pathlib,subprocess,time,sys
ROOT=pathlib.Path(__file__).resolve().parents[3]
OUT=pathlib.Path(__file__).resolve().parent/('ledger-evidence'+('-'+sys.argv[1] if len(sys.argv)>1 else ''))
OUT.mkdir(exist_ok=False)
BASE=OUT.parent
instance=json.loads((BASE/'shared-subset-evidence-final2/instance.json').read_text())
work=pathlib.Path(instance['work'])
assert instance['stopped'] and instance['pass_all'] and str(work).startswith('/tmp/medveda-master-shared-') and work.resolve()==work
PG=pathlib.Path('/usr/lib/postgresql/17/bin')
env={k:os.environ[k] for k in ('PATH','LANG') if k in os.environ}
env.update(PGHOST=str(work/'socket'),PGPORT='55479',PGUSER='postgres',PGPASSFILE='/dev/null',PGCONNECT_TIMEOUT='2')
p=[str(PG/'psql'),'-XqAtw','-v','ON_ERROR_STOP=1']
records=[]
def run(label,args,sql=None,expected=0):
    r=subprocess.run([str(x) for x in args],input=sql,cwd=ROOT,env=env,capture_output=True,text=True,timeout=45)
    log=OUT/(label+'.log');log.write_text(r.stdout+r.stderr)
    records.append(dict(name=label,exit=r.returncode,expected_exit=expected,log=str(log.relative_to(ROOT)),sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
    (OUT/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
    assert r.returncode==expected,(label,r.stderr[-1500:])
    return r.stdout
def sql(label,text,db='ap_ci_master_ledger'):return run(label,p+['-d',db],text)
success=False
try:
    run('start',[PG/'pg_ctl','-D',work/'data','-l',work/'server.log','-w','start'])
    identity=json.loads(sql('identity',"select json_build_object('data',current_setting('data_directory'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr());",'postgres'))
    assert identity=={'data':str(work/'data'),'listen':'','addr':None}
    sql('drop-owned-previous-clone','drop database if exists ap_ci_master_ledger;','postgres')
    sql('clone','create database ap_ci_master_ledger template ap_ci_master_shared;','postgres')
    sql('local-ledger-fixture',"""drop function public.get_my_purchase_history(text);drop function public.get_my_purchase_destinations(text);
      create schema supabase_migrations; create table supabase_migrations.schema_migrations(version text primary key,statements text[],name text);""")
    manifest=json.loads((BASE/'shared-rpc-deployment/manifest.json').read_text())
    first,second=manifest['records']
    for r in (first,second):assert hashlib.sha256((ROOT/r['wrapper']).read_bytes()).hexdigest()==r['wrapper_sha256']
    run('history-envelope',p+['-d','ap_ci_master_ledger','-f',ROOT/first['wrapper']])
    repeat=run('expected-repeat-rejected',p+['-d','ap_ci_master_ledger','-f',ROOT/first['wrapper']],expected=3)
    assert 'STOP: installed version or function' in (OUT/'expected-repeat-rejected.log').read_text()
    sql('inject-ledger-failure',"alter table supabase_migrations.schema_migrations add constraint reject_second check(version<>'20261127130000');")
    run('expected-ledger-failure',p+['-d','ap_ci_master_ledger','-f',ROOT/second['wrapper']],expected=3)
    sql('atomic-rollback-proof',"""do $$ begin
      assert to_regprocedure('public.get_my_purchase_destinations(text)') is null;
      assert not exists(select 1 from supabase_migrations.schema_migrations where version='20261127130000');
      assert to_regprocedure('public.get_my_purchase_history(text)') is not null;
      assert (select count(*)=1 from supabase_migrations.schema_migrations);
    end $$; alter table supabase_migrations.schema_migrations drop constraint reject_second;""")
    run('destinations-envelope',p+['-d','ap_ci_master_ledger','-f',ROOT/second['wrapper']])
    post=run('postflight',p+['-d','ap_ci_master_ledger','-f',BASE/'shared-rpc-deployment/postflight.sql'])
    rows=[json.loads(line) for line in post.splitlines() if line.startswith('{')]
    assert len(rows)==2
    for r in rows:
        assert all(r[k] is True for k in ('exists','body_matches','security_definer','stable','anonymous_denied','authenticated_allowed','public_denied'))
        assert r['owner']=='postgres'
    assert post.count('|t')==2,'ledger original payload hash mismatch'
    success=True
    print('PASS atomic function+ledger envelopes, exact prosrc/ACL/statement hashes, repeat denial and ledger-failure rollback')
finally:
    run('stop',[PG/'pg_ctl','-D',work/'data','-m','fast','-w','stop'])
    (OUT/'result.json').write_text(json.dumps({'pass_all':success,'hosted_operations':0,'ledger_schema_standin':True,'stopped':True,'real_hosted_ledger_schema_requires_preflight':True},indent=2)+'\n')
