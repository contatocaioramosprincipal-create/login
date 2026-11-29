"""Restore verified 1K assets from the published source manifest. Python 3, no dependencies."""
from pathlib import Path
import hashlib,json,urllib.request,argparse
p=argparse.ArgumentParser();p.add_argument('--root',default='/tmp/axis-materials');a=p.parse_args()
root=Path(a.root);root.mkdir(parents=True,exist_ok=True)
base='https://axis-3d-studio.axismed.pages.dev/studio-3d/'
def fetch(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'AXIS-3D-Studio/1.0'}),timeout=60) as f:return f.read()
data=fetch(base+'library/imported.json');(root/'imported.json').write_bytes(data)
for row in json.loads(data):
 assert row['license']=='CC0' and row['url'].startswith('https://dl.polyhaven.org/')
 path=root/'assets'/row['id']/(row['map']+'.'+row['format']);path.parent.mkdir(parents=True,exist_ok=True)
 b=path.read_bytes() if path.exists() else fetch(row['url'])
 if hashlib.sha256(b).hexdigest()!=row['sha256'] or len(b)!=row['bytes']:raise ValueError(str(path)+' checksum mismatch')
 path.write_bytes(b)
import base64
(root/'input.glb').write_bytes(base64.b64decode(fetch(base+'axis-signature.glb.b64')))
(root/'cinematic.py').write_bytes(fetch(base+'library/cinematic.py'))
print('AXIS_MATERIALS_OK',len(json.loads(data)))
