import cv2,numpy as np,onnxruntime as ort,pathlib,json,hashlib,time
from PIL import Image
P=pathlib.Path(__file__).parent; C=P/'cache';C.mkdir(exist_ok=True);M=P/'models'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
LOCK={'depth':'afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c','biref':'5600024376f572a557870a5eb0afb1e5961636bef4e1e22132025467d0f03333','rvm':'88d4531297118f595bf2fd60f6f566aec2e559393802d1f436c380f0cbbd2828'}
def session(name):
 f=M/(name+'.onnx');assert sha(f)==LOCK[name];o=ort.SessionOptions();o.intra_op_num_threads=3;o.inter_op_num_threads=1;return ort.InferenceSession(str(f),sess_options=o,providers=['CPUExecutionProvider'])
def img(p):return np.asarray(Image.open(p).convert('RGB'))
def normalized(im,w,h,method):
 a=cv2.resize(im,(w,h),interpolation=method).astype(np.float32)/255
 a=(a-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32);return np.ascontiguousarray(a.transpose(2,0,1)[None])
def stats(a):return {'min':float(a.min()),'max':float(a.max()),'mean':float(a.mean()),'std':float(a.std()),'finite':bool(np.isfinite(a).all())}
def run():
 catalog=json.loads((P/'catalog.json').read_text())['assets'];r=[]
 s=session('biref')
 for x in [i for i in catalog if i['category']=='human'][:7]:
  t=time.time();im=img(P/x['path']);h,w=im.shape[:2];raw=s.run(None,{'input_image':normalized(im,1024,1024,cv2.INTER_LINEAR)})[0].squeeze();a=1/(1+np.exp(-np.clip(raw,-60,60)));a=cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR);assert np.isfinite(a).all() and .001<a.mean()<.95
  dest=C/(x['id']+'-alpha.png');cv2.imwrite(str(dest),np.uint16(np.clip(a,0,1)*65535));j={'model':'BiRefNet_lite','id':x['id'],'stats':stats(a),'sha256':sha(dest),'seconds':round(time.time()-t,2)};r.append(j);print(json.dumps(j),flush=True)
 del s
 s=session('depth')
 for x in catalog:
  t=time.time();im=img(P/x['path']);h,w=im.shape[:2];scale=518/min(w,h);ww=round(w*scale/14)*14;hh=round(h*scale/14)*14;raw=s.run(None,{'pixel_values':normalized(im,ww,hh,cv2.INTER_CUBIC)})[0].squeeze();a=(raw-raw.min())/max(1e-6,raw.max()-raw.min());a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC);assert np.isfinite(a).all() and a.std()>.005
  dest=C/(x['id']+'-depth.png');cv2.imwrite(str(dest),np.uint16(np.clip(a,0,1)*65535));j={'model':'Depth Anything V2 Small','id':x['id'],'stats':stats(a),'sha256':sha(dest),'seconds':round(time.time()-t,2)};r.append(j);print(json.dumps(j),flush=True)
 del s
 s=session('rvm');cap=cv2.VideoCapture('/workspace/axis100-v2/stock/stock-tablet.mp4');rec=[np.zeros((1,1,1,1),np.float32) for _ in range(4)];seq=[];start=time.time();prev=None
 for i in range(30):
  ok,b=cap.read()
  if not ok:break
  a=cv2.resize(b,(360,640));src=cv2.cvtColor(a,cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2,0,1)[None]/255;feed={'src':np.ascontiguousarray(src),'downsample_ratio':np.array([.5],np.float32),**{f'r{k+1}i':rec[k] for k in range(4)}};fgr,pha,*rec=s.run(None,feed);alpha=pha.squeeze();assert np.isfinite(alpha).all();seq.append({'frame':i,'alpha_mean':float(alpha.mean()),'temporal_abs_delta':None if prev is None else float(np.abs(alpha-prev).mean()),'state_norms':[float(np.linalg.norm(q)) for q in rec]});prev=alpha.copy()
  if i in (0,10,20,29):cv2.imwrite(str(C/f'rvm-{i:02d}.png'),np.uint8(np.clip(alpha,0,1)*255))
 cap.release();assert len(seq)==30 and any(any(v>0 for v in x['state_norms']) for x in seq)
 r.append({'model':'RVM MobileNetV3','frames':len(seq),'recurrent':True,'seconds':round(time.time()-start,2),'sequence':seq});(P/'neural-report.json').write_text(json.dumps({'weights':LOCK,'inference':r,'commercial_gate':'HOLD; model and asset license review pending'},indent=2));print('NEURAL DONE',flush=True)
if __name__=='__main__':run()
