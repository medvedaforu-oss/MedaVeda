"""Parse downloaded ESZIP bytes as data; never evaluate a deployed module."""
from hosted_readonly import OUT,REF,request,save
from capture_metadata import redact
from pathlib import Path
import hashlib,json,struct,re,concurrent.futures,sys

def parse_eszip(data):
    if data[:8] not in (b'ESZIP2.2',b'ESZIP2.3'):raise ValueError('Unsupported archive')
    pos=8
    def u32():
        nonlocal pos
        n=struct.unpack_from('>I',data,pos)[0];pos+=4;return n
    def take(n):
        nonlocal pos
        if n<0 or pos+n>len(data):raise ValueError('Archive bounds')
        out=data[pos:pos+n];pos+=n;return out
    opts=take(u32());options=dict(zip(opts[::2],opts[1::2]))
    checksum_size=options.get(1,32 if options.get(0)==1 else 0)
    hashes=[]
    def validate(content,checksum):
        if checksum_size==32 and options.get(0)==1:
            if hashlib.sha256(content).digest()!=checksum:raise ValueError('Invalid checksum')
            hashes.append(True)
    validate(opts,take(checksum_size))
    header=take(u32());validate(header,take(checksum_size))
    npm=take(u32());validate(npm,take(checksum_size))
    sources=take(u32());maps=take(u32())
    hp=0;entries=[]
    def hu32():
        nonlocal hp
        n=struct.unpack_from('>I',header,hp)[0];hp+=4;return n
    def hstring():
        nonlocal hp
        n=hu32();s=header[hp:hp+n].decode();hp+=n;return s
    while hp<len(header):
        spec=hstring();kind=header[hp];hp+=1
        if kind==0:
            so,sl,mo,ml=hu32(),hu32(),hu32(),hu32();modulekind=header[hp];hp+=1
            source=sources[so:so+sl];smap=maps[mo:mo+ml]
            if len(source)!=sl or len(smap)!=ml:raise ValueError('Module bounds')
            if sl:validate(source,sources[so+sl:so+sl+checksum_size])
            if ml:validate(smap,maps[mo+ml:mo+ml+checksum_size])
            entries.append((spec,modulekind,source,smap))
        elif kind==1:hstring()
        elif kind==2:hu32()
        else:raise ValueError('Unsupported entry kind')
    return entries,{'magic':data[:8].decode(),'options':options,'checksums_verified':len(hashes),
                    'parsed_bytes':pos,'trailing_bytes':len(data)-pos}

manifest=json.loads((OUT.parent/'play-remediation-manifest.json').read_text())
inventory=json.loads((OUT/'edge-inventory.json').read_text())
names=list(manifest['functions'])+['upload-note-pdf','diagnose-play-service-account','diagnose-play-pricing','diagnose-play-matrix']
def capture(name,suffix='-full'):
    data=request('source'+suffix+'-'+name,f'/v1/projects/{REF}/functions/{name}/body',raw=True)
    if data is None:return
    result={'function':name,'archive_sha256':hashlib.sha256(data).hexdigest(),'archive_bytes':len(data)}
    try:
        entries,info=parse_eszip(data);result.update(info)
        result['module_count']=len(entries);result['modules']=[];result['first_party_sources']=[]
        for spec,kind,source,smap in entries:
            record={'specifier':spec,'kind':kind,'bytes':len(source),'sha256':hashlib.sha256(source).hexdigest(),
                    'sourcemap_sha256':hashlib.sha256(smap).hexdigest() if smap else None}
            result['modules'].append(record)
            if '/node_modules/' in spec:continue
            if 'functions/' in spec:
                localpath='supabase/functions/'+spec.split('functions/',1)[1]
            elif spec.startswith((name+'/', '_shared/')):
                localpath='supabase/functions/'+spec
            else:continue
            if not localpath.endswith(('.ts','.js','.json')):continue
            item={**record,'local_path':localpath,'compiled_source':source.decode('utf-8')}
            if smap:
                try:
                    sm=json.loads(smap);item['original_source_candidates']=sm.get('sourcesContent')
                    item['original_source_sha256']=[hashlib.sha256(s.encode()).hexdigest() if s is not None else None for s in (sm.get('sourcesContent') or [])]
                except Exception:item['original_source_candidates']=None
            item['local_raw_sha256']=hashlib.sha256(Path(localpath).read_bytes()).hexdigest() if Path(localpath).is_file() else None
            result['first_party_sources'].append(item)
        result['raw_source_parity']='NOT VERIFIED unless original source content is available'
        cleaned=redact(result);cleaned['redaction_changed']=cleaned!=result;result=cleaned
        save('deployed-source-'+name+suffix+'.json',result)
        print(json.dumps({'function':name,'modules':result['module_count'],'first_party':len(result['first_party_sources']),
                          'format':info,'original_sources':sum(bool(x.get('original_source_candidates')) for x in result['first_party_sources'])}),flush=True)
    except Exception as e:
        result['parse_error_class']=type(e).__name__;save('deployed-source-'+name+suffix+'-unparsed.json',result)
        print(json.dumps({'function':name,'parse_error_class':type(e).__name__}),flush=True)
if __name__=='__main__':
    targets=sys.argv[1:] or names
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(capture,targets))
