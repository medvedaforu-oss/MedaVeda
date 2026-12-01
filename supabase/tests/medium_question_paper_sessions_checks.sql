-- The legacy sessions suite expects a specialized fixture. Exercise it against
-- the FULL current schema without committing its setup or storage receipts.
begin;
do $$ begin assert inet_server_addr() is null and current_database() ~ '^ap_ci_'; end $$;
insert into auth.users(id,email) values
('aaaaaaaa-0000-0000-0000-000000000001','medium-session-admin@example.invalid'),
('aaaaaaaa-0000-0000-0000-000000000002','medium-session-student@example.invalid'),
('aaaaaaaa-0000-0000-0000-000000000003','medium-session-foreign@example.invalid');
insert into public.admins(id,email) values('aaaaaaaa-0000-0000-0000-000000000001','medium-session-admin@example.invalid');
insert into public.subjects(id,title,year_id) values('s','Session fixture','seed_y');
select set_config('app.allow_profile_admin_fields','true',true);
update public.profiles set course_id='bhms',year_id=null where id='aaaaaaaa-0000-0000-0000-000000000003';
select set_config('app.allow_profile_admin_fields','false',true);
update public.admin_settings set require_mfa=true;
\ir question_papers_sessions_checks.sql
reset role;
rollback;
