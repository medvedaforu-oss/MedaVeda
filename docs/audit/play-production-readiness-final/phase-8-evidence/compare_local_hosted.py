from pathlib import Path
from hosted_readonly import OUT,save,utc
import hashlib,json,re,collections,sqlparse

ROOT=Path.cwd();BASE=OUT.parent
def load(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def norm(s):return s.replace('timestamp with time zone','timestamptz').removeprefix('public.')
manifest=load(BASE/'play-remediation-manifest.json')
phase7=load(BASE/'phase-7-evidence/candidate-source-manifest.json')
replay=load(BASE/'phase-7-evidence/replay-permitted/migrations.json')
prior=load(BASE/'post-remediation-evidence/database-catalog.json')
host=load(OUT/'hosted-functions.json');hmap={norm(x['signature']):x for x in host}
ledger=load(OUT/'hosted-ledger.json');lmap={x['version']:x for x in ledger}
rows=[]
for p in sorted(Path('supabase/migrations').glob('*.sql')):
    path=str(p);version=p.name.split('_')[0];entry=lmap.get(version);actual=sha(p)
    text=p.read_text();splits=sqlparse.split(text)
    candidates={'raw_lf':text,'trimmed':text.strip(),'rstrip':text.rstrip(),'without_terminal_semicolon':text.strip().rstrip(';')}
    for sep in ['\n',';\n','\n\n','']:
        candidates['split:'+repr(sep)]=sep.join(splits)
        candidates['split_no_terminal_semicolon:'+repr(sep)]=sep.join(x.rstrip(';') for x in splits)
    serialized=next((k for k,v in candidates.items() if entry and hashlib.md5(v.encode()).hexdigest()==entry['statements_md5']),None)
    rows.append({'file':path,'version':version,'sha256':actual,
      'phase7_source_matches':actual==phase7['files'].get(path),
      'phase7_replay_matches':any(x['file']==path and x['sha256']==actual and x['exit']==0 for x in replay),
      'release_contract_matches':actual==manifest['input_sha256'].get(path),
      'hosted_ledger':entry,'statement_serialization_match':serialized,
      'classification':'Ledger present, implementation verification unavailable' if entry else 'Missing',
      'reason':'Ledger payload checksum comparison is supplementary; complete migration effects are not proven by ledger presence. See object-level comparison.' if entry else 'Version absent in current hosted ledger; expected added or replaced objects also inspected.'})
save('migration-parity-matrix.json',{'observed_at_utc':utc(),'rows':rows,
 'classification_counts':dict(collections.Counter(x['classification'] for x in rows)),
 'hosted_only':[x for x in ledger if x['version'] not in {r['version'] for r in rows}],
 'statement_serialization_matches':sum(x['statement_serialization_match'] is not None for x in rows),
 'warning':'No ledger repair or replay authorization. Missing superseding migrations explain expected current-definition differences; they do not prove older migration tampering.'})
funcs=[]
for f in prior['functions']:
    h=hmap.get(norm(f['signature']));fields={}
    if h:
        for key in ['owner','definer','anon','authenticated','service','acl','settings']:
            if f.get(key)!=h.get(key):fields[key]={'local':f.get(key),'hosted':h.get(key)}
        body_same=f['definition'].replace('\r\n','\n')==h['definition'].replace('\r\n','\n')
        exact_same=hashlib.sha256(f['definition'].encode()).hexdigest()==h['definition_sha256']
        status='MATCH' if body_same and not fields else 'DRIFT'
    else:body_same=False;exact_same=False;status='MISSING'
    funcs.append({'signature':f['signature'],'status':status,'exact_definition_bytes_match':exact_same,
                  'definition_matches_after_crlf_normalization':body_same,'metadata_differences':fields,
                  'local_definition_sha256':hashlib.sha256(f['definition'].encode()).hexdigest(),
                  'hosted_definition_sha256':h.get('definition_sha256') if h else None})
tables=[];ht={x['name']:x for x in load(OUT/'hosted-relations.json') if x['schema']=='public'}
for t in prior['tables']:
    h=ht.get(t['table']);delta={}
    if h:
        for key in ['kind','rls','force_rls','acl']:
            if t.get(key)!=h.get(key):delta[key]={'local':t.get(key),'hosted':h.get(key)}
    tables.append({'table':t['table'],'status':'MISSING' if not h else 'DRIFT' if delta else 'MATCH','differences':delta})
hi={x['name']:x for x in load(OUT/'hosted-indexes.json') if x['schema']=='public'}
indexes=[]
for x in prior['indexes']:
    h=hi.get(x['indexname']);same=bool(h and x['indexdef']==h['definition'])
    indexes.append({'index':x['indexname'],'table':x['tablename'],'status':'MATCH' if same else 'DRIFT' if h else 'MISSING',
                    'local_definition':x['indexdef'],'hosted':h})
hp={(x['schemaname'],x['tablename'],x['policyname']):x for x in load(OUT/'hosted-policies.json')}
policies=[]
for x in prior['policies']:
    h=hp.get((x['schemaname'],x['tablename'],x['policyname']))
    policies.append({'schema':x['schemaname'],'table':x['tablename'],'policy':x['policyname'],
                     'status':'MATCH' if x==h else 'MISSING' if h is None else 'DRIFT','local':x,'hosted':h})
save('schema-rpc-parity-matrix.json',{'baseline':'Retained local PostgreSQL catalog from Phase 5. All 103 backing migration hashes match Phase 7 and current inputs; Phases 6/7 changed no backend schema. Not a new local replay.',
 'baseline_sha256':sha(BASE/'post-remediation-evidence/database-catalog.json'),
 'functions':funcs,'tables':tables,'indexes':indexes,'policies':policies,
 'counts':{k:dict(collections.Counter(x['status'] for x in val)) for k,val in [('functions',funcs),('tables',tables),('indexes',indexes),('policies',policies)]},
 'limits':'Prior catalog lacks full column/default/constraint/trigger dumps. Hosted full metadata is captured; critical objects are compared directly to hashed migrations and Phase 7 preflight. Full equality of every unrelated column/constraint/trigger is NOT VERIFIED.'})
old=load('docs/audit/billing-remediation-20261126/mobile-source-manifest.json')
clientrows=[{'path':p,'artifact_source_sha256':v,'current_sha256':sha(p) if Path(p).is_file() else None,
             'status':'MATCH' if Path(p).is_file() and sha(p)==v else 'DRIFT' if Path(p).is_file() else 'MISSING'} for p,v in old['files'].items()]
save('supported-client-source-comparison.json',{'artifact_version_code':old['remote_version_code'],'version':old['version'],
 'associated_source_manifest_sha256':sha('docs/audit/billing-remediation-20261126/mobile-source-manifest.json'),
 'counts':dict(collections.Counter(x['status'] for x in clientrows)),'files':clientrows,
 'runtime_new_files':[str(p) for p in Path('mobile-app/src').rglob('*') if p.is_file() and str(p) not in old['files']],
 'limit':'Association and source-level analysis only; no installed-client or decompiled-byte acceptance.'})
reviews=['POST-REMEDIATION-FULL-PROJECT-AUDIT.txt','POST-AUDIT-SCOPED-REMEDIATION-REPORT.txt','PHASE-7-INDEPENDENT-TARGETED-VERIFICATION.txt','play-remediation-manifest.json',
 'phase-7-evidence/candidate-source-manifest.json','phase-7-evidence/database-summary.json','phase-7-evidence/regression-summary.json','phase-7-evidence/replay-permitted/migrations.json',
 'phase-7-evidence/aab-source-comparison.json','phase-7-evidence/integrated-permitted/prepared-sql/preflight.sql','post-remediation-evidence/database-catalog.json']
save('reviewed-evidence-hashes.json',{str(BASE/p):sha(BASE/p) for p in reviews})
print(json.dumps({'migrations':len(rows),'missing':sum(x['classification']=='Missing' for x in rows),
                  'functions':dict(collections.Counter(x['status'] for x in funcs)),
                  'tables':dict(collections.Counter(x['status'] for x in tables)),
                  'indexes':dict(collections.Counter(x['status'] for x in indexes)),
                  'policies':dict(collections.Counter(x['status'] for x in policies))},indent=2))
