-- PREPARATION ONLY. Separate explicit remaining-Play approval required.
-- Exact original migration body; function definitions are not rewritten.
-- STOP on mismatch/error. No retry or automatic rollback after a committed change.
begin;
set local lock_timeout='5s';
set local statement_timeout='30s';
set local idle_in_transaction_session_timeout='15s';
select pg_advisory_xact_lock(2711261900);
lock table supabase_migrations.schema_migrations in share row exclusive mode;
do $guard$ begin
  assert not exists(select 1 from supabase_migrations.schema_migrations where version='20261126190200'), 'STOP: version already installed; reconcile without reapplying';
  assert (select count(*)=96 from supabase_migrations.schema_migrations), 'Migration baseline drift';
  assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='2622a4f4c2860540f77efee20319625fa08f5effc2f4c489fae53a00a20348dd' from supabase_migrations.schema_migrations where version='20261126190000'), 'Shared ledger prerequisite mismatch';
  assert (select encode(sha256(convert_to(prosrc,'UTF8')),'hex')='5a82058becc37d0e9e5cd58f80621150494c93ea010983d606594bae1edb1a78' from pg_proc where oid='public.get_my_purchase_history(text)'::regprocedure), 'Shared RPC prerequisite mismatch';
  assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='0c9f260afba452eb674c6a39b00ab105a6ec4ebfee5b69cd30f43fa5259476ab' from supabase_migrations.schema_migrations where version='20261127130000'), 'Shared ledger prerequisite mismatch';
  assert (select encode(sha256(convert_to(prosrc,'UTF8')),'hex')='4ff90577214438c01c3a902a69e17ef9c8fda637c702d50e6101408c018884f6' from pg_proc where oid='public.get_my_purchase_destinations(text)'::regprocedure), 'Shared RPC prerequisite mismatch';
end $guard$;
-- Google tokens are opaque and may reach the API's accepted 4096 characters.
-- Fixed-size digest keys retain uniqueness without PostgreSQL's btree tuple cap.
-- No tokens or financial records are rewritten or deleted.
drop index public.orders_play_purchase_token_unique;
create unique index orders_play_purchase_token_unique
  on public.orders(extensions.digest(purchase_token,'sha256')) where purchase_token is not null;
drop index public.payments_play_purchase_token_unique;
create unique index payments_play_purchase_token_unique
  on public.payments(extensions.digest(purchase_token,'sha256')) where purchase_token is not null;
-- Keep efficient equality lookups for receipt recovery despite digest uniqueness.
create index orders_play_token_lookup on public.orders using hash(purchase_token);
create index payments_play_token_lookup on public.payments using hash(purchase_token);
alter table public.play_void_tokens add column token_sha256 bytea
  generated always as (extensions.digest(purchase_token,'sha256')) stored;
alter table public.play_void_tokens drop constraint play_void_tokens_pkey;
alter table public.play_void_tokens add primary key(token_sha256);
create index play_void_token_lookup on public.play_void_tokens using hash(purchase_token);

insert into supabase_migrations.schema_migrations(version,name,statements)
values('20261126190200','play_token_digest_indexes',array[$original$-- Google tokens are opaque and may reach the API's accepted 4096 characters.
-- Fixed-size digest keys retain uniqueness without PostgreSQL's btree tuple cap.
-- No tokens or financial records are rewritten or deleted.
begin;
drop index public.orders_play_purchase_token_unique;
create unique index orders_play_purchase_token_unique
  on public.orders(extensions.digest(purchase_token,'sha256')) where purchase_token is not null;
drop index public.payments_play_purchase_token_unique;
create unique index payments_play_purchase_token_unique
  on public.payments(extensions.digest(purchase_token,'sha256')) where purchase_token is not null;
-- Keep efficient equality lookups for receipt recovery despite digest uniqueness.
create index orders_play_token_lookup on public.orders using hash(purchase_token);
create index payments_play_token_lookup on public.payments using hash(purchase_token);
alter table public.play_void_tokens add column token_sha256 bytea
  generated always as (extensions.digest(purchase_token,'sha256')) stored;
alter table public.play_void_tokens drop constraint play_void_tokens_pkey;
alter table public.play_void_tokens add primary key(token_sha256);
create index play_void_token_lookup on public.play_void_tokens using hash(purchase_token);
commit;
$original$]::text[]);
do $verify$ begin
  assert (select cardinality(statements)=1 and encode(sha256(convert_to(statements[1],'UTF8')),'hex')='0c5b045228e1cc4cb57c68aeb5667b5e16db580da459bd64fba9b9cedc3d5aa5' from supabase_migrations.schema_migrations where version='20261126190200'), 'Ledger source mismatch';
end $verify$;
commit;
