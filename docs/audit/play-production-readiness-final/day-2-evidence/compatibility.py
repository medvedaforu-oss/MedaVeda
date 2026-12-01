"""Disposable Unix-socket-only ACL/RPC probe; predecessor financial bodies are stubs.
No hosted connection, customer data, full-chain replay or financial validation.
"""
import os, json, subprocess, tempfile, pathlib
ROOT=pathlib.Path('/home/ganeshp8545/AyurPulse')
OUT=ROOT/'docs/audit/play-production-readiness-final/day-2-evidence'
PG=pathlib.Path('/usr/lib/postgresql/17/bin')
work=pathlib.Path(tempfile.mkdtemp(prefix='medveda-day2-compat-'))
os.chmod(work,0o700); (work/'socket').mkdir(mode=0o700)
env={'PATH':os.environ['PATH'],'LANG':'C.UTF-8','PGHOST':str(work/'socket'),'PGPORT':'55468','PGUSER':'postgres','PGPASSFILE':'/dev/null','PGCONNECT_TIMEOUT':'2'}
records=[]
def jsonrow(value):
 return json.loads(next(line for line in value.splitlines() if line.startswith("{")))
def run(label,args,sql=None):
 r=subprocess.run([str(a) for a in args],input=sql,env=env,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=45)
 (OUT/('compat-'+label+'.log')).write_text(r.stdout)
 records.append({'label':label,'exit':r.returncode})
 if r.returncode: raise RuntimeError(label+': '+r.stdout[-1800:])
 return r.stdout
p=[PG/'psql','-XqAtw','-v','ON_ERROR_STOP=1']
started=False
try:
 run('init',[PG/'initdb','-D',work/'data','-U','postgres','--auth-local=trust','--auth-host=reject','--no-instructions'])
 with (work/'data/postgresql.conf').open('a') as f:f.write("\nlisten_addresses=''\nunix_socket_directories='"+str(work/'socket')+"'\nunix_socket_permissions=0700\nport=55468\n")
 run('start',[PG/'pg_ctl','-D',work/'data','-l',work/'server.log','-w','start']); started=True
 identity=jsonrow(run('identity',p+['-d','postgres','-c',"select json_build_object('dir',current_setting('data_directory'),'socket',current_setting('unix_socket_directories'),'listen',current_setting('listen_addresses'),'addr',inet_server_addr());"]))
 assert identity=={'dir':str(work/'data'),'socket':str(work/'socket'),'listen':'','addr':None}
 run('roles',p+['-d','postgres'],"create role anon; create role authenticated; create role service_role;")
 setup="""
create table public.orders(id text primary key,user_id uuid,product_id text,provider text,play_sku text,status text,purchase_token text,external_transaction_token text,external_choice_bound_order_id text);
create table public.payments(id text,purchase_token text);
create table public.products(id text);
create table public.profiles(id uuid);
create function public.wallet_lock_order_parties(text) returns void language sql as $$select$$;
create function public.create_play_order(p_user_id uuid,p_product_id text) returns jsonb language sql as $$select '{"ok":true}'::jsonb$$;
create function public.settle_play_purchase(p_user_id uuid,p_order_id text,p_product_id text,p_play_sku text,p_purchase_token text,p_paid_at timestamptz) returns jsonb language sql as $$select '{"ok":true}'::jsonb$$;
grant usage on schema public to authenticated,service_role;
grant select on public.orders,public.payments to authenticated;
insert into public.orders(id,user_id,product_id,provider,play_sku,status,purchase_token) values('legacy','11111111-1111-4111-8111-111111111111','notes','play','sku','paid','synthetic-legacy-token');
"""
 checks="""
do $$begin
 assert public.create_play_order('11111111-1111-4111-8111-111111111111','notes')->>'code'='play_order_lane_required';
 assert public.settle_play_purchase('11111111-1111-4111-8111-111111111111','legacy','notes','sku','synthetic-legacy-token',now())->>'code'='play_order_lane_required';
 assert public.settle_play_purchase('11111111-1111-4111-8111-111111111111','legacy','notes','sku','synthetic-legacy-token',now(),'production')->>'code'='play_order_lane_unknown';
 assert not has_function_privilege('service_role','public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)','execute');
 assert has_function_privilege('service_role','public.create_play_order(uuid,text,text)','execute');
 assert has_function_privilege('service_role','public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)','execute');
 assert not has_function_privilege('authenticated','public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)','execute');
 assert public.create_play_order('11111111-1111-4111-8111-111111111111','notes','standalone_test')->>'code'='standalone_test_isolation_hold';
 begin update public.orders set play_order_lane='production' where id='legacy'; raise exception 'immutable lane bypass'; exception when insufficient_privilege then null; end;
 begin insert into public.orders(id,provider) values('bad','play'); raise exception 'missing lane bypass'; exception when check_violation then null; end;
 insert into public.orders(id,provider) values('razorpay','razorpay');
 assert (select play_order_lane is null and status='paid' and purchase_token='synthetic-legacy-token' from public.orders where id='legacy');
end $$;
"""
 results=[]
 for scenario in ['defer-privacy','privacy-first','privacy-last']:
  db='ap_ci_day2_'+scenario.replace('-','_')
  run(scenario+'-create',p+['-d','postgres','-c','create database '+db])
  run(scenario+'-setup',p+['-d',db],setup)
  if scenario=='privacy-first':run(scenario+'-privacy',p+['-d',db,'-f','supabase/migrations/20261126190100_private_payment_tokens.sql'])
  run(scenario+'-lane',p+['-d',db,'-f','supabase/migrations/20261127090000_play_order_lane_isolation.sql'])
  if scenario=='privacy-last':run(scenario+'-privacy',p+['-d',db,'-f','supabase/migrations/20261126190100_private_payment_tokens.sql'])
  run(scenario+'-checks',p+['-d',db],checks)
  flags=jsonrow(run(scenario+'-grants',p+['-d',db,'-c',"select json_build_object('table_select',has_table_privilege('authenticated','public.orders','select'),'token',has_column_privilege('authenticated','public.orders','purchase_token','select'),'lane',has_column_privilege('authenticated','public.orders','play_order_lane','select'),'id',has_column_privilege('authenticated','public.orders','id','select')); "]))
  expected={'table_select':scenario=='defer-privacy','token':scenario=='defer-privacy','lane':scenario!='privacy-first','id':True}
  assert flags==expected,(scenario,flags)
  run(scenario+'-metadata-read',p+['-d',db],"set role authenticated; select id,status,provider from public.orders; reset role;")
  # Actual wildcard reads establish old-client compatibility without customer rows.
  r=subprocess.run([str(a) for a in p+['-d',db,'-c','set role authenticated; select * from public.orders;']],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=10)
  assert (r.returncode==0)==(scenario=='defer-privacy')
  (OUT/('compat-'+scenario+'-wildcard.log')).write_text('PASS expected wildcard '+('success' if r.returncode==0 else 'permission denial')+' using synthetic rows only\n')
  results.append({'scenario':scenario,'grants':flags,'wildcard_succeeds':r.returncode==0,'checks':'PASS'})
 run('result-write-placeholder',p+['-d','postgres','-c','select 1'])
 (OUT/'compatibility-results.json').write_text(json.dumps({'scope':'Isolated real lane/privacy migrations against minimal synthetic predecessor stubs; not full backend or financial body validation','identity':identity,'results':results,'records':records},indent=2)+'\n')
 print('PASS three isolated ACL/signature/legacy-lane scenarios; zero full-chain replays')
finally:
 if started:run('stop',[PG/'pg_ctl','-D',work/'data','-m','fast','-w','stop'])
 (OUT/'compatibility-instance.json').write_text(json.dumps({'work':str(work),'started':started,'stopped':started and records[-1]['label']=='stop' and records[-1]['exit']==0,'no_tcp_listener':True,'no_hosted_connection':True,'records':records},indent=2)+'\n')
