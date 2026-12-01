"""Guided soft matte refinement; never promote an unreviewed mask."""
import cv2,numpy as np,pathlib,hashlib,json
from PIL import Image
P=pathlib.Path(__file__).parent
def guided_alpha(rgb,alpha,r=8,eps=0.0025):
    a=np.clip(alpha.astype(np.float32),0,1); g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    box=lambda x:cv2.boxFilter(x,cv2.CV_32F,(r*2+1,r*2+1),normalize=True)
    mg,ma=box(g),box(a);v=box(g*g)-mg*mg;cov=box(g*a)-mg*ma
    A=cov/(v+eps);B=ma-A*mg;q=np.clip(box(A)*g+box(B),0,1)
    # Preserve stable regions and soft detail; refine only uncertainty band.
    u=np.clip(4*a*(1-a),0,1)
    q=a*(1-u*.65)+q*u*.65
    q[a<=.005]=0;q[a>=.995]=1
    return np.clip(q,0,1)
def foreground_color(rgb,a):
    # Nearest confident foreground guides edge color, with bounded correction.
    core=(a>=.94).astype(np.uint8)
    if not core.any():return rgb.copy()
    mask=(1-core).astype(np.uint8)
    dist,labels=cv2.distanceTransformWithLabels(mask,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    lut=np.zeros((int(labels.max())+1,3),np.uint8);lut[labels[core>0]]=rgb[core>0]
    near=lut[labels];w=(np.clip(1-a,0,1)*np.clip((12-dist)/12,0,1)*.65)[...,None]
    return np.uint8(np.clip(rgb*(1-w)+near*w,0,255))
def premultiply_warp(rgb,a,mat,wh):
    pre=np.dstack([rgb.astype(np.float32)*(a[...,None]),a*255])
    w=cv2.warpAffine(pre,mat,wh,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    alpha=np.clip(w[:,:,3:]/255,0,1)
    return np.uint8(np.clip(w[:,:,:3]/np.maximum(alpha,1e-6),0,255)),alpha[:,:,0]
def run():
    out=P/'refined';out.mkdir(exist_ok=True);rows=[]
    for f in sorted((P/'cache').glob('*-alpha.png')):
        id=f.stem.replace('-alpha','');src=P/'assets'/(id+'.jpg')
        if not src.exists():continue
        rgb=np.array(Image.open(src).convert('RGB'));a=cv2.imread(str(f),cv2.IMREAD_UNCHANGED).astype(np.float32)/65535
        assert rgb.shape[:2]==a.shape and np.isfinite(a).all()
        q=guided_alpha(rgb,a);colors=foreground_color(rgb,q)
        m=out/(id+'-alpha.png');c=out/(id+'-rgba.png')
        cv2.imwrite(str(m),np.uint16(q*65535));Image.fromarray(np.dstack([colors,np.uint8(q*255)])).save(c)
        assert (q[a<=.005]==0).all() and (q[a>=.995]==1).all() and np.isfinite(q).all()
        rows.append(dict(id=id,mean_alpha_delta=float(np.abs(q-a).mean()),uncertain_pixels=int(((q>.05)&(q<.95)).sum()),source_sha=hashlib.file_digest(f.open('rb'),'sha256').hexdigest(),mask_sha=hashlib.file_digest(m.open('rb'),'sha256').hexdigest(),rgba_sha=hashlib.file_digest(c.open('rb'),'sha256').hexdigest(),status='candidate'))
        print('REFINED',id,rows[-1]['mean_alpha_delta'],flush=True)
    (out/'report.json').write_text(json.dumps(rows,indent=2));return rows
if __name__=='__main__':run()
