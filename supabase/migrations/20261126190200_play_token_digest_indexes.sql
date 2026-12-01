-- Google tokens are opaque and may reach the API's accepted 4096 characters.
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
