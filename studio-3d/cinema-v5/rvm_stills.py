import cv2,numpy as np,json,time,pathlib
from neural import P,C,sha,session,img,stats
s=session('rvm')
for id in ['30698466','10375959','36715247','34211767']:
 t=time.time();im=img(P/'assets'/(id+'.jpg'));h,w=im.shape[:2];z=min(1,1080/max(w,h));ww,hh=round(w*z),round(h*z);a=cv2.resize(im,(ww,hh),interpolation=cv2.INTER_AREA).astype(np.float32).transpose(2,0,1)[None]/255
 rec=[np.zeros((1,1,1,1),np.float32) for _ in range(4)]
 fgr,pha,*rec=s.run(None,{'src':np.ascontiguousarray(a),'downsample_ratio':np.array([.5],np.float32),**{f'r{k+1}i':rec[k] for k in range(4)}});m=cv2.resize(pha.squeeze(),(w,h),interpolation=cv2.INTER_LINEAR);assert np.isfinite(m).all() and m.std()>.005
 p=C/(id+'-alpha.png');cv2.imwrite(str(p),np.uint16(np.clip(m,0,1)*65535));j=dict(model='RVM MobileNetV3 still',id=id,sha256=sha(p),stats=stats(m),seconds=time.time()-t);(C/('rvm-'+id+'.json')).write_text(json.dumps(j));print('RVM STILL',json.dumps(j),flush=True)
