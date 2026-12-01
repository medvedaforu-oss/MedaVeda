-- Approved PB-03 diagnostic. Counts only; no identifiers, titles, URLs or payloads.
-- Existing predicate semantics: 20261124142010_play_india_price_validation.sql.
-- One request, one read-only transaction, no automatic retry.
BEGIN READ ONLY;
SET LOCAL statement_timeout='15s';
SET LOCAL lock_timeout='1s';
SET LOCAL idle_in_transaction_session_timeout='15s';
WITH predicates AS MATERIALIZED (
 SELECT p.price,
   p.active AS active_product,
   public.play_price_validation(p.price) IS NULL AS price_valid,
   p.course_id IS NOT NULL AS course_present,
   ((p.scope IN ('chapter','subject','year') AND p.product_type='notes')
      OR (p.scope='bundle' AND p.product_type='notes_bundle')) AS scope_type_valid,
   (p.scope<>'bundle' OR cardinality(p.year_ids) BETWEEN 2 AND 3) AS bundle_years_valid,
   x.*,
   (p.scope<>'bundle' OR x.covered_years=cardinality(p.year_ids)) AS bundle_coverage_valid,
   public.play_notes_product_eligible(p) AS existing_helper_eligible
 FROM public.products p
 CROSS JOIN LATERAL (
   SELECT
     coalesce(bool_or(n.active),false) AS matching_active_note,
     coalesce(bool_or(n.active AND NOT n.is_free_preview),false) AS matching_paid_note,
     coalesce(bool_or(n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL),false) AS matching_paid_pdf,
     coalesce(bool_or(n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL AND c.active),false) AS chapter_active,
     coalesce(bool_or(n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL AND c.active AND s.active),false) AS subject_active,
     coalesce(bool_or(n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL AND c.active AND s.active AND y.active),false) AS year_active,
     coalesce(bool_or(n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL AND c.active AND s.active AND y.active
       AND c.course_id=p.course_id),false) AS chapter_course_matches,
     coalesce(bool_or(n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL AND c.active AND s.active AND y.active
       AND c.course_id=p.course_id AND s.course_id=p.course_id),false) AS subject_course_matches,
     coalesce(bool_or(n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL AND c.active AND s.active AND y.active
       AND c.course_id=p.course_id AND s.course_id=p.course_id AND y.course_id=p.course_id),false) AS exact_content_relationship_exists,
     count(DISTINCT c.year_id) FILTER (WHERE n.active AND NOT n.is_free_preview
       AND nullif(btrim(n.pdf_url),'') IS NOT NULL AND c.active AND s.active AND y.active
       AND c.course_id=p.course_id AND s.course_id=p.course_id AND y.course_id=p.course_id
       AND c.year_id=ANY(p.year_ids)) AS covered_years
   FROM public.notes n
   JOIN public.chapters c ON c.id=n.chapter_id
   LEFT JOIN public.subjects s ON s.id=c.subject_id
   LEFT JOIN public.years y ON y.id=s.year_id
   WHERE (p.scope='chapter' AND c.id=p.chapter_id)
      OR (p.scope='subject' AND c.subject_id=p.subject_id)
      OR (p.scope='year' AND c.year_id=p.year_id)
      OR (p.scope='bundle' AND c.year_id=ANY(p.year_ids))
 ) x
 WHERE p.product_type IN ('notes','notes_bundle') AND p.price>0
), decomposed AS (
 SELECT *, active_product AND price_valid AND course_present AND scope_type_valid
   AND bundle_years_valid AND exact_content_relationship_exists
   AND bundle_coverage_valid AS reconstructed_eligible
 FROM predicates
), cohorts AS (
 SELECT 'all_paid_notes' AS cohort,* FROM decomposed
 UNION ALL
 SELECT 'inr5_notes' AS cohort,* FROM decomposed WHERE price=5
)
SELECT transaction_timestamp() AS observed_at,
 current_setting('transaction_read_only') AS transaction_read_only,
 current_setting('statement_timeout') AS statement_timeout,
 current_setting('lock_timeout') AS lock_timeout,
 current_setting('idle_in_transaction_session_timeout') AS idle_timeout,
 cohort, count(*) AS total_products,
 count(*) FILTER (WHERE active_product) AS active_product_count,
 count(*) FILTER (WHERE price_valid) AS existing_price_valid_count,
 count(*) FILTER (WHERE course_present) AS course_present_count,
 count(*) FILTER (WHERE scope_type_valid) AS scope_type_valid_count,
 count(*) FILTER (WHERE bundle_years_valid) AS bundle_year_requirements_pass_count,
 count(*) FILTER (WHERE matching_active_note) AS matching_active_note_count,
 count(*) FILTER (WHERE matching_paid_note) AS matching_active_nonpreview_note_count,
 count(*) FILTER (WHERE matching_paid_pdf) AS matching_active_nonpreview_pdf_count,
 count(*) FILTER (WHERE chapter_active) AS active_chapter_relationship_count,
 count(*) FILTER (WHERE subject_active) AS active_subject_relationship_count,
 count(*) FILTER (WHERE year_active) AS active_year_relationship_count,
 count(*) FILTER (WHERE chapter_course_matches) AS matching_chapter_course_count,
 count(*) FILTER (WHERE subject_course_matches) AS matching_subject_course_count,
 count(*) FILTER (WHERE exact_content_relationship_exists) AS exact_notes_relationship_count,
 count(*) FILTER (WHERE bundle_coverage_valid) AS bundle_coverage_pass_count,
 count(*) FILTER (WHERE active_product AND price_valid AND course_present
   AND scope_type_valid AND bundle_years_valid) AS eligible_before_content_count,
 count(*) FILTER (WHERE reconstructed_eligible) AS reconstructed_eligible_count,
 count(*) FILTER (WHERE existing_helper_eligible) AS final_eligible_product_count,
 count(*) FILTER (WHERE reconstructed_eligible IS DISTINCT FROM existing_helper_eligible)
   AS predicate_reconstruction_mismatch_count
FROM cohorts GROUP BY cohort ORDER BY cohort;
ROLLBACK;
