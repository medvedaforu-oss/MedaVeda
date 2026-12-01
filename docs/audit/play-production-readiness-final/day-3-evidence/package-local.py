"""Deterministic, secret-free source payloads; never deploys or resolves packages."""
from pathlib import Path
import gzip
import hashlib
import io
import json
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
sha = lambda b: hashlib.sha256(b).hexdigest()
inputs = json.loads((OUT/'play-release-inputs.json').read_text())
old = json.loads((OUT.parent/'day-2-evidence/play-remediation-manifest.json').read_text())
for name, digest in old['input_sha256'].items():
    assert sha((ROOT/name).read_bytes()) == digest, name
lock = json.loads((ROOT/'supabase/deno.lock').read_text())
graph = json.loads((OUT/'dependency-graph-create-play-order.json').read_text())
reachable = set()


def visit(key):
    if key in reachable:
        return
    reachable.add(key)
    for dep in graph['npmPackages'][key]['dependencies']:
        visit(dep)


visit('@supabase/supabase-js@2.118.0')
dependencies = {}
for key in sorted(reachable):
    package = graph['npmPackages'][key]
    base = Path(package['localPath'])
    files = {str(p.relative_to(base)): sha(p.read_bytes()) for p in sorted(base.rglob('*')) if p.is_file()}
    dependencies[key] = dict(lock_integrity=lock['npm'][key]['integrity'], files=files,
        cached_tree_sha256=sha(json.dumps(files, separators=(',', ':'), sort_keys=True).encode()))
dependency_bytes = (json.dumps(dependencies, indent=2, sort_keys=True)+'\n').encode()
(OUT/'external-dependency-hashes.json').write_bytes(dependency_bytes)
bundles = {}
for name, function in inputs['edge_functions'].items():
    data = json.loads((OUT/('dependency-graph-'+name+'.json')).read_text())
    local_modules = {str(Path(x['local']).relative_to(ROOT)) for x in data['modules'] if x.get('local') and Path(x['local']).is_relative_to(ROOT)}
    assert local_modules == set(function['source_sha256']), name
    payload = {p:(ROOT/p).read_bytes() for p in function['source_sha256']}
    payload.update({p:(ROOT/p).read_bytes() for p in ['supabase/deno.json','supabase/deno.lock']})
    payload['supabase/config.toml'] = ('project_id = "xbvenkfmesugrbjuufyw"\n[functions.'+name+']\nverify_jwt = '+str(function['verify_jwt']).lower()+'\n').encode()
    payload['REVIEW-external-dependency-hashes.json'] = dependency_bytes
    hashes = {p:sha(b) for p,b in sorted(payload.items())}
    target = OUT/(name+'-source.tar.gz')
    with target.open('wb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode='w', format=tarfile.USTAR_FORMAT) as tar:
                for path, content in sorted(payload.items()):
                    item = tarfile.TarInfo(path)
                    item.size=len(content); item.mode=0o644; item.mtime=0
                    tar.addfile(item, io.BytesIO(content))
    bundles[name] = dict(verify_jwt=function['verify_jwt'], source_closure_sha256=function['bundle_sha256'],
        source_payload_archive=target.name, source_payload_sha256=sha(target.read_bytes()),
        archive_member_sha256=hashes, compiled_hosted_eszip_sha256=None)
selected = ['20261126190000_private_purchase_history.sql','20261127130000_purchase_content_destinations.sql',
            '20261126190200_play_token_digest_indexes.sql','20261127090000_play_order_lane_isolation.sql']
migrations = [{'file':n, 'sha256':sha((ROOT/'supabase/migrations'/n).read_bytes()),
               'matches_day2':sha((ROOT/'supabase/migrations'/n).read_bytes()) ==
               old['input_sha256']['supabase/migrations/'+n]} for n in selected]
assert all(x['matches_day2'] for x in migrations)
manifest = dict(status='PROPOSED_ONLY_BLOCKED_ON_APPROVED_LEGACY_TRANSITION',
    project_ref='xbvenkfmesugrbjuufyw', hosted_operations_executed=0,
    migration_order=migrations, edge_deployment_order=['verify-play-purchase','create-play-order','play-payment-worker','sync-play-catalog'],
    functions=bundles, excluded_migrations=inputs['excluded_migrations'],
    external_dependency_manifest_sha256=sha(dependency_bytes),
    day2_all_140_inputs_unchanged=True,
    hashes_note='source_closure_sha256 uses original Day 2 JSON map algorithm; source_payload_sha256 hashes deterministic review tar.gz bytes. Neither is a hosted compiled ESZIP hash.')
(OUT/'deployment-approval-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('PASS exact source closures, frozen external dependency tree hashes and four deterministic source payload archives; 140 Day 2 inputs unchanged')
