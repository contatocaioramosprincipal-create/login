"""Temporal exposure of the complete RGB scene in linear light."""
import numpy as np
L=np.arange(256,dtype=np.float32)/255
LIN=np.where(L<=.04045,L/12.92,((L+.055)/1.055)**2.4)
Q=np.arange(65536,dtype=np.float32)/65535
SRGB=np.rint(np.clip(np.where(Q<=.0031308,Q*12.92,1.055*Q**(1/2.4)-.055),0,1)*255).astype(np.uint8)
PRESETS={'preview':(90,2),'production':(180,4),'cinema':(180,8),'cinema16':(180,16)}
def exposure(render,frame,frames,angle=180,samples=8):
    if not (0<=angle<=360 and isinstance(samples,int) and 1<=samples<=32 and frames>=1):raise ValueError('invalid exposure')
    if samples==1 or angle==0:return render(float(frame))
    acc=None
    for s in range(samples):
        t=min(frames-1,max(0,frame+((s+.5)/samples-.5)*angle/360))
        img=render(t)
        if img.dtype!=np.uint8 or img.ndim!=3 or img.shape[-1]!=3:raise ValueError('RGB8 required')
        lin=LIN[img]
        if acc is None:acc=lin
        else:acc+=lin
    return SRGB[np.rint(np.clip(acc/samples,0,1)*65535).astype(np.uint16)]
