from pathlib import Path
import json, hashlib, re

BASE = Path('docs/audit/play-production-readiness-final')
evidence = BASE/'day-3-evidence'
data = json.loads(Path('/tmp/medveda-approval-a-results.json').read_text())
records = data['records']
manifest = json.loads((evidence/'deployment-approval-manifest.json').read_text())
inputs = json.loads((evidence/'play-release-inputs.json').read_text())
edges = json.loads(Path('/tmp/medveda-approval-a-edge.json').read_text())
sha = lambda b: hashlib.sha256(b).hexdigest()
norm = lambda s: s.removeprefix('public.').replace('timestamp with time zone', 'timestamptz')
ledger = records[2]['rows']
oldledger = json.loads((BASE/'phase-8-evidence/hosted-ledger.json').read_text())
result = {'ledger': {'count': len(ledger), 'matches_retained_94_versions_and_md5':
    len(ledger)==len(oldledger) and all({k:r[k] for k in o}==o for r,o in zip(ledger,oldledger)),
    'latest_version': max(r['version'] for r in ledger)}}
versions = {r['version'] for r in ledger}
result['ledger']['selected_versions_absent'] = all(m['file'].split('_')[0] not in versions for m in manifest['migration_order'])
result['ledger']['excluded_versions_absent'] = all(m.split('_')[0] not in versions for m in manifest['excluded_migrations'])
result['migration_payloads'] = [{**m, 'current_sha256': sha((Path('supabase/migrations')/m['file']).read_bytes())} for m in manifest['migration_order']]
for m in result['migration_payloads']: assert m['sha256']==m['current_sha256']
hosted = {norm(r['signature']):r for r in records[3]['rows']}
expected = {}
for function in inputs['edge_functions'].values():
    for call in function['rpc_calls']: expected[norm(call['definition']['signature'])] = call['definition']
for client in inputs['clients']:
    for call in client['rpc_calls']: expected[norm(call['definition']['signature'])] = call['definition']
result['rpc_comparison'] = []
for sig, d in sorted(expected.items()):
    h = hosted.get(sig)
    result['rpc_comparison'].append({'signature': sig, 'present': bool(h and h['present']),
        'expected_body_sha256': d['body_sha256'], 'hosted_body_sha256': h.get('body_sha256') if h else None,
        'body_matches': bool(h and h['body_sha256']==d['body_sha256']),
        'named_inputs_match': bool(h and h['present'] and (h['proargnames'] or [])[:len(d['parameters'])]==[p['name'] for p in d['parameters']]),
        'anon_execute':h.get('anon_execute') if h else None,
        'authenticated_execute':h.get('authenticated_execute') if h else None,
        'service_execute':h.get('service_execute') if h else None})
oldfunctions = json.loads((BASE/'phase-8-evidence/hosted-functions.json').read_text())
preservation = []
for fresh in records[11]['rows']:
    old = [r for r in oldfunctions if r['name']==fresh['proname']]
    matches = [r for r in old if r['body_sha256']==fresh['body_sha256']
        and r['anon']==fresh['anon_execute'] and r['authenticated']==fresh['authenticated_execute']
        and r['service']==fresh['service_execute']
        and [s for s in (r['settings'] or []) if s.startswith('search_path=')]==fresh['search_path']]
    preservation.append({**fresh, 'retained_fingerprint_match':len(matches)==1})
result['preservation_fingerprints'] = preservation
result['edge_comparison'] = {}
for slug, edge in edges.items():
    paths = {'supabase/'+f['name']:sha(f['content'].encode()) for f in edge['files'] if f['name'].startswith('functions/')}
    summary = {k:edge.get(k) for k in ['slug','version','status','verify_jwt','ezbr_sha256','created_at','updated_at']}
    summary['hosted_source_sha256'] = dict(sorted(paths.items()))
    if slug in inputs['edge_functions']:
        expected_hashes = inputs['edge_functions'][slug]['source_sha256']
        # Verify the canonical algorithm against the approved expected closure first.
        canonical = lambda m: json.dumps(m, sort_keys=True).encode()
        compact = lambda m: json.dumps(m, sort_keys=True, separators=(',', ':')).encode()
        algo = next(f for f in (compact, canonical) if sha(f(expected_hashes))==manifest['functions'][slug]['source_closure_sha256'])
        summary['hosted_source_closure_sha256'] = sha(algo(paths))
        summary['expected_source_closure_sha256'] = manifest['functions'][slug]['source_closure_sha256']
        summary['module_comparison'] = {p:'MISSING' if p not in paths else 'MATCH' if paths[p]==v else 'DIFFERENT'
            for p,v in expected_hashes.items()}
        summary['extra_hosted_modules'] = sorted(set(paths)-set(expected_hashes))
        summary['jwt_matches'] = edge['verify_jwt']==manifest['functions'][slug]['verify_jwt']
        summary['local_source_matches_manifest'] = all(sha(Path(p).read_bytes())==v for p,v in expected_hashes.items())
        payload = manifest['functions'][slug]
        summary['source_payload_matches_manifest'] = sha((evidence/payload['source_payload_archive']).read_bytes())==payload['source_payload_sha256']
    else:
        src = next(f['content'] for f in edge['files'] if f['name'].endswith('/'+slug+'/index.ts'))
        summary['gate_contract_only'] = True
        summary['requires_standalone_enable_and_allowlist'] = all(s in src for s in ['PLAY_STANDALONE_TEST_ENABLED','PLAY_STANDALONE_TEST_USER_IDS','if (!standaloneTesterAllowed(user.id))'])
        summary['create_has_new_orders_gate'] = 'if (!await newOrdersEnabled(supabaseAdmin))' in src
        summary['verifier_checks_google_test_context'] = 'testPurchaseContext' in src
        summary['uses_explicit_lane'] = 'p_order_lane' in src
        summary['legacy_rpc'] = 'create_play_order(uuid,text)' if slug.startswith('create') else 'settle_play_purchase(uuid,text,text,text,text,timestamptz)'
    result['edge_comparison'][slug] = summary
Path('/tmp/medveda-approval-a-comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'ledger':result['ledger'],
    'rpc_count':len(result['rpc_comparison']),
    'rpc_differences':[r for r in result['rpc_comparison'] if not r['body_matches']],
    'preservation_count':len(preservation),'preservation_all_match':all(r['retained_fingerprint_match'] for r in preservation),
    'preservation_differences':[r for r in preservation if not r['retained_fingerprint_match']],
    'edges':result['edge_comparison']},indent=2))
