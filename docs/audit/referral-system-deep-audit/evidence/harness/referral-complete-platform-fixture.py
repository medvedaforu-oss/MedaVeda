import json,pathlib,subprocess
root=pathlib.Path('/home/ganeshp8545/AyurPulse');out=root/'docs/audit/referral-system-deep-audit/evidence/sql';env=json.loads((out/'instance.json').read_text())['environment'];assert env['PGHOST'].startswith('/tmp/medveda-referral-disposable-')
q="""
create trigger on_auth_user_email_changed after update of email on auth.users for each row execute function public.sync_profile_email();
create trigger on_auth_user_phone_confirmed after update of phone,phone_confirmed_at on auth.users for each row execute function public.sync_profile_mobile_verified();
insert into public.play_recovery_cursor(id,start_time_ms,end_time_ms) values(true,(extract(epoch from now())*1000)::bigint-86400000,(extract(epoch from now())*1000)::bigint);
insert into public.nonplay_test_config(environment) values('production-isolated-razorpay-test-v1');
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types) values('nonplay-test-notes','nonplay-test-notes',false,10485760,array['application/pdf']);
create policy nonplay_test_no_direct_storage on storage.objects as restrictive for all to anon,authenticated using(bucket_id<>'nonplay-test-notes') with check(bucket_id<>'nonplay-test-notes');
"""
r=subprocess.run(['psql','-XqAtw','-v','ON_ERROR_STOP=1'],input=q,env=env,cwd=root,text=True,capture_output=True);(out/'complete-platform-fixture.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
old=json.loads((out/'results.json').read_text());(out/'results-before-platform-completion.json').write_text(json.dumps(old,indent=2)+'\n')
for row in old:
 if row['result']!='PASS':p=root/row['log'];p.rename(p.with_name(p.stem+'-before-platform-completion.log'))
script=pathlib.Path('/tmp/referral-run-sql.py').read_text();script=script.replace('def run(item):',"commands=[x for x in commands if x[0] in ['batch1_checks','nonplay-test-isolation','play_payment_pg_checks','play-worker-concurrency-local.py']]\ndef run(item):")
script=script.replace("records=[]","records=[x for x in json.loads((out/'results-before-platform-completion.json').read_text()) if x['result']=='PASS']")
pathlib.Path('/tmp/referral-rerun-four.py').write_text(script)
print('PASS source-declared auth triggers, cursor singleton and test-only storage fixture completed')
