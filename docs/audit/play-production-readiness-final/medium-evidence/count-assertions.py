"""Evidence-only counters; original tests also run unchanged. No ASSERT removed."""
import re,json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).parent/(sys.argv[1] if len(sys.argv)>1 else 'counted-inputs');OUT.mkdir(exist_ok=False)
tokens=re.compile(r"--[^\n]*|/\*.*?\*/|'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|\bassert\b|;",re.S|re.I)
def instrument(body):
 pending=False;last=0;parts=[]
 for token in tokens.finditer(body):
  word=token.group()
  if word.lower()=='assert':pending=True
  elif word==';' and pending:
   parts.append(body[last:token.end()]);parts.append(' perform pg_temp.medium_assertion_passed();');last=token.end();pending=False
 assert not pending
 return ''.join(parts)+body[last:]
names=['play_order_lane_checks','play_test_financial_isolation_checks','play_duplicate_settlement_checks','play_entitlement_snapshot_checks','play_terminal_recovery_checks','play_payment_pg_checks','private_purchase_history_checks','medium_security_privacy_checks','medium_purchase_destinations_checks','medium_financial_retention_checks','medium_admin_policy_checks']
counts={}
for name in names:
 source=(ROOT/'supabase/tests'/(name+'.sql')).read_text()
 modified=re.sub(r'\$\$(.*?)\$\$',lambda m:'$$'+instrument(m[1])+'$$',source,flags=re.S)
 counts[name]={'original_sha256':hashlib.sha256(source.encode()).hexdigest(),'instrumented_sites':modified.count('perform pg_temp.medium_assertion_passed();')}
 modified=re.sub(r'(?im)^rollback;',"select 'EXECUTED_ASSERTIONS='||n from pg_temp.medium_assertions;\nrollback;",modified)
 prefix="""set plpgsql.check_asserts=on;
create temporary table medium_assertions(n integer);
insert into medium_assertions values(0);
create function pg_temp.medium_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.medium_assertions set n=n+1;
$count$;
"""
 (OUT/(name+'.sql')).write_text(prefix+modified)
(OUT/'instrumentation.json').write_text(json.dumps(counts,indent=2)+'\n')
print('Prepared',len(names),'counted copies; no SQL executed')
