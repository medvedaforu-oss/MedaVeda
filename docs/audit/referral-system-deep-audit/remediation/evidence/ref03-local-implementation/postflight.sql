-- PREPARED ONLY: execute on a named hosted target only after separate approval.
-- Read-only metadata; no customer rows, credentials, payments or configuration writes.
begin read only;
select current_database(),version(),current_setting('transaction_isolation') as session_isolation,
 current_setting('default_transaction_isolation') as default_isolation;
with expected(signature,sha256,owner,acl) as (values
 ('apply_referral_code(text)','b3b52263186eb6f8edec7fe67cf8f0f1e5739a1dc4b65987986e4d45e50121a7','postgres','{postgres=X/postgres,authenticated=X/postgres,service_role=X/postgres}'),
 ('wallet_lock_order_parties(text)','782e1249449a6cd6d5ea2f34a5c09b08fbaff0312cb3ecae746bc9e80b7f024c','postgres','{postgres=X/postgres}'),
 ('reverse_play_payment(text)','d66bf99d3b13abdd97fc5d8693ebf30807c81cd78f3f705c1a0bdd30c35dda30','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('reverse_refunded_capture(text)','0f209fd6689c4665076c12dd27961a9aeddce5bd64d87a94814e769dc96e897a','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('reverse_payment(text,text,boolean)','7b39e3392899b5edcf7ff9829b7910ceaa7abc4828f05e4ce77748f9c5895f9a','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('prepare_razorpay_compensation(text,uuid,boolean)','baa28239537a7ad75e83207d1caf4699995b27fdb9800af280d7054990b9b659','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('settle_razorpay_payment(text,text,text,bigint,timestamp with time zone)','3c66a0917216b543d76ca398c5c8682b88d79d104142602233fed3056faf1e1c','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('settle_play_purchase(uuid,text,text,text,text,timestamp with time zone,text)','06d5ce758786336ca017a4851cf520d53d19022629d9ff6b580c368a8795d821','postgres','{postgres=X/postgres,service_role=X/postgres}'),
 ('settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamp with time zone)','08f04aeffa37a15ac382b7f78d8dfce31e418f79ee64fbb6cbd8ff94415268c5','postgres','{postgres=X/postgres}'),
 ('finish_razorpay_compensation(text,uuid,text)','77a26365a6c5cc5d1ca9c6c8c8e1d842ba70f3278be64eb98c646909c666277e','postgres','{postgres=X/postgres,service_role=X/postgres}'))
select e.signature, p.oid is not null as installed,
 encode(pg_catalog.sha256(pg_catalog.convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex')=e.sha256 as definition_matches,
 pg_get_userbyid(p.proowner)=e.owner as owner_matches,
 coalesce(p.proacl::text,'')=e.acl as acl_matches, p.provolatile, p.prosecdef, p.proconfig
from expected e left join pg_proc p on p.oid=to_regprocedure(e.signature) order by e.signature;
-- Inspect only isolation settings, never arbitrary role settings or secrets.
select d.datname,r.rolname,v.setting from pg_db_role_setting s
left join pg_database d on d.oid=s.setdatabase left join pg_roles r on r.oid=s.setrole
cross join lateral unnest(s.setconfig) v(setting)
where v.setting like '%transaction_isolation=%';
select deadlocks,xact_rollback from pg_stat_database where datname=current_database();
select count(*) as other_active_transactions from pg_stat_activity
 where datname=current_database() and pid<>pg_backend_pid() and xact_start is not null;
select count(*) filter(where not granted) as advisory_waiters, count(*) filter(where granted) as advisory_grants
 from pg_locks where locktype='advisory' and database=(select oid from pg_database where datname=current_database());
commit;
