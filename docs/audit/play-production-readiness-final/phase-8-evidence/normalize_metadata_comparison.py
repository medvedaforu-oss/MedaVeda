from hosted_readonly import OUT,save
import json,collections
d=json.loads((OUT/'schema-rpc-parity-matrix.json').read_text())
for row in d['policies']:
    h=row['hosted']
    if h and isinstance(h.get('roles'),str):
        text=h['roles']
        if text.startswith('{') and text.endswith('}'):
            h['roles']=text[1:-1].split(',') if text[1:-1] else []
    row['status']='MATCH' if row['local']==h else 'MISSING' if h is None else 'DRIFT'
for row in d['indexes']:
    h=row['hosted']
    if h and row['local_definition'].replace('extensions.digest(','digest(')==h['definition'].replace('extensions.digest(','digest('):
        row['status']='MATCH'
        if row['local_definition']!=h['definition']:
            row['rendering_note']='Schema qualification only: backing hashed SQL explicitly calls extensions.digest. Not classified as semantic index drift.'
d['normalization_notes']=['pg_policies role arrays are JSON arrays in the retained local catalog and PostgreSQL array literals in the API result.',
                          'Digest function qualification differs with catalog-rendering search_path; backing migration explicitly qualifies extensions.digest.',
                          'Initial unnormalized comparison is retained as intermediate evidence; this normalized matrix supersedes its policy/index summary.']
d['counts']={k:dict(collections.Counter(x['status'] for x in d[k])) for k in ['functions','tables','indexes','policies']}
save('schema-rpc-parity-matrix-normalized.json',d)
print(json.dumps(d['counts'],indent=2))
