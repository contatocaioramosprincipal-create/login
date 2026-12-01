import pathlib,json,time,subprocess,hashlib,sys,cv2,numpy as np
from shutter import exposure,PRESETS
import cinema
P=pathlib.Path(__file__).parent;O=P/'out';O.mkdir(exist_ok=True)
# Use existing V5 photograph, neural mask and scene layout; no fake model inference.
def exact_text(bg,layer,x,y,u,amp=130,direction=1,center=False):
 if center:x-=layer.shape[1]//2
 x=int(x+direction*amp*(1-cinema.outc(u/.38)))
 cinema.overlay(bg,layer,x,y)
cinema.blurred_text=exact_text
def run():
 style='human';idx=1;scene=cinema.PLANS[style][idx];N=72;ctx=cinema.prep(style,idx,*scene)
 reports=[]
 for mode,angle,samples in [('sharp',0,1),('cinema',180,8)]:
  dest=O/('motion-'+mode+'.mp4');t=time.monotonic()
  cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-an','-c:v','libx264','-preset','ultrafast','-threads','2','-crf','19','-pix_fmt','yuv420p',str(dest)]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  try:
   for k in range(N):proc.stdin.write(exposure(lambda z:cinema.frame(ctx,z,N),k,N,angle,samples).tobytes())
   proc.stdin.close();assert proc.wait()==0
  except BaseException:proc.kill();proc.wait();raise
  subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
  q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=width,height,avg_frame_rate,nb_frames','-of','json',str(dest)]))
  v=q['streams'][0];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',N)
  reports.append(dict(mode=mode,samples=samples,angle=angle,sha256=hashlib.file_digest(dest.open('rb'),'sha256').hexdigest(),probe=q,elapsed_s=time.monotonic()-t))
  print('RENDER',reports[-1],flush=True)
 (O/'motion-report.json').write_text(json.dumps(reports,indent=2))
if __name__=='__main__':run()
