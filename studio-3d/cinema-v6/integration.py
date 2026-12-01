"""V6 integration proof: generated assets, refined matte, animated Blender, native Remotion and full-scene shutter test."""
import cv2,numpy as np,pathlib,math,subprocess,json,hashlib,concurrent.futures,time
from PIL import Image
import cinema
P=pathlib.Path(__file__).parent;O=P/'out';W,H,FPS=1920,1080,60
cv2.setNumThreads(1)
def image(p):return np.asarray(Image.open(p).convert('RGB'))
def fit(p,w=W,h=H):return cinema.cover(image(p),w,h)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def write_clip(id,n,fn):
 dst=O/f'integration-{id:02}.mp4';tmp=dst.with_suffix('.tmp.mp4')
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
 try:
  for i in range(n):p.stdin.write(np.ascontiguousarray(fn(i)).tobytes())
  p.stdin.close();assert p.wait()==0
 except BaseException:p.kill();p.wait();raise
 tmp.replace(dst);print('INTEGRATION SHOT',id,n,flush=True);return dst
def decoded(path,n):
 cap=cv2.VideoCapture(str(path));a=[]
 for i in range(n):
  ok,b=cap.read();assert ok,(path,i);a.append(b)
 cap.release()
 return a
def text(s,size=94,c=(240,255,247),k='b'):return cinema.text(s,size,c,k)
def put(b,t,x,y,op=1):cinema.overlay(b,t,x,y,op)
def grad(b,direction='bottom',s=.6):return cinema.shadow_gradient(b,direction,s)
def pose(i,n):u=i/max(1,n-1);return u,float(cinema.ease(u)),float(cinema.outc(u))
def make_scene(id,n):
 if id==2:
  # Full 8-sample whole-scene shutter, rendered from original V5 photograph + neural matte.
  return write_clip(id,n,lambda k:cv2.cvtColor(sharp[k],cv2.COLOR_BGR2RGB))
 if id==3:
  # Every Blender frame retained; no repeats or interpolation. 960x540 asset embedded in FHD canvas.
  frames=decoded(O/'blender-product.mp4',n);title=text('ENGENHARIA',78);sub=text('BLENDER / CYCLES',24,(177,255,215),'m')
  def f(k):
   b=np.full((H,W,3),(5,17,15),np.uint8);q=cv2.cvtColor(frames[k],cv2.COLOR_BGR2RGB);cinema.paste(b,q,820,270);put(b,title,75,345);put(b,sub,80,475);return b
  return write_clip(id,n,f)
 if id==7:
  # Native 1080p60 adapted original Remotion component (from V5, preserved).
  frames=decoded(pathlib.Path('/workspace/axis-cinema-v5/out/axis-049-v5.mp4'),n)
  return write_clip(id,n,lambda k:cv2.cvtColor(frames[k],cv2.COLOR_BGR2RGB))
 if id==6:
  # Refined human matte and Blender world preview behind independently moving typography.
  bg=fit(P/'worlds'/'executive.png');bg=grad(bg,'left',.7)
  rgba=np.asarray(Image.open(P/'refined'/'30698466-rgba.png').convert('RGBA'));ys,xs=np.where(rgba[:,:,3]>12);rgba=rgba[ys.min():ys.max()+1,xs.min():xs.max()+1];s=min(1050/rgba.shape[0],1140/rgba.shape[1]);rgba=cv2.resize(rgba,(round(rgba.shape[1]*s),round(rgba.shape[0]*s)),interpolation=cv2.INTER_AREA)
  title=text('CONFIANÇA',150,(177,255,215));small=text('TECNOLOGIA A SERVIÇO DE PESSOAS',29,(245,255,249),'m')
  def f(k):
   u,e,a=pose(k,n);b=cinema.warp(bg,1.04+.04*e,-26*e);put(b,title,550-int(170*(1-a)),280);put(b,rgba,1000+int(30*e),H-rgba.shape[0]);put(b,small,90,930);return b
  return write_clip(id,n,f)
 layouts={
  1:('1181248.jpg',None,'PRECISÃO','O MOVIMENTO COMEÇA NO DETALHE'),
  4:('34211767.jpg','executive.png','AMBIENTES','DA IDEIA AO ESPAÇO'),
  5:('29645172.jpg','product.png','MATERIAL','LUZ / FORMA / TEXTURA'),
  8:('29253513.jpg','architecture.png','PERSPECTIVA','CAMADAS EM MOVIMENTO'),
  9:('6193657.jpg','server.png','SISTEMAS','UM FLUXO INTEGRADO'),
  10:('35058619.jpg','glass.png','AXIS','INTELIGÊNCIA EM MOVIMENTO')
 }
 photo,gen,label,desc=layouts[id];base=fit(P/'assets'/photo);bkg=grad(base,'bottom',.78);title=text(label,148 if id!=10 else 228);sub=text(desc,26,(177,255,215),'m')
 if id in (5,8):
  maxw=870 if id==5 else 770
  for size in range(140,39,-4):
   title=text(label,size)
   if title.shape[1]<=maxw:break
 panel=None
 if gen:
  p=P/'generated'/gen
  panel=image(p);s=min(1000/panel.shape[1],620/panel.shape[0],1);panel=cv2.resize(panel,(round(panel.shape[1]*s),round(panel.shape[0]*s)),interpolation=cv2.INTER_AREA)
 def f(k):
  u,e,a=pose(k,n)
  if id==1:
   b=cinema.warp(bkg,1.035+.065*e,30*e,-12*e);put(b,title,85-int(160*(1-a)),740);put(b,sub,90,928)
  elif id==4:
   b=cinema.warp(grad(base,'left',.8),1.025+.025*e,12*e);put(b,title,82,180+int(60*(1-a)));put(b,sub,90,335)
   cinema.paste(b,panel,850+int(40*(1-a)),365);cv2.line(b,(850,340),(1800,340),(177,255,215),3)
  elif id==5:
   b=np.full((H,W,3),(5,17,15),np.uint8);cinema.paste(b,cinema.cover(base,840,1080),0,0);cinema.paste(b,panel,940,130+int(40*(1-a)));put(b,title,930,715);put(b,sub,935,895)
  elif id==8:
   b=cinema.warp(grad(base,'bottom',.85),1.04+.035*e,-15*e);cinema.paste(b,panel,130,160);put(b,title,1100-int(120*(1-a)),710);put(b,sub,1105,880)
  elif id==9:
   b=cinema.warp(grad(base,'right',.8),1.03+.04*e,-15*e);cinema.paste(b,panel,960,190);put(b,title,100,760);put(b,sub,105,925)
  else:
   b=cinema.warp(grad(base,'bottom',.90),1.025+.025*e,10*e);b=cinema.dim(b,.55);cinema.paste(b,panel,1100,130);put(b,title,100,340);put(b,sub,110,685);cv2.line(b,(110,650),(110+int(730*a),650),(177,255,215),4)
  return b
 return write_clip(id,n,f)
if __name__=='__main__':
 # decode each of the 72 frames once; actual original Remotion component and Blender input in final film
 sharp=decoded(O/'motion-cinema.mp4',72)
 lengths=[54,72,24,78,78,72,72,78,90,102];assert sum(lengths)==720
 with concurrent.futures.ThreadPoolExecutor(3) as e:files=list(e.map(lambda x:make_scene(*x),enumerate(lengths,1)))
 lst=O/'integration.txt';lst.write_text(''.join("file '"+str(x)+"'\n"for x in files))
 audio=cinema.soundtrack('human')
 dest=O/'V6_INTEGRATION.mp4'
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(lst),'-i',str(audio),'-c:v','copy','-c:a','aac','-b:a','160k','-t','12','-movflags','+faststart',str(dest)],check=True)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
 q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=width,height,avg_frame_rate,nb_frames','-of','json',str(dest)]));assert q['streams'][0]['nb_frames']=='720' and q['streams'][0]['avg_frame_rate']=='60/1' and abs(float(q['format']['duration'])-12)<.05
 report={'file':dest.name,'sha256':sha(dest),'probe':q,'lengths':lengths,'sources':['existing V5 high-res photos','ComfyUI Wan generated image panels','refined V5 neural matte','24 animated Blender frames','72 original Remotion V5 frames','72 full-scene 8-sample shutter frames'],'limitations':['candidate integration demonstration, not a premium or commercial film','full scene blur only on shot 2','Blender asset 960x540 and generated panels below 1080p embedded in 1080p canvas','no full-frame 3D render for all scenes','no original 100/100 approval']}
 (O/'integration-report.json').write_text(json.dumps(report,indent=2));print('INTEGRATION DONE',q,flush=True)
