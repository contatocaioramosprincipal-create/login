import cv2,numpy as np,math,pathlib,subprocess,json,hashlib
from PIL import Image,ImageDraw
P=pathlib.Path(__file__).parent;O=P/'out'
NAMES=['dissolve','wipe-left','wipe-right','wipe-up','wipe-down','iris','diagonal','push-left','push-right','zoom','defocus','shutter','split-center','luminance','light-leak']
cv2.setNumThreads(2)
def mix(a,b,t):return cv2.addWeighted(a,1-t,b,t,0)
def transition(a,b,t,name):
 if t<=0:return a.copy()
 if t>=1:return b.copy()
 h,w=a.shape[:2];e=t*t*(3-2*t);x=np.linspace(0,1,w,dtype=np.float32)[None,:];y=np.linspace(0,1,h,dtype=np.float32)[:,None]
 if name=='dissolve':return mix(a,b,e)
 if name in ['push-left','push-right']:
  n=int(w*e)
  return np.concatenate((a[:,n:],b[:,:n]),axis=1) if name=='push-left' else np.concatenate((b[:,w-n:],a[:,:w-n]),axis=1)
 if name=='zoom':
  z=1+.12*math.sin(math.pi*t);m=cv2.getRotationMatrix2D((w/2,h/2),0,z);return cv2.warpAffine(mix(a,b,e),m,(w,h),borderMode=cv2.BORDER_REFLECT_101)
 if name=='defocus':
  return cv2.GaussianBlur(mix(a,b,e),(0,0),max(.1,8*math.sin(math.pi*t)))
 if name=='light-leak':
  v=mix(a,b,e);glow=np.uint8(np.clip((1-np.abs(x-e)*4)*32*math.sin(math.pi*t),0,32));return cv2.add(v,np.broadcast_to(glow[:,:,None],v.shape).copy())
 if name=='wipe-left':q=x
 elif name=='wipe-right':q=1-x
 elif name=='wipe-up':q=y
 elif name=='wipe-down':q=1-y
 elif name=='iris':q=np.sqrt((x-.5)**2+(y-.5)**2)/.7072
 elif name=='diagonal':q=(x+y)/2
 elif name=='shutter':q=(x*6)%1
 elif name=='split-center':q=abs(x-.5)*2
 elif name=='luminance':q=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
 else:raise ValueError(name)
 alpha=np.clip((e-q)*40+.5,0,1)
 alpha=np.broadcast_to(alpha,(h,w))[:,:,None]
 return np.uint8(a*(1-alpha)+b*alpha)
def test():
 a=np.zeros((180,320,3),np.uint8);a[:]=[24,55,19];cv2.circle(a,(100,80),40,(255,230,60),-1);b=np.zeros_like(a);b[:]=[160,85,20];cv2.rectangle(b,(140,45),(250,145),(50,200,250),-1)
 hs=[]
 for name in NAMES:
  assert np.array_equal(transition(a,b,0,name),a) and np.array_equal(transition(a,b,1,name),b)
  v=transition(a,b,.36,name);assert v.shape==a.shape and v.dtype==a.dtype;hs.append(hashlib.sha256(v.tobytes()).hexdigest())
 assert len(set(hs))==15
 print('15 transition families passed endpoint and uniqueness tests',flush=True)
def film(style):
 src=O/f'AXIS_V5_{style.upper()}.mp4';dst=O/f'AXIS_V5_{style.upper()}_CUTS.mp4'
 report=json.loads((O/(style+'-report.json')).read_text());frames=[int(x['frames']) for x in report['scenes']];boundaries=np.cumsum(frames)[:-1].tolist()
 chosen={'human':['dissolve','iris','wipe-left','defocus','diagonal','push-right','luminance','zoom','light-leak'],'product':['wipe-up','push-left','split-center','shutter','wipe-right','zoom','wipe-down','iris','dissolve'],'intelligence':['diagonal','light-leak','wipe-down','push-left','shutter','split-center','defocus','luminance','zoom']}[style]
 plan=dict(zip(boundaries,chosen));cap=cv2.VideoCapture(str(src));cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60','-i','-','-i',str(src),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','19','-threads','2','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(dst.with_suffix('.tmp.mp4'))]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE);i=0;prev=None;start=-999;name=None;last=None;count=0
 try:
  while True:
   ok,b=cap.read()
   if not ok:break
   if i in plan:start=i;name=plan[i];last=prev.copy();count+=1
   v=transition(last,b,(i-start+1)/8,name) if i-start<8 else b
   p.stdin.write(v.tobytes());prev=b;i+=1
  p.stdin.close();err=p.stderr.read();assert p.wait()==0,err.decode()
 except BaseException:p.kill();p.wait();raise
 cap.release();assert i==720 and count==9
 temp=dst.with_suffix('.tmp.mp4');subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(temp),'-f','null','-'],check=True);temp.replace(dst)
 q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,avg_frame_rate,nb_frames','-of','json',str(dst)]))
 assert int(q['streams'][0]['nb_frames'])==720 and q['streams'][0]['avg_frame_rate']=='60/1' and abs(float(q['format']['duration'])-12)<.05
 report['transitions']=[{'at_frame':int(b),'family':n,'frames':8}for b,n in plan.items()];report['original_file']=report['file'];report['file']=dst.name;report['sha256']=hashlib.file_digest(dst.open('rb'),'sha256').hexdigest();report['probe']=q;(O/(style+'-cuts-report.json')).write_text(json.dumps(report,indent=2));print('CUTS',style,q['format'],flush=True)
if __name__=='__main__':
 import sys
 test()
 for style in sys.argv[1:]:film(style)
