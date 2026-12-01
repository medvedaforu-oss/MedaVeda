-- APPROVAL REQUEST ONLY. NOT EXECUTED. Not a migration or deployment payload.
-- Target: Supabase xbvenkfmesugrbjuufyw; Google package in.medveda.app only.
-- Reuse Approval A identity/contracts; no backup, broad audit or repeated tests.
--
-- HOSTED: execute this single SELECT transaction once. Output is grouped Notes
-- catalog prices (not sales/customer amounts), matching tier/queue metadata, and
-- the two testing entries. Read-only eligibility/validation helpers only.
-- Caps: 100 distinct non-testing paid Notes prices, 200 matching tiers, 102 sync
-- rows. Extra sentinel rows only flag overflow; overflow stops further inspection.
-- No titles, product/customer IDs, URLs, receipt tokens, lease IDs, raw errors,
-- logs, secrets, financial tables/helpers, claims, retries or worker invocation.
--
-- GOOGLE / CONFIGURATION: after SQL completes and ROLLBACK releases its locks:
-- 1. Trusted operator compares the existing current deployment secret source to
--    backend configuration in memory: package exactly in.medveda.app, service
--    account matches the owner's previously confirmed identity, credential parses,
--    and OAuth scope is https://www.googleapis.com/auth/androidpublisher.
--    Retain pass/fail/unknown only, no values, email, key, assertion or digest.
--    Secret-name evidence alone is insufficient. If actual deployed-value agreement
--    cannot be attested from existing access, mark runtime consistency UNVERIFIED;
--    do not invent a secret-read API, deploy a probe or invoke an existing handler.
--    No credential/configuration/permission changes are authorized.
-- 2. Using that existing service-account source only, one OAuth token exchange:
--    POST https://oauth2.googleapis.com/token
--    grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer; signed assertion with
--    the scope above. Token/assertion remain in memory; no response body logging.
--    This authentication POST is explicitly included; no catalog mutation POST.
-- 3. One GET https://androidpublisher.googleapis.com/androidpublisher/v3/
--    applications/in.medveda.app/oneTimeProducts?pageSize=200
--    Do not follow nextPageToken; if present, stop and report incomplete inventory.
-- 4. At most 100 distinct GETs to the same base plus /{productId}, only existing
--    tier/queue SKUs for required production prices from this SQL. Exclude the
--    testing SKUs. Deduplicate; stop if the set exceeds 100. Do not guess new IDs.
--    Report missing mappings without inventing SKUs. A targeted 404 means missing;
--    it never authorizes creation. List inspection can expose existing unmapped
--    candidates for owner review; it does not assign them or authorize further GETs.
--    Retain only package/productId, BUY-option IDs/state/type/multiQuantityEnabled,
--    IN availability/currency/exact price, regionsVersion and sanitized HTTP outcome.
--    Validate exactly one ACTIVE BUY option, no rent/multi-quantity, AVAILABLE IN,
--    exact INR amount and database SKU/option agreement using the frozen rules.
-- Google bounds: <=102 HTTP calls including OAuth; 15s per call, 180s total,
-- no automatic retry/redirect or pagination. Stop on timeout, 401/403, quota error,
-- unexpected schema/identity/scope; sanitize errors before retaining evidence.
-- OAuth success proves authentication only. Successful catalog GETs prove only
-- those read permissions. Catalog PATCH/create/activation authority is UNVERIFIED.
-- No purchase/receipt/order/void reads, price-conversion call, Console edit,
-- provider write, product activation, database write, scheduler action or build.
-- INR 1/2 entries and INR 4-84,000 policy remain unchanged.

begin read only;
set local lock_timeout = '1s';
set local statement_timeout = '15s';

with
price_inventory as materialized (
  select p.price,
    count(*) as notes_product_count,
    count(*) filter (where p.active) as active_product_count,
    count(*) filter (where public.play_notes_product_eligible(p)) as eligible_product_count,
    public.play_price_validation(p.price) is null as price_policy_supported
  from public.products p
  where p.price > 0 and p.price not in (1, 2)
    and p.product_type in ('notes', 'notes_bundle')
  group by p.price
  order by p.price
  limit 101
),
prices as materialized (
  select * from price_inventory order by price limit 100
),
required_prices as materialized (
  select price from prices where eligible_product_count > 0
),
testing_skus(sku) as (
  values ('notes_1_00_v_066f5677fba745d696d1504b7600f8f7'::text),
         ('notes_2_00_v_d93112f242a94a9b83d5bb2c31ef11a3'::text)
),
tier_inventory as materialized (
  select t.price_inr, t.play_sku, t.purchase_option_id,
    t.currency_code, t.region_code, t.active, t.verified_at,
    coalesce(t.verified_at > now() - interval '24 hours', false) as fresh,
    exists (select 1 from required_prices p where p.price = t.price_inr)
      as required_production_price,
    exists (select 1 from testing_skus k where k.sku = t.play_sku)
      as uses_testing_sku
  from public.play_price_tiers t
  where t.price_inr in (select price from prices) or t.price_inr in (1, 2)
    or t.play_sku in (select sku from testing_skus)
  order by t.price_inr, t.play_sku
  limit 201
),
tiers as (
  select * from tier_inventory order by price_inr, play_sku limit 200
),
sync_rows as (
  select s.price_inr, s.candidate_sku, s.purchase_option_id, s.status,
    s.attempts, s.next_attempt_at, s.last_synced_at, s.updated_at,
    coalesce(s.lease_until > now(), false) as live_lease,
    public.play_price_has_eligible_product(s.price_inr) as has_eligible_product,
    exists (select 1 from required_prices p where p.price = s.price_inr)
      as required_production_price,
    exists (select 1 from testing_skus k where k.sku = s.candidate_sku)
      as uses_testing_sku,
    case when s.last_error is null then 'none'
         when s.last_error ~* '403|permission|access denied' then 'permission'
         when s.last_error ~* '401|unauthenticated|credential' then 'authentication'
         else 'other' end as error_category
  from public.play_price_sync s
  where s.price_inr in (select price from prices) or s.price_inr in (1, 2)
  order by s.price_inr
  limit 102
)
select jsonb_build_object(
  'transaction_read_only', current_setting('transaction_read_only'),
  'captured_at', now(),
  'price_limit_exceeded', (select count(*) > 100 from price_inventory),
  'tier_limit_exceeded', (select count(*) > 200 from tier_inventory),
  'paid_notes_prices', coalesce((select jsonb_agg(to_jsonb(p) order by p.price) from prices p), '[]'::jsonb),
  'required_production_prices', coalesce((select jsonb_agg(price order by price) from required_prices), '[]'::jsonb),
  'tiers', coalesce((select jsonb_agg(to_jsonb(t) order by t.price_inr, t.play_sku) from tiers t), '[]'::jsonb),
  'sync_rows', coalesce((select jsonb_agg(to_jsonb(s) order by s.price_inr) from sync_rows s), '[]'::jsonb)
) as production_catalog_inspection;

rollback;
