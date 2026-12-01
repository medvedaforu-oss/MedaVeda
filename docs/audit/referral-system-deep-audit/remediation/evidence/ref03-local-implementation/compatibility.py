import pathlib,json,subprocess,os,uuid,concurrent.futures,re
root=pathlib.Path('/home/ganeshp8545/AyurPulse');out=root/'docs/audit/referral-system-deep-audit/remediation/evidence/ref03-local-implementation/compatibility';meta=json.loads((out/'instance.json').read_text());assert meta['prepared'] and meta['identity']['listen']=='' and meta['identity']['addr'] is None
env=meta['environment'];base=env['PGDATABASE'];p=['psql','-XqAtw','-v','ON_ERROR_STOP=1'];
def sql(q,db='postgres'):
 r=subprocess.run(p+['-d',db],input=q,env=env,cwd=root,text=True,capture_output=True,timeout=240);assert r.returncode==0,r.stderr[-1200:];return r.stdout
suites=['private_purchase_history_checks','medium_purchase_destinations_checks','medium_financial_retention_checks','medium_admin_policy_checks','medium_security_privacy_checks','medium_question_paper_sessions_checks']
commands=[(n,['psql','-XqAtw','-v','ON_ERROR_STOP=1','-f',str(root/'supabase/tests'/(n+'.sql'))]) for n in suites]

def run(item):
 n,cmd=item;db='ap_ci_referral_'+uuid.uuid4().hex[:10];record={'scenario_id':n,'command':cmd,'database':db}
 try:
  sql('create database '+db+' template '+base+';')
  e=dict(env,PGDATABASE=db,TEMPLATE_DB=db)
  r=subprocess.run(cmd,cwd=root,env=e,text=True,capture_output=True,timeout=900);log=out/(n+'.log');log.write_text(r.stdout+r.stderr)
  summary=re.search(r'(\d+) FAIL,\s*(\d+) PASS',r.stdout)
  record.update(exit=r.returncode,log=str(log.relative_to(root)),result='PASS' if r.returncode==0 and not re.search(r'(?<![A-Za-z])FAIL(?![,A-Za-z])|ERROR:',r.stdout+r.stderr) else 'FAIL',summary=summary.group(0) if summary else None,pass_lines=[l for l in (r.stdout+r.stderr).splitlines() if re.match(r'(NOTICE:  )?PASS',l)])
  if summary:record.update(assertions_pass=int(summary[2]),assertions_fail=int(summary[1]),result='PASS' if r.returncode==0 and int(summary[1])==0 and not re.search(r'ERROR:',r.stdout+r.stderr) else 'FAIL')
 except Exception as e:record.update(result='BLOCKED',error=str(e)[-1500:])
 finally:sql('drop database if exists '+db+' with(force);')
 return record
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
 records=[]
 for r in ex.map(run,commands):
  records.append(r);(out/'results.json').write_text(json.dumps(records,indent=2)+'\n');print(r['result'],r['scenario_id'],r.get('summary') or '',flush=True)
print('COMMANDS',len(records),'PASS',sum(x['result']=='PASS' for x in records),'FAIL',sum(x['result']=='FAIL' for x in records),'BLOCKED',sum(x['result']=='BLOCKED' for x in records))
