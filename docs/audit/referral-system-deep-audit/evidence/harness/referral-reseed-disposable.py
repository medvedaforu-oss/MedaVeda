import pathlib,json,subprocess,os
root=pathlib.Path('/home/ganeshp8545/AyurPulse');out=root/'docs/audit/referral-system-deep-audit/evidence/sql';meta=json.loads((out/'instance.json').read_text());work=pathlib.Path(meta['work']);assert str(work).startswith('/tmp/medveda-referral-disposable-') and work.resolve()==work
env=meta['environment'];p=['/usr/lib/postgresql/17/bin/psql','-XqAtw','-v','ON_ERROR_STOP=1']
def run(label,sql=None,file=None,db='ap_ci_referral_template'):
 r=subprocess.run(p+['-d',db]+(['-f',str(file)] if file else []),input=sql,env=env,cwd=root,text=True,capture_output=True,timeout=90);(out/(label+'.log')).write_text(r.stdout+r.stderr);assert r.returncode==0,label+': '+r.stderr[-1800:];return r.stdout
run('recreate-disposable','drop database ap_ci_referral_template; create database ap_ci_referral_template;',db='postgres')
run('platform-standins',file=root/'supabase/tests/support/supabase_stub.sql')
run('reset-fixture-defaults',"alter default privileges in schema public revoke all on tables from anon,authenticated,service_role; alter default privileges in schema public revoke all on sequences from anon,authenticated,service_role; alter default privileges in schema public revoke all on functions from anon,authenticated,service_role;")
run('restore-schema',pathlib.Path('/tmp/medveda-referral-local-schema.sql').read_text().replace('CREATE SCHEMA public;','CREATE SCHEMA IF NOT EXISTS public;'))
run('synthetic-seed',"""
create trigger on_auth_user_created after insert on auth.users for each row execute function public.handle_new_user();
insert into public.courses(id,name,code,active) values('bams','BAMS','BAMS',true),('bhms','BHMS','BHMS',true);
insert into public.referral_settings(id) values(true);
insert into public.admin_settings(id,require_mfa) values(true,false);
insert into public.purchase_settings(id,new_orders_enabled) values(true,false);
""")
run('repository-seed',file=root/'supabase/tests/support/seed.sql')
meta['identity']=json.loads(run('identity',"select json_build_object('database',current_database(),'data',current_setting('data_directory'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr());"));assert meta['identity']['data']==str(work/'data') and meta['identity']['listen']=='' and meta['identity']['addr'] is None
meta['prepared']=True;(out/'instance.json').write_text(json.dumps(meta,indent=2)+'\n');print('PASS disposable schema clone prepared; migrations applied ZERO; no source DB records exported')
