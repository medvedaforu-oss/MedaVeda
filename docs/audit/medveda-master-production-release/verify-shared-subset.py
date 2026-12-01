"""FA-01: exact shared RPCs on real predecessor migrations, isolated local PG only.
No production access. Platform stand-ins are the repository's existing test ones.
"""
import hashlib, json, os, pathlib, subprocess, tempfile, time, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent / ('shared-subset-evidence' + ('-' + sys.argv[1] if len(sys.argv)>1 else ''))
OUT.mkdir(exist_ok=False)
PG = pathlib.Path('/usr/lib/postgresql/17/bin')
SELECTED = ['20261126190000_private_purchase_history.sql', '20261127130000_purchase_content_destinations.sql']
EXPECTED = ['2622a4f4c2860540f77efee20319625fa08f5effc2f4c489fae53a00a20348dd', '0c9f260afba452eb674c6a39b00ab105a6ec4ebfee5b69cd30f43fa5259476ab']
for name, digest in zip(SELECTED, EXPECTED):
    assert hashlib.sha256((ROOT/'supabase/migrations'/name).read_bytes()).hexdigest() == digest
resume = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else None
tail_only = len(sys.argv)>3 and sys.argv[3]=='--tail'
work = pathlib.Path(resume['work']) if resume else pathlib.Path(tempfile.mkdtemp(prefix='medveda-master-shared-'))
assert str(work).startswith('/tmp/medveda-master-shared-') and work.resolve()==work
os.chmod(work, 0o700)
(work/'socket').mkdir(mode=0o700,exist_ok=True)
env = {k: os.environ[k] for k in ('PATH', 'LANG') if k in os.environ}
env.update(PGHOST=str(work/'socket'), PGPORT='55479', PGUSER='postgres', PGPASSFILE='/dev/null', PGCONNECT_TIMEOUT='2', PGOPTIONS='-c search_path=public,extensions -c lock_timeout=5000 -c statement_timeout=30000')
p = [str(PG/'psql'), '-XqAtw', '-v', 'ON_ERROR_STOP=1']
records = []
def run(label, cmd, sql=None, expected=0):
    t=time.monotonic()
    r=subprocess.run([str(x) for x in cmd], input=sql, env=env, cwd=ROOT, capture_output=True, text=True, timeout=60)
    log=OUT/(label+'.log');log.write_text(r.stdout+r.stderr)
    records.append(dict(name=label, exit=r.returncode, expected_exit=expected, seconds=round(time.monotonic()-t,3), log=str(log.relative_to(ROOT)), sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
    (OUT/'commands.json').write_text(json.dumps(records, indent=2)+'\n')
    assert r.returncode==expected, label+': '+r.stderr[-1500:]
    return r.stdout
def sql(label, text, db='ap_ci_master_shared'):
    return run(label,p+['-d',db],text)

fingerprint="""
select jsonb_build_object(
 'functions',(select md5(coalesce(string_agg(pg_get_functiondef(p.oid)||coalesce(p.proacl::text,'')||p.proowner::text,'' order by p.oid),'')) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.prokind='f' and p.proname not in ('get_my_purchase_history','get_my_purchase_destinations')),
 'rows',(select jsonb_object_agg(name,digest) from (
 TABLE_ROWS
 ) d));
"""
tables=['orders','payments','purchases','products','profiles','wallet_ledger','referrals','courses','years','subjects','chapters','notes','app_config']
fingerprint=fingerprint.replace('TABLE_ROWS',' union all '.join("select '"+t+"' name, md5(coalesce(string_agg(to_jsonb(t)::text,'' order by to_jsonb(t)::text),'')) digest from public."+t+' t' for t in tables))
started=False;success=False
try:
    if not resume:
        run('initdb',[PG/'initdb','-D',work/'data','-U','postgres','--auth-local=trust','--auth-host=reject','--no-instructions'])
        with (work/'data/postgresql.conf').open('a') as f:
            f.write("\nlisten_addresses=''\nunix_socket_directories='"+str(work/'socket')+"'\nunix_socket_permissions=0700\nport=55479\n")
    run('start',[PG/'pg_ctl','-D',work/'data','-l',work/'server.log','-w','start']);started=True
    ident=json.loads(sql('identity',"select json_build_object('data',current_setting('data_directory'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr(),'version',current_setting('server_version'));",'postgres'))
    assert ident['data']==str(work/'data') and ident['listen']=='' and ident['addr'] is None
    predecessors=[f for f in sorted((ROOT/'supabase/migrations').glob('*.sql')) if f.name<'20261126190000']
    assert len(predecessors)==94
    (OUT/'inputs.json').write_text(json.dumps({str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in predecessors+[ROOT/'supabase/tests/support/supabase_stub.sql',ROOT/'supabase/tests/support/seed.sql']+[ROOT/'supabase/migrations'/n for n in SELECTED]},indent=2)+'\n')
    if not resume:
        sql('create-db','create database ap_ci_master_shared;','postgres')
        run('platform-stub',p+['-d','ap_ci_master_shared','-f',ROOT/'supabase/tests/support/supabase_stub.sql'])
        for f in predecessors:run('predecessor-'+f.stem,p+['-d','ap_ci_master_shared','-f',f])
        run('seed',p+['-d','ap_ci_master_shared','-f',ROOT/'supabase/tests/support/seed.sql'])
    elif not tail_only:
        assert resume['stopped'] and not resume['pass_all']
        sql('resume-pristine',"do $$ begin assert to_regprocedure('public.get_my_purchase_history(text)') is null and to_regprocedure('public.get_my_purchase_destinations(text)') is null; end $$;")
        sql('drop-owned-clones','drop database ap_ci_master_history;','postgres')
        sql('drop-owned-clone-destinations','drop database ap_ci_master_destinations;','postgres')
    if not tail_only:
        sql('clone-history','create database ap_ci_master_history template ap_ci_master_shared;','postgres')
        sql('clone-destinations','create database ap_ci_master_destinations template ap_ci_master_shared;','postgres')
    before=json.loads(sql('preservation-before',fingerprint))
    if tail_only:
        original=json.loads((pathlib.Path(sys.argv[2]).parent/'preservation-before.log').read_text().splitlines()[0])
        assert original==before, 'resume baseline drift'
    scenarios=[] if tail_only else [('ap_ci_master_history',SELECTED[:1]),('ap_ci_master_destinations',SELECTED[1:]),('ap_ci_master_shared',SELECTED)]
    for db,names in scenarios:
        holder=subprocess.Popen(p+['-d',db],env=env,cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        holder.stdin.write("begin; lock public.orders,public.purchases in row exclusive mode; select 'held';\n");holder.stdin.flush()
        assert holder.stdout.readline().strip()=='held'
        try:
            for name in names:run(db+'-'+name,p+['-d',db,'-f',ROOT/'supabase/migrations'/name])
            assert holder.poll() is None
        finally:
            stdout,stderr=holder.communicate("savepoint representative; insert into public.orders(id,user_id,product_id,scope,chapter_id,course_id,amount,list_price) values('writer-proof','5eed0000-0000-0000-0000-00000000000b','seed_product','chapter','seed_c','bams',49,49); rollback to representative; commit;\n",timeout=10)
            assert holder.returncode==0,stderr
        after=json.loads(sql(db+'-preservation',fingerprint,db));assert before==after
    sql('no-play-transition',"""do $$ begin
      assert not exists(select 1 from information_schema.columns where table_schema='public' and table_name='orders' and column_name='play_order_lane');
      assert to_regprocedure('public.create_play_order(uuid,text,text)') is null;
      assert to_regprocedure('public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)') is null;
      assert to_regprocedure('public.create_play_order(uuid,text)') is not null;
      assert has_column_privilege('authenticated','public.orders','purchase_token','SELECT');
    end $$;""")
    # Existing destination acceptance suite exercises all four branches without lane/digest.
    for db in ['ap_ci_master_destinations','ap_ci_master_shared']:
        run(db+'-destinations',p+['-d',db,'-f',ROOT/'supabase/tests/medium_purchase_destinations_checks.sql'])
    for db in ['ap_ci_master_history','ap_ci_master_shared']:
        run(db+'-history',p+['-d',db,'-f',pathlib.Path(__file__).with_name('shared-history-checks.sql')])
    run('destination-negative-matrix',p+['-d','ap_ci_master_shared','-f',pathlib.Path(__file__).with_name('shared-destination-checks.sql')])
    for name in ['razorpay_snapshot_retry_checks','phase2_referral_wallet_checks']:
        output=run(name,p+['-d','ap_ci_master_shared','-f',ROOT/'supabase/tests'/(name+'.sql')])
        if name=='phase2_referral_wallet_checks':assert '0 FAIL,' in output and 'FAIL ' not in output
    after=json.loads(sql('preservation-after',fingerprint));assert before==after
    (OUT/'preservation.json').write_text(json.dumps({'before':before,'after':after,'equal':before==after,'all_other_public_function_definitions_owners_acls_unchanged':True},indent=2)+'\n')
    success=True
    print('PASS history-only, destinations-only and combined on real 94-migration predecessor; no digest/lane/privacy dependency; protected regressions and writer compatibility')
finally:
    if started:run('stop',[PG/'pg_ctl','-D',work/'data','-m','fast','-w','stop'])
    (OUT/'instance.json').write_text(json.dumps({'work':str(work),'started':started,'stopped':started and records[-1]['name']=='stop' and records[-1]['exit']==0,'pass_all':success,'tcp_listener':False,'hosted_access':False,'predecessor_count':94,'selected_migrations':SELECTED},indent=2)+'\n')
