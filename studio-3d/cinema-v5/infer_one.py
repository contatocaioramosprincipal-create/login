import pathlib,sys,json,cv2,numpy as np,time,subprocess
from neural import P,C,M,LOCK,sha,session,img,normalized,stats
from PIL import Image
def one(kind,id):
 f=C/(id+('-alpha.png' if kind=='biref' else '-depth.png')); report=C/(kind+'-'+id+'.json')
 if f.exists() and report.exists():print('CACHE',kind,id,flush=True);return
 t=time.time();im=img(P/'assets'/(id+'.jpg'));h,w=im.shape[:2];s=session(kind)
 if kind=='biref':
  raw=s.run(None,{'input_image':normalized(im,1024,1024,cv2.INTER_LINEAR)})[0].squeeze();a=1/(1+np.exp(-np.clip(raw,-60,60)))
 else:
  scale=518/min(w,h);ww=round(w*scale/14)*14;hh=round(h*scale/14)*14;raw=s.run(None,{'pixel_values':normalized(im,ww,hh,cv2.INTER_CUBIC)})[0].squeeze();a=(raw-raw.min())/max(1e-6,raw.max()-raw.min())
 a=cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR);assert np.isfinite(a).all() and a.std()>.005
 cv2.imwrite(str(f),np.uint16(np.clip(a,0,1)*65535));j=dict(model=kind,id=id,stats=stats(a),sha256=sha(f),seconds=round(time.time()-t,2));report.write_text(json.dumps(j));print('INFERENCE',json.dumps(j),flush=True)
def rvm():
 s=session('rvm');cap=cv2.VideoCapture('/workspace/axis100-v2/stock/stock-tablet.mp4');rec=[np.zeros((1,1,1,1),np.float32) for _ in range(4)];seq=[];prev=None;t=time.time()
 for i in range(30):
  ok,b=cap.read()
  if not ok:break
  a=cv2.resize(b,(360,640));src=cv2.cvtColor(a,cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2,0,1)[None]/255;fgr,pha,*rec=s.run(None,{'src':np.ascontiguousarray(src),'downsample_ratio':np.array([.5],np.float32),**{f'r{k+1}i':rec[k] for k in range(4)}});alpha=pha.squeeze();assert np.isfinite(alpha).all();seq.append({'frame':i,'mean':float(alpha.mean()),'temporal_delta':None if prev is None else float(np.abs(alpha-prev).mean()),'state_norms':[float(np.linalg.norm(q)) for q in rec]});prev=alpha.copy()
  if i in (0,10,20,29):cv2.imwrite(str(C/f'rvm-{i:02d}.png'),np.uint8(np.clip(alpha,0,1)*255))
 cap.release();assert len(seq)==30 and any(any(v>0 for v in x['state_norms']) for x in seq)
 (C/'rvm-report.json').write_text(json.dumps({'frames':len(seq),'sequence':seq,'recurrent':True,'seconds':time.time()-t}));print('RVM DONE',len(seq),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='rvm':rvm()
 else:one(sys.argv[1],sys.argv[2])
