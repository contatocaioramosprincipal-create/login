import json,urllib.request,hashlib,struct,sys,shutil
from pathlib import Path
from urllib.parse import urlparse
def fetch(spec,dest):
    if urlparse(spec['url']).hostname!='raw.githubusercontent.com' or spec['bytes']>10000000:raise ValueError('source/size not approved')
    if dest.exists():
        b=dest.read_bytes()
    else:
        if shutil.disk_usage(dest.parent).free<5*1024**3:raise ValueError('low disk')
        with urllib.request.urlopen(spec['url'],timeout=45) as r:
            if urlparse(r.geturl()).hostname!='raw.githubusercontent.com':raise ValueError('redirect denied')
            b=r.read(spec['bytes']+1)
    if len(b)!=spec['bytes'] or hashlib.sha256(b).hexdigest()!=spec['sha256']:raise ValueError('checksum mismatch')
    if b[:4]!=b'glTF' or struct.unpack_from('<II',b,4)!=(2,len(b)):raise ValueError('invalid glb header')
    if not dest.exists():
        tmp=dest.with_suffix('.partial');tmp.write_bytes(b);tmp.replace(dest)
    return {'id':spec['id'],'status':'candidate_download_verified','bytes':len(b),'sha256':spec['sha256'],'clinical_review':False,'visual_review':False,'attribution':spec['attribution']}
if __name__=='__main__':
    home=Path(sys.argv[1]);p=home/'candidates';p.mkdir(parents=True,exist_ok=True);spec=json.loads(Path(__file__).with_name('sources.json').read_text(encoding='utf-8'))['assets'][1]
    result=fetch(spec,p/'heart.glb');(p/'heart.receipt.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(result))
