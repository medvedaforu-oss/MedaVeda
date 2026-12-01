-- Missing admin policy is an outage, never an implicit MFA-off decision.
-- Preserve the explicit boolean switch and normal AAL1/off, AAL2/on behavior.
begin;
set local lock_timeout='5s';
create or replace function public.admin_mfa_required()
returns boolean language plpgsql stable security definer
set search_path=pg_catalog,public,pg_temp as $$
declare required boolean;
begin
  select s.require_mfa into required from public.admin_settings s where s.id=true;
  if not found or required is null then
    raise exception 'Admin security policy unavailable' using errcode='42501';
  end if;
  return required;
end $$;
create or replace function public.am_i_admin()
returns boolean language sql stable security definer
set search_path=pg_catalog,public,pg_temp as $$
  select exists(select 1 from public.admins a where a.id=auth.uid())
    and exists(select 1 from public.admin_settings s where s.id=true
      and (s.require_mfa=false or coalesce(auth.jwt()->>'aal','')='aal2'))
$$;
-- CREATE OR REPLACE retains existing ACLs. The policy reader remains service-only;
-- clients retain the existing boolean admin gate with no policy-value disclosure.
commit;
