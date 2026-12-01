import zipfile,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
E=Path(__file__).resolve().parent;R=E.parents[3];A=R/'build/medveda-remediation-20261126/MedVeda-1.2.3-17-remediation.aab'
def varint(b,i):
 n=0;s=0
 while True:
  v=b[i];i+=1;n|=(v&127)<<s
  if not v&128:return n,i
  s+=7
  if s>70:raise ValueError('bad varint')
def fields(b):
 i=0;out={}
 while i<len(b):
  tag,i=varint(b,i);k,w=tag>>3,tag&7
  if w==0:v,i=varint(b,i)
  elif w==2:
   size,i=varint(b,i);v=b[i:i+size];i+=size
  elif w in (1,5):size=8 if w==1 else 4;v=b[i:i+size];i+=size
  else:raise ValueError('Unsupported wire type')
  out.setdefault(k,[]).append(v)
 return out
def string(f,k):return f.get(k,[b''])[0].decode()
def node(b):
 f=fields(b)
 if 2 not in f:return None
 e=fields(f[2][0]);attrs={}
 for a in e.get(4,[]):
  af=fields(a);attrs[string(af,2)]=string(af,3)
 return {'name':string(e,3),'attributes':attrs,'children':[n for b in e.get(5,[]) if (n:=node(b))]}
with zipfile.ZipFile(A) as z:
 data=z.read('base/manifest/AndroidManifest.xml');m=node(data)
(E/'aab-decoded-manifest.json').write_text(json.dumps(m,indent=2)+'\n')
print(json.dumps({'aab_sha256':hashlib.sha256(A.read_bytes()).hexdigest(),'manifest_protobuf_sha256':hashlib.sha256(data).hexdigest(),'root':m['attributes'],'sdk':[c['attributes'] for c in m['children'] if c['name']=='uses-sdk'],'permissions':[c['attributes'] for c in m['children'] if c['name'].startswith('uses-permission')],'app':[{ 'attributes':c['attributes'],'metadata':[n['attributes'] for n in c['children'] if n['name']=='meta-data']} for c in m['children'] if c['name']=='application']},indent=2))
