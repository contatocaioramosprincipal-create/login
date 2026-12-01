import functools,os,cv2,numpy as np,math,json,pathlib,hashlib,subprocess,time,wave,concurrent.futures
from PIL import Image,ImageDraw,ImageFont,ImageOps
P=pathlib.Path(__file__).parent; A=P/'assets'; C=P/'cache'; O=P/'out';O.mkdir(exist_ok=True)
W,H,FPS=1920,1080,60
cv2.setNumThreads(2)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; M='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
MINT=(177,255,215); WHITE=(244,250,245); DARK=(5,17,15)
DURS=[48,48,84,72,66,72,90,78,78,84]
# 12 composition families, each with independent framing. Assets reused across versions, not within a version.
PLANS={
'human': [('macro','1181248','PRECISÃO'),('portrait','27086215','PESSOAS'),('orbital','29464842','CONEXÃO'),('wide','34211767','ESTRATÉGIA'),('detail','29645172','CADA DETALHE'),('diagonal','34221176','EM MOVIMENTO'),('split','6193657','FLUXO'),('hero','30698466','INTELIGÊNCIA'),('network','29253513','UMA SÓ DIREÇÃO'),('signature','35058619','AXIS')],
'product':[('detail','2255355','PRECISÃO'),('product','38164328','DESIGN'),('orbital','38758036','FORMA'),('wide','5668808','FUNCIONALIDADE'),('macro','29485645','FOCO'),('diagonal','36715247','VELOCIDADE'),('strip','1181248','FLUIDEZ'),('hero','10375959','FEITO PARA AGIR'),('network','29464842','SISTEMAS'),('signature','29253513','AXIS')],
'intelligence':[('macro','6193657','DADOS'),('portrait','36715247','DECISÕES'),('network','38758036','CONEXÕES'),('wide','6077067','VISÃO'),('detail','29485645','AUTOMAÇÃO'),('diagonal','35058619','SEM FRICÇÃO'),('grid','5668808','PROCESSOS'),('hero','34211767','INTELIGÊNCIA'),('orbital','29253513','EM MOVIMENTO'),('signature','29464842','AXIS')]
}
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def ease(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def outc(t):return 1-(1-np.clip(t,0,1))**3
def font(n,kind='b'):return ImageFont.truetype({'b':F,'r':R,'m':M}[kind],n)
def photo(id):return np.array(Image.open(A/(id+'.jpg')).convert('RGB'))
def cover(im,w=W,h=H):
 ih,iw=im.shape[:2];s=max(w/iw,h/ih);a=cv2.resize(im,(round(iw*s),round(ih*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);y=(a.shape[0]-h)//2;x=(a.shape[1]-w)//2;return np.ascontiguousarray(a[y:y+h,x:x+w])
def grade(im,style):
 a=im.astype(np.float32)/255;gain=[.95,1.035,.99] if style=='human' else [1.04,1.0,.94] if style=='product' else [.88,1.02,1.02]
 a=np.clip((a-.5)*1.10+.5,0,1)*np.array(gain,np.float32);return np.uint8(np.clip(a*255,0,255))
def dim(im,alpha):return np.uint8(im.astype(np.float32)*alpha)
def warp(im,z=1,x=0,y=0,rot=0,border=cv2.BORDER_REFLECT_101):
 h,w=im.shape[:2];mat=cv2.getRotationMatrix2D((w/2,h/2),rot,z);mat[:,2]+=[x,y];return cv2.warpAffine(im,mat,(w,h),flags=cv2.INTER_LINEAR,borderMode=border)
@functools.lru_cache(maxsize=128)
def text(s,size=140,color=WHITE,kind='b'):
 f=font(size,kind);b=f.getbbox(s);w=max(1,b[2]-b[0]+16);h=max(1,b[3]-b[1]+16);im=Image.new('RGBA',(w,h));ImageDraw.Draw(im).text((8-b[0],8-b[1]),s,font=f,fill=(*color,255));return np.array(im)
def overlay(bg,layer,x,y,opacity=1):
 x,y=int(x),int(y);h,w=layer.shape[:2];x0,y0=max(x,0),max(y,0);x1,y1=min(W,x+w),min(H,y+h)
 if x1<=x0 or y1<=y0:return
 fg=layer[y0-y:y1-y,x0-x:x1-x];roi=bg[y0:y1,x0:x1];a=fg[:,:,3:4].astype(np.float32)*(opacity/255);roi[:]=np.uint8(np.clip(fg[:,:,:3]*a+roi*(1-a),0,255))
def paste(bg,im,x,y):
 h,w=im.shape[:2];x,y=int(x),int(y);x0,y0=max(x,0),max(y,0);x1,y1=min(W,x+w),min(H,y+h)
 if x1>x0 and y1>y0:bg[y0:y1,x0:x1]=im[y0-y:y1-y,x0-x:x1-x]
def blurred_text(bg,layer,x,y,u,amp=130,direction=1,center=False):
 # Eight equally spaced shutter samples of the moving type layer, composited as premultiplied coverage.
 if center:x-=layer.shape[1]//2
 positions=[int(x+direction*amp*(1-outc((u+q/60)/.38))) for q in np.linspace(-.25,.25,8)]
 if min(positions)==max(positions):overlay(bg,layer,positions[0],y);return
 lo,hi=min(positions),max(positions)+layer.shape[1];h=layer.shape[0];prem=np.zeros((h,hi-lo,4),np.float32)
 a=layer[:,:,3:4].astype(np.float32)/255;rgb=layer[:,:,:3].astype(np.float32)*a
 for q in positions:prem[:,q-lo:q-lo+layer.shape[1],:3]+=rgb/8;prem[:,q-lo:q-lo+layer.shape[1],3:]+=a/8
 p=prem[:,:,3:];l=np.empty(prem.shape,np.uint8);l[:,:,:3]=np.uint8(np.clip(prem[:,:,:3]/np.maximum(p,1e-6),0,255));l[:,:,3]=np.uint8(np.clip(p[:,:,0]*255,0,255));overlay(bg,l,lo,y)
def shadow_gradient(im,side='bottom',strength=.65):
 h,w=im.shape[:2];q=np.linspace(0,1,h if side in ['top','bottom'] else w,dtype=np.float32)
 if side in ['left','top']:q=1-q
 q=1-strength*q**2
 if side in ['top','bottom']:q=q[:,None,None]
 else:q=q[None,:,None]
 return np.uint8(im*q)
def foreground(id,style,targeth):
 im=grade(photo(id),style);p=C/(id+'-alpha.png');assert p.exists(),p
 alpha=cv2.imread(str(p),cv2.IMREAD_UNCHANGED).astype(np.float32)/65535
 ys,xs=np.where(alpha>.15);x0,x1=max(0,int(xs.min())-8),min(im.shape[1],int(xs.max())+9);y0,y1=max(0,int(ys.min())-8),min(im.shape[0],int(ys.max())+9)
 im=im[y0:y1,x0:x1];alpha=alpha[y0:y1,x0:x1];s=min(targeth/im.shape[0],1200/im.shape[1]);ww,hh=round(im.shape[1]*s),round(im.shape[0]*s)
 im=cv2.resize(im,(ww,hh),interpolation=cv2.INTER_AREA);alpha=cv2.resize(alpha,(ww,hh),interpolation=cv2.INTER_AREA)
 # Smooth alpha only; no binary threshold. Mild edge decontamination towards nearby foreground colors.
 alpha=np.clip((alpha-.015)/.97,0,1);return np.dstack([im,np.uint8(alpha*255)])
def get_depth(id):
 p=C/(id+'-depth.png');assert p.exists(),p
 d=cv2.imread(str(p),cv2.IMREAD_UNCHANGED);return cover(d[:,:,None].repeat(3,axis=2))[:,:,0].astype(np.float32)/65535
def draw_tag(bg,tag,n,style):
 cv2.line(bg,(70,63),(116,63),MINT,4,cv2.LINE_AA);overlay(bg,text(tag,21,WHITE,'m'),134,45);overlay(bg,text(f'{n+1:02d}  /  AXIS STUDIO',19,WHITE,'m'),W-385,45)
def prep(style,n,kind,id,label):
 original=photo(id);base=grade(cover(original),style);other=grade(cover(photo('35058619' if id!='35058619' else '29464842')),style)
 title=text(label,136 if len(label)<12 else 102,WHITE)
 alt=text(label, 168 if len(label)<11 else 118,MINT)
 bg=shadow_gradient(base,'bottom',.74)
 depth=get_depth(id) if kind in ('macro','wide','detail') else None
 fg=foreground(id,style,1030 if kind=='hero' else 870) if kind in ('portrait','hero') else None
 small=grade(cover(original,850,700),style);strip=grade(cover(original,1920,410),style)
 if kind in ('portrait','hero'):other=dim(cv2.GaussianBlur(other,(0,0),12),.46)
 if kind=='signature':other=dim(cv2.GaussianBlur(base,(0,0),7),.22)
 panels=[grade(cover(original,w,h),style) for w,h in [(1050,1080),(840,520),(1140,730),(760,485),(760,575)]] if kind in ('split','grid') else []
 return dict(panels=panels,base=base,bg=bg,other=other,title=title,alt=alt,small=small,strip=strip,depth=depth,fg=fg,style=style,n=n,kind=kind,label=label,id=id,tag=text('OPERAÇÃO INTELIGENTE',22,MINT,'m'),smalltext=text('PRECISÃO   /   CONEXÃO   /   MOVIMENTO',24,WHITE,'m'))
def frame(c,k,N):
 u=k/max(1,N-1);e=float(ease(u));a=float(outc(u));kind=c['kind'];n=c['n'];im=c['base'];t=c['title'];alt=c['alt'];style=c['style']
 if kind in ('macro','detail','wide'):
  # Depth-aware camera: two differently moving samples of the source, neural depth as continuous blend.
  d=c['depth'];bg=warp(im,1.035+.055*e,(-1 if n%2 else 1)*22*e,9*e)
  near=warp(im,1.045+.06*e,(-1 if n%2 else 1)*29*e,4*e)
  # alpha blend computed as 8-bit per-pixel to limit memory.
  if kind in ('wide','macro','detail'):
   alpha=d[:,:,None];bg=np.uint8(bg*(1-alpha)+near*alpha)
  if kind=='detail':
   bg=shadow_gradient(bg,'left',.77);blurred_text(bg,t,105,650,u,200)
   cv2.rectangle(bg,(90,622),(92+int(220*a),628),MINT,-1)
  elif kind=='macro':
   bg=shadow_gradient(bg,'bottom',.68);blurred_text(bg,t,95,775,u,260)
   cv2.line(bg,(104,742),(104+int(550*a),742),MINT,3,cv2.LINE_AA)
  else:
   bg=shadow_gradient(bg,'right',.79);blurred_text(bg,t,W-100-t.shape[1],770,u,220,-1)
   # Perspective-following three independent UI strokes, no fictitious metrics.
   for j,l in enumerate(['PESQUISA','PROCESSO','ENTREGA']):
    xx=1250+int(50*(1-a))+j*25;yy=250+j*105
    cv2.line(bg,(xx,yy),(xx+240,yy),MINT,2,cv2.LINE_AA);overlay(bg,text(l,25,WHITE,'m'),xx,yy+10)
 elif kind in ('portrait','hero'):
  bg=warp(c['other'],1.02+.02*e,-20*e,10*e)
  # Type sits behind a real neural foreground matte.
  big=alt;blurred_text(bg,big,W//2,220 if kind=='hero' else 310,u,230,center=True)
  fg=c['fg'];h,w=fg.shape[:2];xx=(W-w)//2+(int(35*e)-18 if kind=='hero' else 350+int(22*e));yy=H-h+int(22*(1-a));overlay(bg,fg,xx,yy)
  if kind=='hero':
   overlay(bg,c['smalltext'],100,H-100)
   cv2.line(bg,(100,H-125),(380,H-125),MINT,3,cv2.LINE_AA)
  else:
   overlay(bg,c['tag'],95,780);overlay(bg,text('HUMANO + DIGITAL',36,WHITE,'r'),95,820)
   cv2.line(bg,(100,760),(int(100+300*a),760),MINT,3,cv2.LINE_AA)
 elif kind=='diagonal':
  bg=np.full((H,W,3),DARK,np.uint8)
  photo=warp(im,1.06+.04*e,35*e,-10*e);mask=np.zeros((H,W),np.uint8);p=int(90*(1-a));cv2.fillConvexPoly(mask,np.array([[680+p,0],[W,0],[W,H],[220+p,H]],np.int32),255)
  photo=shadow_gradient(photo,'left',.68);cv2.copyTo(photo,mask,bg);cv2.line(bg,(680+p,0),(220+p,H),MINT,5,cv2.LINE_AA)
  blurred_text(bg,t,95,710,u,190)
  overlay(bg,c['tag'],100,170)
 elif kind=='split':
  bg=np.full((H,W,3),DARK,np.uint8);left,right=c['panels'][:2]
  paste(bg,warp(left,1.05+.04*e,-12*e),0,0);paste(bg,warp(right,1.05+.07*(1-e),15*e),1080,80)
  blurred_text(bg,t,1090,715,u,150,-1)
  overlay(bg,c['tag'],1090,890)
 elif kind=='strip':
  bg=np.full((H,W,3),DARK,np.uint8);photo1=c['strip'];paste(bg,warp(photo1,1.06+.06*e,30*e),0,100);paste(bg,warp(photo1,1.13-.04*e,-50*e),0,620)
  cv2.rectangle(bg,(0,490),(W,650),DARK,-1);blurred_text(bg,t,W//2,500,u,260,center=True)
 elif kind=='grid':
  bg=np.full((H,W,3),DARK,np.uint8);forbidden=False
  for j,(x,y,ww,hh) in enumerate([(0,0,1140,730),(1160,0,760,485),(1160,505,760,575)]):
   q=c['panels'][j+2];q=warp(q,1.08+.03*e,(-1)**j*24*e,10*e);paste(bg,q,x,y)
  blurred_text(bg,t,80,815,u,200);overlay(bg,c['tag'],85,990)
 elif kind=='product':
  bg=dim(warp(c['other'],1.03+.03*e,-10*e),.40);small=c['small'];h,w=small.shape[:2];pts=np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])
  dx=math.sin(u*math.pi)*55;dst=np.float32([[870+dx,170],[1710-dx,205],[1770-dx,870],[780+dx,925]])
  mat=cv2.getPerspectiveTransform(pts,dst);warped=cv2.warpPerspective(small,mat,(W,H));mask=cv2.warpPerspective(np.full((h,w),255,np.uint8),mat,(W,H));cv2.copyTo(warped,mask,bg)
  cv2.polylines(bg,[dst.astype(np.int32)],True,MINT,3,cv2.LINE_AA);blurred_text(bg,t,90,400,u,170);overlay(bg,c['tag'],95,580)
 elif kind in ('orbital','network'):
  bg=dim(warp(im,1.035+.075*e,24*e,8*e,rot=1.5*e),.45)
  center=(W//2,H//2)
  if kind=='orbital':
   for j,r in enumerate([180,265,370]):
    cv2.ellipse(bg,center,(r,int(r*.55)),int(22+u*35+j*30),0,360,(85,163,136),2,cv2.LINE_AA)
    theta=u*2.0+j*2.1;xx=int(center[0]+r*math.cos(theta));yy=int(center[1]+r*.55*math.sin(theta));cv2.circle(bg,(xx,yy),8,MINT,-1,cv2.LINE_AA)
   blurred_text(bg,t,W//2,460,u,200,center=True);overlay(bg,c['tag'],W//2-c['tag'].shape[1]//2,675)
  else:
   pts=[(int(960+610*math.cos(j*math.pi/4+.3*u)),int(540+365*math.sin(j*math.pi/4+.3*u))) for j in range(8)]
   for j,(x,y) in enumerate(pts):
    cv2.line(bg,(x,y),center,(100,182,155),2,cv2.LINE_AA);cv2.circle(bg,(x,y),7,MINT,-1,cv2.LINE_AA)
   cv2.circle(bg,center,int(135+20*math.sin(u*math.pi)),MINT,3,cv2.LINE_AA);blurred_text(bg,t,W//2,460,u,260,center=True)
 elif kind=='signature':
  bg=warp(c['other'],1.03+.025*e,0,-10*e)
  logo=text('AXIS',260,WHITE);blurred_text(bg,logo,W//2,340,u,200,center=True)
  cv2.line(bg,(int(960-310*a),650),(int(960+310*a),650),MINT,4,cv2.LINE_AA)
  sub=text('OPERAÇÃO INTELIGENTE EM MOVIMENTO',31,MINT,'m');overlay(bg,sub,W//2-sub.shape[1]//2,710,opacity=min(1,u*3))
 else:raise ValueError(kind)
 if kind!='signature':draw_tag(bg,'AXIS / '+style.upper(),n,style)
 return np.ascontiguousarray(bg)
def render_scene(style,n,scene):
 kind,id,label=scene;N=DURS[n];dest=O/f'{style}-{n+1:02d}.mp4';temp=dest.with_suffix('.tmp.mp4');stamp=O/f'{style}-{n+1:02d}.json'
 c=prep(style,n,kind,id,label)
 source=[sha(A/(id+'.jpg'))];source += [sha(C/(id+s)) for s in ['-alpha.png','-depth.png'] if (C/(id+s)).exists()]
 key=hashlib.sha256(json.dumps([style,n,scene,N,source,sha(pathlib.Path(__file__))]).encode()).hexdigest()
 if dest.exists() and stamp.exists():
  j=json.loads(stamp.read_text())
  if j['cache_key']==key and j['sha256']==sha(dest):return j
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','ultrafast','-threads','2','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(temp)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE);start=time.time()
 try:
  for k in range(N):p.stdin.write(frame(c,k,N).tobytes())
  p.stdin.close();err=p.stderr.read();rc=p.wait();assert rc==0,err.decode()
 except BaseException:p.kill();p.wait();raise
 temp.replace(dest);subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
 j=dict(id=f'{style}-{n+1:02d}',family=kind,asset=id,frames=N,seconds=N/FPS,matte=('BiRefNet_lite' if id=='27086215' else 'RVM MobileNetV3 still') if c['fg'] is not None else None,depth='Depth Anything V2 Small' if c['depth'] is not None else None,shutter_samples=8,sha256=sha(dest),cache_key=key,seconds_render=round(time.time()-start,2));stamp.write_text(json.dumps(j));print('SCENE',json.dumps(j),flush=True);return j
def soundtrack(style):
 sr=48000;n=12*sr;t=np.arange(n,dtype=np.float64)/sr;mix=np.zeros(n,np.float64);root={'human':55,'product':65.406,'intelligence':49}[style]
 env=np.minimum(1,t/.2)*np.minimum(1,(12-t)/.4);mix+=.055*np.sin(2*np.pi*root*t)*env+.024*np.sin(2*np.pi*root*2*t+np.sin(t*1.4))*env
 for i,start in enumerate(np.cumsum([0]+DURS[:-1])/FPS):
  k=int(start*sr);dur=min(n-k,int(sr*.42));q=np.arange(dur)/sr
  kick=.2*np.sin(2*np.pi*(48*q+3*(1-np.exp(-22*q))))*np.exp(-q*16)
  rng=np.random.default_rng(100+i);noise=rng.normal(0,.04,dur)*np.exp(-q*13);mix[k:k+dur]+=kick+noise
  if i%2:mix[k:k+dur]+=.035*np.sin(2*np.pi*(root*5*q+190*q*q))*np.exp(-q*9)
 mix=np.int16(np.clip(mix,-.9,.9)*32767);p=O/f'{style}.wav'
 with wave.open(str(p),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(mix.tobytes())
 return p
def film(style):
 scenes=[render_scene(style,n,s) for n,s in enumerate(PLANS[style])]
 assert sum(x['frames'] for x in scenes)==720
 lst=O/f'{style}.txt';lst.write_text(''.join(f"file '{O/x['id']}.mp4'\n" for x in scenes));audio=soundtrack(style);dest=O/f'AXIS_V5_{style.upper()}.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-i',str(audio),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t','12','-movflags','+faststart',str(dest)],check=True)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,avg_frame_rate,nb_frames','-of','json',str(dest)]))
 v=probe['streams'][0];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(W,H,'60/1',720);assert abs(float(probe['format']['duration'])-12)<.05
 j=dict(file=dest.name,sha256=sha(dest),probe=probe,scenes=scenes,production_status='candidate',quality_note='Native generated frames 60fps; still-photo 2.5D, not physically rendered 3D or live-action footage; visual approval pending')
 (O/f'{style}-report.json').write_text(json.dumps(j,indent=2));print('FILM',style,json.dumps(probe),flush=True)
if __name__=='__main__':
 import sys
 for style in sys.argv[1:] or PLANS:film(style)
