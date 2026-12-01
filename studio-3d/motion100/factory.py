import pathlib,json,subprocess,io,hashlib,math,wave,array,concurrent.futures,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
P=pathlib.Path(__file__).resolve().parent
W,H=1920,1080; FPS=30; FF='ffmpeg'; FP='ffprobe'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
M=json.loads((P/'manifest.json').read_text()); S=json.loads((P/'selection-30.json').read_text()); ITEMS={x['id']:x for x in S['items']}
PLAN=[('title','O FUTURO DA|OPERAÇÃO'),('stock','hall2'),('code',15),('code',3),('code',7),('stock','coffee2'),('code',5),('code',11),('code',9),('code',14),('title','CADA ETAPA,|CONECTADA'),('stock','tablet'),('code',89),('code',100),('code',18),('code',41),('code',40),('code',37),('code',12),('code',32),('title','INTELIGÊNCIA|EM MOVIMENTO'),('stock','neurons'),('code',66),('code',74),('code',22),('code',33),('code',43),('code',56),('code',35),('code',27),('title','PRECISÃO EM|CADA QUADRO'),('stock','writing'),('code',55),('code',28),('code',25),('code',38),('code',49),('code',45),('code',6),('title','AXIS|MOTION STUDIO')]
STOCK={'hall2':('Espaços reais','Filmagem ilustrativa','https://www.pexels.com/video/an-empty-hospital-hallway-5203511/'),'coffee2':('O tempo importa','Filmagem ilustrativa','https://www.pexels.com/video/a-coffee-cup-with-steam-coming-out-of-it-20736942/'),'tablet':('Processos digitais','Filmagem ilustrativa','https://www.pexels.com/video/young-doctor-using-digital-tablet-5453575/'),'neurons':('Inteligência visual','Cena gerada por IA; não é anatomia clínica','axis-studio:wan:c9b9b8b2-27c1-4ac8-bb04-1e99002fa015'),'writing':('Atenção aos detalhes','Filmagem ilustrativa','https://www.pexels.com/video/doctor-writing-a-prescription-7195710/')}
OUT=P/'film';OUT.mkdir(exist_ok=True);(OUT/'shots').mkdir(exist_ok=True);(OUT/'design').mkdir(exist_ok=True)
def font(n,kind='b'):return ImageFont.truetype({'b':BOLD,'r':REG,'m':MONO}[kind],n)
def sh(a):subprocess.run(a,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def probe(f):return json.loads(subprocess.check_output([FP,'-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,avg_frame_rate,nb_frames','-of','json',str(f)]))
def still(f,t):return Image.open(io.BytesIO(subprocess.check_output([FF,'-v','error','-ss',str(t),'-i',str(f),'-frames:v','1','-f','image2pipe','-vcodec','mjpeg','-threads','1','-']))).convert('RGB')
def bg(i,img=None):
 if img:
  a=ImageOps.fit(img,(480,270)).filter(ImageFilter.GaussianBlur(20)).resize((W,H),Image.Resampling.BICUBIC)
  a=Image.blend(a,Image.new('RGB',(W,H),(5,18,18)),.77)
 else:
  a=Image.new('RGB',(480,270))
  px=a.load(); cx=90+(i*19)%320;cy=50+(i*7)%170
  for y in range(270):
   for x in range(480):
    f=max(0,1-math.hypot((x-cx)/330,(y-cy)/230))
    px[x,y]=(int(4+5*f),int(13+36*f),int(15+27*f))
  a=a.resize((W,H),Image.Resampling.BICUBIC)
 d=ImageDraw.Draw(a,'RGBA')
 for x in range(0,W,120):d.line((x,0,x,H),fill=(110,255,201,10),width=1)
 for y in range(0,H,120):d.line((0,y,W,y),fill=(110,255,201,8),width=1)
 d.rectangle((0,0,W,84),fill=(3,12,13,210)); d.rectangle((0,1000,W,H),fill=(3,12,13,220))
 d.text((68,22),'AXIS',font=font(35),fill='#dffff0')
 d.text((202,32),'MOTION LAB   /   DEMONSTRAÇÃO TÉCNICA',font=font(19,'m'),fill='#a6c9bd')
 d.text((1640,32),f'{i+1:02d}  /  40',font=font(19,'m'),fill='#9be8c9')
 d.line((68,1000,W-68,1000),fill=(112,255,201,50),width=1)
 d.rectangle((68,1031,68+int((W-136)*(i+1)/40),1035),fill='#69e4b2')
 d.text((68,1046),'AXIS STUDIO   /   REFERÊNCIA INTERNA — NÃO PUBLICAR',font=font(16,'m'),fill='#8eb1a7')
 return a
def wrap(draw,s,xy,maxw,n=72,color='#e9fff4'):
 words=s.split();lines=[];cur='';f=font(n)
 for w in words:
  test=(cur+' '+w).strip()
  if cur and draw.textlength(test,font=f)>maxw:lines.append(cur);cur=w
  else:cur=test
 if cur:lines.append(cur)
 x,y=xy
 for l in lines:draw.text((x,y),l,font=f,fill=color);y+=int(n*1.17)
 return y
def info(i,kind,val):
 frames=(i+1)*1500//40-i*1500//40
 if kind=='title':return dict(index=i,kind=kind,label=val,frames=frames,native=True)
 if kind=='code':
  id='axis-%03d'%val;x=ITEMS[id];master=P/'masters'/(id+'.mp4');native=master.exists();f=master if native else P/'previews'/(id+'.mp4');q=probe(f);dur=float(q['format']['duration']);start=min(max(0,dur-frames/FPS-.04),.06 if native else dur*.28)
  return dict(index=i,kind=kind,id=id,role=x['role'],source=x['source'],path=str(f),start=start,frames=frames,native=native,rights='internal reference; demo content not cleared')
 f=P/'stock'/('stock-'+val+'.mp4');q=probe(f);dur=float(q['format']['duration']);label,description,source=STOCK[val]
 return dict(index=i,kind=kind,label=label,description=description,source=source,path=str(f),start=min(.4,max(0,dur-frames/FPS-.04)),frames=frames,native=False)
def shot(item):
 i=item['index'];kind=item['kind'];n=item['frames'];output=OUT/'shots'/f'{i:02d}.mp4';base=OUT/'design'/f'{i:02d}-base.png';fg=OUT/'design'/f'{i:02d}-fg.png';v=f'{n/FPS:.6f}'
 if kind=='title':
  a=bg(i);d=ImageDraw.Draw(a,'RGBA');d.text((80,173),f'CHAPTER  /  {i//10+1:02d}',font=font(25,'m'),fill='#6ee7b7')
  d.ellipse((1210,145,1840,775),outline=(119,255,210,55),width=3)
  for r in range(130,310,45):d.ellipse((1525-r,460-r,1525+r,460+r),outline=(110,240,186,38),width=2)
  d.line((80,842,1840,842),fill=(120,255,198,75),width=2);a.save(base)
  b=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(b);yy=280
  for j,t in enumerate(item['label'].split('|')):
   dr.text((80,yy),t,font=font(120 if len(t)<14 else 93),fill='#e5fff1' if j==0 else '#62e5ad');yy+=145
  dr.text((90,690),'ESTUDO DE MOVIMENTO  /  BIBLIOTECA AXIS-100',font=font(27,'m'),fill='#b4d5c9');b.save(fg)
  filt="[1:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1[fg];[0:v][fg]overlay=x='-70*max(0,1-t/0.28)':y=0:eval=frame[out]"
  inp=['-loop','1','-framerate','30','-i',str(base),'-loop','1','-framerate','30','-i',str(fg)]
 else:
  f=pathlib.Path(item['path']);img=still(f,item['start']+.08);a=bg(i,img);d=ImageDraw.Draw(a,'RGBA')
  if kind=='stock':
   pw,ph=506,900;xx=1270 if i%2 else 150;yy=97
   tx=88 if i%2 else 790;tw=1000
   d.text((tx,190),'LIVE ACTION' if item['source'].startswith('https') else 'VISUAL GERADO',font=font(26,'m'),fill='#73e7bc')
   ty=wrap(d,item['label'],(tx,295),tw,100);d.text((tx,ty+35),item['description'],font=font(26,'r'),fill='#b7d1c9')
   d.text((tx,845),'CAMADAS  /  COR  /  MOVIMENTO',font=font(23,'m'),fill='#75c8b1')
  else:
   mode=i%3;pw=1120 if item['native'] else 960;ph=pw*9//16
   if mode==0:
    xx=90;yy=(H-ph)//2;tx=xx+pw+80;tw=W-tx-80
   elif mode==1:
    xx=W-pw-90;yy=(H-ph)//2;tx=86;tw=xx-130
   else:
    xx=(W-pw)//2;yy=204;tx=88;tw=1700
   d.text((tx,92 if mode==2 else 235),item['id'].upper()+'  /  COMPONENTE',font=font(23,'m'),fill='#72e6b5')
   if mode==2:
    d.text((tx,128),item['role'],font=font(46),fill='#e9fff4')
    d.text((88,905),('RENDER NATIVO HD' if item['native'] else 'PRÉVIA ORIGINAL 480P')+'  •  '+item['source'][0],font=font(22,'m'),fill='#b9d3c9')
   else:
    ty=wrap(d,item['role'],(tx,315),tw,64);d.text((tx,ty+30),('HD NATIVO' if item['native'] else 'PRÉVIA DE REFERÊNCIA'),font=font(22,'m'),fill='#8ed9bd')
    d.text((tx,810),'TÉCNICA DE MOVIMENTO',font=font(20,'m'),fill='#a1bfb7')
  d.rounded_rectangle((xx-12,yy-12,xx+pw+12,yy+ph+12),radius=18,fill=(0,12,13,190),outline=(117,240,190,120),width=3)
  a.save(base);dx=10 if i%2 else -10
  filt=f"[1:v]fps=30,scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},setsar=1,tpad=stop_mode=clone:stop_duration=1[clip];[0:v][clip]overlay=x='{xx}+({dx})*max(0,1-t/0.23)':y={yy}:eval=frame:shortest=1[out]"
  inp=['-loop','1','-framerate','30','-i',str(base),'-ss',str(item['start']),'-i',str(f)]
 sh([FF,'-hide_banner','-loglevel','error','-y','-filter_complex_threads','1',*inp,'-filter_complex',filt,'-map','[out]','-an','-frames:v',str(n),'-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r','30',str(output)])
 q=probe(output);assert q['streams'][0]['width']==W and q['streams'][0]['height']==H and int(q['streams'][0]['nb_frames'])==n
 print(f"SHOT {i+1:02d}/40 {kind} {'native' if item.get('native') else 'preview'}",flush=True);return output

def cinema_shot(item):
 i=item['index'];kind=item['kind'];n=item['frames'];output=OUT/'shots'/f'{i:02d}.mp4';check=OUT/'shots'/f'{i:02d}.json'
 stamp=hashlib.sha256((json.dumps(item,sort_keys=True)+':cinema-v2.2').encode()).hexdigest()
 if output.exists() and check.exists() and check.read_text()==stamp:
  q=probe(output)
  if int(q['streams'][0]['nb_frames'])==n:print(f'REUSE {i+1:02d}/40',flush=True);return output
 if kind=='title' or (kind=='code' and i%5==0) or (kind=='stock' and i in (11,21)):
  f=shot(item);check.write_text(stamp);return f
 f=pathlib.Path(item['path']);base=OUT/'design'/f'{i:02d}-cinema.png'
 overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay,'RGBA')
 d.rectangle((0,0,W,54),fill=(2,8,10,236));d.rectangle((0,H-68,W,H),fill=(2,8,10,239))
 d.text((40,12),'AXIS  /  MOTION LAB',font=font(22,'m'),fill='#a9f3d1')
 d.text((1500,12),f'DEMONSTRAÇÃO  {i+1:02d}/40',font=font(19,'m'),fill='#d0dfda')
 if kind=='stock':
  label=item['label'];small=item['description']
 else:
  label=item['role'];small=item['id'].upper()+' • '+('RENDER NATIVO HD' if item['native'] else 'PRÉVIA ORIGINAL 480P')
 d.text((40,H-57),label.upper(),font=font(30),fill='#f0fff9')
 d.text((1050,H-49),small,font=font(18,'m'),fill='#b2d9ca')
 d.rectangle((0,H-4,int(W*(i+1)/40),H),fill='#65e1af')
 overlay.save(base)
 # Active camera move varies by shot. Native clip retains its original motion.
 travel=14 if i%2 else -14;zoomw=1952 if i%3==0 else 1984;zoomh=1098 if i%3==0 else 1116
 filt=f"[0:v]fps=30,scale={zoomw}:{zoomh}:force_original_aspect_ratio=increase,crop={W}:{H}:x='(iw-ow)/2+({travel})*sin(PI*t/1.25)':y='(ih-oh)/2',setsar=1,tpad=stop_mode=clone:stop_duration=1[v];[1:v]format=rgba[fg];[v][fg]overlay=0:0:shortest=1[out]"
 sh([FF,'-hide_banner','-loglevel','error','-y','-filter_complex_threads','1','-ss',str(item['start']),'-i',str(f),'-loop','1','-framerate','30','-i',str(base),'-filter_complex',filt,'-map','[out]','-an','-frames:v',str(n),'-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r','30',str(output)])
 q=probe(output);assert q['streams'][0]['width']==W and q['streams'][0]['height']==H and int(q['streams'][0]['nb_frames'])==n
 check.write_text(stamp);print(f'SHOT {i+1:02d}/40 cinema {kind}',flush=True);return output

def audio():
 sr=24000;length=sr*50;mix=array.array('f',[0.0])*length;notes=[48,43,46,41]
 for k in range(length):
  t=k/sr;beat=t/.625;ph=t%.625;bar=int(t/5)%4;f=440*2**((notes[bar]-69)/12)
  env=math.exp(-ph*5);kick=.17*math.sin(2*math.pi*(48*ph+6*(1-math.exp(-ph*28))))*math.exp(-ph*17)
  bass=.085*math.sin(2*math.pi*f*t)*env;pad=.035*(math.sin(2*math.pi*f*2*t)+.5*math.sin(2*math.pi*f*3*t))*(.6+.4*math.sin(.7*t))
  hh=.015*math.sin(2*math.pi*3800*t)*math.exp(-(t%.3125)*75)
  mix[k]=(kick+bass+pad+hh)*min(1,t/0.3,(50-t)/.7)
 names=['impact','whoosh','click','pulse','glitch','tick','riser','swell']
 for i in range(40):
  name='impact' if i%10==0 else names[i%len(names)]
  f=P/'sfx'/('sfx_'+name+'_01.wav')
  with wave.open(str(f)) as w:src=array.array('h',w.readframes(min(w.getnframes(),int(sr*.4))))
  offset=int(i*1.25*sr)
  for j,s in enumerate(src):
   if offset+j<length:mix[offset+j]+=.13*s/32768*(1-j/len(src))
 peak=max(abs(x) for x in mix);g=.72/max(peak,.72);data=array.array('h',(int(max(-1,min(1,x*g))*32767) for x in mix))
 dest=OUT/'score.wav'
 with wave.open(str(dest),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(data.tobytes())
 return dest
def run():
 items=[info(i,*x) for i,x in enumerate(PLAN)]
 assert len(items)==40 and len({x['id'] for x in items if x['kind']=='code'})==30
 if '--smoke' in sys.argv:cinema_shot(items[0]);cinema_shot(items[1]);cinema_shot(items[2]);return
 with concurrent.futures.ThreadPoolExecutor(2) as e:files=list(e.map(cinema_shot,items))
 score=audio();concat=OUT/'concat.txt';concat.write_text('\n'.join("file '"+str(x)+"'" for x in files)+'\n')
 final=P/('axis-50s-v2.mp4' if all(x['native'] for x in items if x['kind']=='code') else 'axis-50s-draft.mp4')
 sh([FF,'-v','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(score),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','-t','50',str(final)])
 q=probe(final);sh([FF,'-v','error','-xerror','-i',str(final),'-f','null','-']);assert abs(float(q['format']['duration'])-50)<.05;assert int(q['streams'][0]['nb_frames'])==1500
 for x in items:
  if 'path' in x:x['path']=str(pathlib.Path(x['path']).relative_to(P))
 manifest=dict(version='2.0',status='internal_technical_showreel',duration=50,shots=40,unique_code_clips=30,stock_or_ai_clips=5,original_title_clips=5,native_code_clips=sum(x['native'] for x in items if x['kind']=='code'),file=final.name,sha256=hashlib.sha256(final.read_bytes()).hexdigest(),probe=q,rights='Internal review; original demo brands, sample text, asset-level rights must be cleared before commercial publication.',items=items)
 (P/'production-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 grid=Image.new('RGB',(1280,760),'#101b1b');d=ImageDraw.Draw(grid)
 for i,t in enumerate([.7,3.1,6.8,10.4,13.8,16.8,20.8,25.7,30.7,35.8,42.0,48.7]):
  im=still(final,t).resize((320,180));xx=i%4*320;yy=i//4*250;grid.paste(im,(xx,yy));d.text((xx+8,yy+185),f'{t:.1f}s',font=font(20,'m'),fill='white')
 grid.save(P/'reel-review.jpg',quality=88)
 print('FINAL '+json.dumps({k:v for k,v in manifest.items() if k!='items'}),flush=True)
if __name__=='__main__':run()
