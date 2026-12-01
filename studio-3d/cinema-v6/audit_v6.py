import pathlib,json,hashlib,subprocess,io
from PIL import Image,ImageDraw,ImageFont
P=pathlib.Path('/tmp/axis-cinema-v6');O=P/'out';font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def sheet(items,out,cols=4,w=320,h=184):
 rows=(len(items)+cols-1)//cols;im=Image.new('RGB',(cols*w,rows*(h+30)),'#0d231a');d=ImageDraw.Draw(im)
 for i,(label,pic) in enumerate(items):
  pic=pic.convert('RGB');pic.thumbnail((w,h));x=i%cols*w;y=i//cols*(h+30);im.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2));d.text((x+5,y+h+4),label,font=font,fill='white')
 im.save(out,quality=89)
assets=[]
for f in sorted((P/'generated').glob('*.png')):
 j=json.loads(f.with_suffix('.json').read_text());im=Image.open(f);im.verify();assert sha(f)==j['sha256'];assets.append((f.stem,Image.open(f)))
assert len(assets)==20;sheet(assets,P/'comfy-sheet.jpg')
worlds=[]
for f in sorted((P/'worlds').glob('*.png')):
 im=Image.open(f);im.verify();worlds.append((f.stem,Image.open(f)))
assert len(worlds)==10;sheet(worlds,P/'worlds-sheet.jpg',cols=5,w=256,h=144)
r=json.loads((O/'integration-report.json').read_text());t=0;items=[]
for i,n in enumerate(r['lengths']):
 at=(t+n*.65)/60;t+=n
 b=subprocess.check_output(['ffmpeg','-v','error','-ss',str(at),'-i',str(O/r['file']),'-frames:v','1','-vf','scale=320:180','-f','image2pipe','-vcodec','mjpeg','-threads','1','-']);items.append((f'{i+1:02} / {at:.2f}s',Image.open(io.BytesIO(b))))
sheet(items,P/'integration-sheet.jpg',cols=5,w=320,h=180)
print('AUDITED',len(assets),len(worlds),len(items))
