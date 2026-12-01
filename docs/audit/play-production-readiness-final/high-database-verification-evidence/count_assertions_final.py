"""Evidence-only successful ASSERT execution counters in rollback fixtures.
Original suites must also pass unmodified. Copies keep every original ASSERT.
"""
import re,json,hashlib
from pathlib import Path
ROOT=Path('/home/ganeshp8545/AyurPulse')
OUT=Path(__file__).parent/'evidence/counted-inputs-final';OUT.mkdir(exist_ok=True)
# Skip literals/comments; insert a counter only after the assertion succeeds.
tokens=re.compile(r"--[^\n]*|/\*.*?\*/|'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|\bassert\b|;",re.S|re.I)
counts={}
def instrument(body):
 pending=False;last=0;parts=[]
 for token in tokens.finditer(body):
  word=token.group()
  if word.lower()=='assert': pending=True
  elif word==';' and pending:
   parts.append(body[last:token.end()]);parts.append(' perform pg_temp.phase2_assertion_passed();');last=token.end();pending=False
 assert not pending
 return ''.join(parts)+body[last:]
names=['play_order_lane_checks','play_test_financial_isolation_checks','play_duplicate_settlement_checks','play_entitlement_snapshot_checks','play_terminal_recovery_checks','play_payment_pg_checks','private_purchase_history_checks']
for name in names:
 source=(ROOT/'supabase/tests'/(name+'.sql')).read_text()
 modified=re.sub(r'\$\$(.*?)\$\$',lambda m:'$$'+instrument(m[1])+'$$',source,flags=re.S)
 counts[name]={'original_sha256':hashlib.sha256(source.encode()).hexdigest(),'instrumented_sites':modified.count('perform pg_temp.phase2_assertion_passed();')}
 modified=re.sub(r'(?im)^rollback;',"select 'EXECUTED_ASSERTIONS='||n from pg_temp.phase2_assertions;\nrollback;",modified)
 prefix="""set plpgsql.check_asserts=on;
create temporary table phase2_assertions(n integer);
insert into phase2_assertions values(0);
create function pg_temp.phase2_assertion_passed() returns void language sql security definer set search_path=pg_temp as $count$
 update pg_temp.phase2_assertions set n=n+1;
$count$;
"""
 (OUT/(name+'.sql')).write_text(prefix+modified)
(OUT/'instrumentation.json').write_text(json.dumps(counts,indent=2))
print(json.dumps(counts,indent=2))
