begin read only;
with expected(signature,body_hash,definer,allow_service,argument_names,result_type) as (values ('public.create_play_order(uuid,text)','d67e04a5d3b2409c2b4406c30fbdb6e821ea1ee218e8bc42b2adb833eb34cc45',true,true,array['p_user_id','p_product_id']::text[],'jsonb'),('public.create_play_order(uuid,text,text)','600bb34296d1908290a90a8b6bde424446644bbf17da3ffb77dbf7c896efc1bc',true,true,array['p_user_id','p_product_id','p_order_lane']::text[],'jsonb'),('public.settle_play_purchase(uuid,text,text,text,text,timestamptz)','d67e04a5d3b2409c2b4406c30fbdb6e821ea1ee218e8bc42b2adb833eb34cc45',true,true,array['p_user_id','p_order_id','p_product_id','p_play_sku','p_purchase_token','p_paid_at']::text[],'jsonb'),('public.settle_play_purchase(uuid,text,text,text,text,timestamptz,text)','cc82fa165384492604b3c6d9cc057c9a196d60beb2a6d313079adafdff342f72',true,true,array['p_user_id','p_order_id','p_product_id','p_play_sku','p_purchase_token','p_paid_at','p_order_lane']::text[],'jsonb'),('public.settle_play_purchase_lane_internal(uuid,text,text,text,text,timestamptz)','73b38c14ea0cea6e8f9d6d6b251ae07a1089a713fd5ed8b6088d2a2aec15ebbe',true,false,array['p_user_id','p_order_id','p_product_id','p_play_sku','p_purchase_token','p_paid_at']::text[],'jsonb'),('public.orders_play_lane_guard()','d0bea04f67bb903ab32420e75e709f33b7bf3d669362b6f515a3cef5ecfb52cb',false,false,array[]::text[],'trigger')),
checks as (
 select p.oid,p.proowner,p.prosrc,p.prosecdef,p.proconfig,p.proargnames,p.prorettype,p.proretset,p.prokind,e.* from expected e
 left join pg_proc p on p.oid=to_regprocedure(e.signature)
), columns_expected(table_name,column_name) as (values ('orders','amount'),('orders','external_choice_bound_order_id'),('orders','external_transaction_token'),('orders','id'),('orders','play_consumption_status'),('orders','play_last_attempt_at'),('orders','play_last_checked_at'),('orders','play_order_lane'),('orders','play_purchase_option_id'),('orders','play_sku'),('orders','product_id'),('orders','provider'),('orders','purchase_token'),('orders','status'),('orders','user_id'),('play_price_sync','status'),('play_recovery_metrics','backlog_count'),('play_recovery_metrics','cursor_failures'),('play_recovery_metrics','cursor_lag_seconds'),('play_recovery_metrics','oldest_job_at'),('play_recovery_metrics','parked_count'),('play_void_tokens','purchase_token'),('products','active'),('products','price'),('products','product_type'),('products','scope'),('products','title'),('purchase_settings','new_orders_enabled'),('question_papers','id'),('question_papers','object_path'))
select jsonb_build_object(
 'local_socket',inet_server_addr() is null,
 'superuser',(select rolsuper from pg_roles where rolname=current_user),
 'contracts',coalesce((select bool_and(oid is not null and
   encode(sha256(convert_to(prosrc,'UTF8')),'hex')=body_hash and prosecdef=definer and
   coalesce(proargnames,array[]::text[])=argument_names and
   prorettype=to_regtype(result_type) and not proretset and prokind='f' and
   exists(select 1 from unnest(proconfig) setting where
     regexp_replace(setting,'[[:space:]]','','g')='search_path=pg_catalog,public,pg_temp') and
   not has_function_privilege('anon',oid,'EXECUTE') and
   not has_function_privilege('authenticated',oid,'EXECUTE') and
   has_function_privilege('service_role',oid,'EXECUTE')=allow_service) from checks),false),
 'same_owner',(select count(distinct proowner)=1 from checks),
 'columns',not exists(select 1 from columns_expected e where not exists(
   select 1 from information_schema.columns c where c.table_schema='public'
     and c.table_name=e.table_name and c.column_name=e.column_name)),
 'lane_guard',exists(select 1 from pg_trigger t where t.tgrelid='public.orders'::regclass
   and t.tgname='orders_play_lane_guard' and t.tgenabled='O' and not t.tgisinternal
   and t.tgfoid='public.orders_play_lane_guard()'::regprocedure),
 'lane_constraint',exists(select 1 from pg_constraint c where c.conrelid='public.orders'::regclass
   and c.conname='orders_play_order_lane_check' and c.contype='c' and c.convalidated),
 'fixture',exists(select 1 from public.products where id='seed_product'));
rollback;
