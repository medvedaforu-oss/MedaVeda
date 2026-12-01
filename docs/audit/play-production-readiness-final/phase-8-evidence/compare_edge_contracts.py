from pathlib import Path
from hosted_readonly import OUT,save,utc
import hashlib,json,re,collections

base=OUT.parent;manifest=json.loads((base/'play-remediation-manifest.json').read_text())
inventory=json.loads((OUT/'edge-inventory.json').read_text());deployed={x['slug']:x for x in inventory}
matrix=[]
for name,expected in manifest['functions'].items():
    options=[OUT/('deployed-source-'+name+s+'.json') for s in ['-normalized','-full','-extracted']]
    file=next((p for p in options if p.exists() and json.loads(p.read_text()).get('first_party_sources')),None)
    source=json.loads(file.read_text()) if file else None
    modules={};details=[]
    if source:
        for module in source['first_party_sources']:
            candidates=module.get('original_source_candidates') or []
            hashes=module.get('original_source_sha256')
            original_hash=hashes[0] if hashes and len(hashes)==1 else hashlib.sha256(candidates[0].encode()).hexdigest() if len(candidates)==1 and candidates[0] is not None and '[REDACTED]' not in candidates[0] else None
            modules[module['local_path']]=original_hash
            details.append({'path':module['local_path'],'original_sha256':original_hash,'compiled_sha256':module['sha256'],
                            'sourcemap_sha256':module['sourcemap_sha256'],'local_sha256':module.get('local_raw_sha256'),
                            'original_hash_limit':None if original_hash else 'Original content was redacted before raw-source hashing in initial extractor; compiled hash remains available. No hash match is claimed.'})
    comparisons=[]
    for path,wanted in expected['source_sha256'].items():
        got=modules.get(path)
        comparisons.append({'path':path,'expected_sha256':wanted,'hosted_original_sha256':got,
          'status':'MISSING_MODULE' if path not in modules else 'NOT VERIFIED' if got is None else 'MATCH' if got==wanted else 'DRIFT'})
    extra=sorted(set(modules)-set(expected['source_sha256']))
    meta=deployed.get(name);jwt_match=bool(meta and meta.get('verify_jwt')==expected['verify_jwt'])
    drift=any(x['status'] in ['DRIFT','MISSING_MODULE'] for x in comparisons) or bool(extra) or not jwt_match
    env=set()
    for path in expected['source_sha256']:
        text=Path(path).read_text()
        env.update(re.findall(r'(?:Deno\.env\.get|\benv|requireEnv|optionalEnv)\(\s*[\'\"]([A-Z0-9_]+)',text))
    matrix.append({'function':name,'status':'DRIFT' if drift else 'MATCH' if all(x['status']=='MATCH' for x in comparisons) else 'NOT VERIFIED',
        'hosted_metadata':meta,'expected_verify_jwt':expected['verify_jwt'],'jwt_flag_matches':jwt_match,
        'local_bundle_sha256':expected['bundle_sha256'],'hosted_archive_sha256':source.get('archive_sha256') if source else None,
        'complete_parsed_archive':bool(source and source.get('trailing_bytes')==0),
        'first_party_original_sources':details,'module_comparisons':comparisons,'extra_first_party_modules':extra,
        'expected_environment_variable_names':sorted(env),'rpc_calls':expected['rpc_calls'],
        'source_evidence':str(file) if file else None,
        'limit':'Archive SHA is a hash of the downloaded deployed archive, not directly comparable to the local path/hash-map bundle SHA. Embedded ESZIP checksums are disabled; no signed build provenance is inferred.'})
localnames={p.parent.name for p in Path('supabase/functions').glob('*/index.ts')}
save('edge-function-parity-matrix.json',{'captured_at_utc':utc(),'functions':matrix,
 'all_hosted':inventory,'deployed_only':sorted(set(deployed)-localnames),'local_only':sorted(localnames-set(deployed)),
 'counts':dict(collections.Counter(x['status'] for x in matrix)),
 'other_source_inspected':['upload-note-pdf','diagnose-play-service-account','diagnose-play-pricing','diagnose-play-matrix'],
 'uninspected_other_source':sorted(set(deployed)-set(manifest['functions'])-{'upload-note-pdf','diagnose-play-service-account','diagnose-play-pricing','diagnose-play-matrix'})})

hosted=json.loads((OUT/'hosted-functions.json').read_text())
normalize=lambda s:s.replace('timestamp with time zone','timestamptz').removeprefix('public.')
by_signature={normalize(f['signature']):f for f in hosted};rpc=[]
callers=[(name,f['rpc_calls']) for name,f in manifest['functions'].items()]+[(f['source'],f['rpc_calls']) for f in manifest['clients']]
for caller,calls in callers:
    for call in calls:
        e=call['definition'];h=by_signature.get(normalize(e['signature']))
        rpc.append({'caller':caller,'source':call.get('source',caller),'rpc':call['rpc'],
          'expected_signature':e['signature'],'expected_parameters':e['parameters'],'call_argument_names':call['arguments'],
          'status':'MISSING' if not h else 'MATCH' if e['body_sha256']==h['body_sha256'] else 'BODY DRIFT',
          'expected_body_sha256':e['body_sha256'],'hosted':{k:v for k,v in h.items() if k!='definition'} if h else None})
save('caller-rpc-contract-matrix.json',{'rows':rpc,'legacy_contracts':manifest['database_contracts'],
 'limits':'Catalog comparisons only. No RPC was called. Return/owner/EXECUTE/search_path evidence is attached per installed function.'})
print(json.dumps({'edge_counts':dict(collections.Counter(x['status'] for x in matrix)),
 'module_counts':{x['function']:dict(collections.Counter(y['status'] for y in x['module_comparisons'])) for x in matrix},
 'rpc_call_contract_counts':dict(collections.Counter(x['status'] for x in rpc))},indent=2))
