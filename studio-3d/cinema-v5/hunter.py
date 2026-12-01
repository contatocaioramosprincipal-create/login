import concurrent.futures,urllib.request,hashlib,json,pathlib,shutil,cv2,numpy as np
from PIL import Image
from pathlib import Path
P=Path(__file__).parent; A=P/'assets';A.mkdir(exist_ok=True)
DATA=[["27086215","human","Helena Lopes","professional-woman-working-at-laptop-in-office"],["36715247","human","Vitaly Gariev","professional-woman-working-at-modern-office-desk"],["34211767","human","Julio Lopez","woman-working-on-laptop-in-modern-office"],["10375959","human","RDNE Stock project","woman-sitting-at-her-desk"],["30698466","human","Pexels contributor","professional-woman-in-modern-workplace-setting"],["34221176","human","Pexels contributor","professional-woman-in-modern-office-setting"],["1181248","macro","Pexels contributor","laptop-on-table-top"],["2255355","macro","Pexels contributor","person-using-keyboard-beside-phone-and-coffee-cup"],["6193657","macro","Pexels contributor","a-person-typing-on-a-laptop"],["29645172","macro","Pexels contributor","hands-holding-smartphone-above-laptop-with-coffee"],["5668808","product","Pexels contributor","smartphone-placed-on-notepads-near-laptop-and-coffee-cup-on-working-table"],["38164328","product","Pexels contributor","modern-workspace-with-laptop-and-smartphone"],["29485645","macro","Pexels contributor","person-using-smartphone-and-laptop-in-office-setting"],["38758036","architecture","Pexels contributor","abstract-modern-architecture-with-glass-facade"],["29464842","architecture","Pexels contributor","abstract-modern-architecture-with-blue-glass-facade"],["29253513","architecture","Matheus Bertelli","modern-architectural-design-with-glass-facade"],["35058619","architecture","Pexels contributor","modern-architectural-building-facade-with-glass-reflection"],["6077067","human","Pexels contributor","woman-working-in-office-with-laptop"]]
def download(x):
 id,tag,author,slug=x;p=A/(id+'.jpg');url=f'https://images.pexels.com/photos/{id}/pexels-photo-{id}.jpeg?auto=compress&cs=tinysrgb&w=2600'
 try:
  if not p.exists():
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r, p.with_suffix('.part').open('wb') as o:shutil.copyfileobj(r,o)
   p.with_suffix('.part').replace(p)
  with Image.open(p) as im:
   im.verify()
  im=Image.open(p).convert('RGB');w,h=im.size
  g=cv2.resize(np.asarray(im.convert('L')),(32,32));d=cv2.dct(g.astype('float32'))[:8,:8];bits=(d>np.median(d[1:,:])).flatten();ph=hex(sum(int(v)<<i for i,v in enumerate(bits)))
  item=dict(id=id,category=tag,author=author,url=f'https://www.pexels.com/photo/{slug}-{id}/',download_url=url,sha256=hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),size=[w,h],license='Pexels License',rights_status='candidate; check contextual rights and trademarks before publication',path=str(p.relative_to(P)),phash=ph)
  print('OK',id,w,h,flush=True);return item
 except Exception as e:print('FAIL',id,str(e),flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:rows=[x for x in pool.map(download,DATA) if x]
seen=set();keep=[]
for x in rows:
 if x['sha256'] in seen:continue
 if any((int(x['phash'],16)^int(y['phash'],16)).bit_count()<=5 for y in keep):continue
 seen.add(x['sha256']);keep.append(x)
(P/'catalog.json').write_text(json.dumps({'assets':keep,'rights_gate':'HOLD'},indent=2));print('CATALOG',len(keep),flush=True)
