-- Owner-scoped navigation metadata only. Signed Notes access remains independently
-- authorized by get-note-url; no history row or route parameter grants content.
begin;
set local lock_timeout='5s';
create or replace function public.get_my_purchase_destinations(p_history_id text)
returns jsonb language plpgsql stable security definer
set search_path=pg_catalog,public,pg_temp as $$
declare p public.purchases%rowtype; result jsonb;
begin
  if auth.uid() is null or p_history_id is null or length(p_history_id)>256 then
    raise exception 'Purchase unavailable' using errcode='42501';
  end if;
  select x.* into p from public.purchases x
  left join public.orders o on o.id=x.order_id
  where x.user_id=auth.uid() and x.status='success'
    and (x.id=p_history_id or ('order:'||x.order_id)=p_history_id)
    and (o.id is null or (o.user_id=auth.uid() and o.status='paid'))
  order by x.id limit 1;
  if not found then raise exception 'Verified purchase unavailable' using errcode='42501'; end if;
  -- Do not send students into a different course using stale route state.
  if not exists(select 1 from public.profiles u where u.id=auth.uid() and u.course_id=p.course_id) then
    raise exception 'Select the purchased course in Profile, then retry';
  end if;
  if p.scope='chapter' then
    select jsonb_build_array(jsonb_build_object('label',c.title,'route','ChapterDetails','params',
      jsonb_build_object('chapterId',c.id,'chapterTitle',c.title,'subjectId',s.id,'subjectTitle',s.title,'yearId',y.id,'yearTitle',y.title))) into result
    from public.chapters c join public.subjects s on s.id=c.subject_id join public.years y on y.id=s.year_id
    where c.id=p.chapter_id and c.active and s.active and y.active and c.course_id=p.course_id and y.course_id=p.course_id;
  elsif p.scope='subject' then
    select jsonb_build_array(jsonb_build_object('label',s.title,'route','Chapters','params',
      jsonb_build_object('subjectId',s.id,'subjectTitle',s.title,'yearId',y.id,'yearTitle',y.title,'mode','notes'))) into result
    from public.subjects s join public.years y on y.id=s.year_id
    where s.id=p.subject_id and s.active and y.active and y.course_id=p.course_id;
  elsif p.scope in ('year','bundle') then
    select jsonb_agg(jsonb_build_object('label',y.title,'route','Subjects','params',
      jsonb_build_object('yearId',y.id,'yearTitle',y.title,'mode','notes')) order by y."order",y.id) into result
    from public.years y where y.active and y.course_id=p.course_id and
      ((p.scope='year' and y.id=p.year_id) or (p.scope='bundle' and y.id=any(p.year_ids)));
  end if;
  if result is null then raise exception 'Purchased content is unavailable. Contact support with your order ID'; end if;
  return result;
end $$;
revoke all on function public.get_my_purchase_destinations(text) from public,anon;
grant execute on function public.get_my_purchase_destinations(text) to authenticated;
commit;
