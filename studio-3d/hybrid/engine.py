import hashlib,json,subprocess,tempfile,time,sys,math
from pathlib import Path

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(*args):return subprocess.check_output(args,stderr=subprocess.PIPE,text=True)
def probe(p):return json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)))
def assemble(root,catalog,recipe,out):
    root=root.resolve(); t=time.monotonic(); mode=recipe.get('mode','production'); w,h=recipe.get('size',[1080,1920]); by={a['id']:a for a in catalog['assets']}; cuts=[]; total=0
    if mode not in ('test','production') or (w,h) not in ((720,1280),(1080,1920),(2160,3840)) or (mode=='production' and h<1920):raise ValueError('invalid mode or size')
    if len(by)!=len(catalog['assets']) or not 1<=len(recipe['shots'])<=60:raise ValueError('invalid catalog or shots')
    for s in recipe['shots']:
        a=by[s['id']]; p=(root/a['path']).resolve()
        if not p.is_relative_to(root) or not p.is_file() or sha(p)!=a['sha256']:raise ValueError('asset missing or corrupt')
        if a['status']=='rejected':raise ValueError('rejected asset')
        v=probe(p); stream=next(x for x in v['streams'] if x['codec_type']=='video')
        if mode=='production':
            if a['status']!='gold' or not all(a.get(k) for k in ('visual_review','anatomy_review','rights_review','source')):raise ValueError('not gold')
            if a.get('license') not in ('owned','licensed','CC0-1.0','CC-BY-4.0') or (a['license']=='CC-BY-4.0' and not a.get('attribution')):raise ValueError('rights missing')
            if min(a.get('native_height',0),stream['height'])<h:raise ValueError('native resolution insufficient')
        start=float(s.get('start',0)); length=float(s['duration'])
        if not all(map(math.isfinite,(start,length))) or start<0 or length<=0 or start+length>float(v['format']['duration'])+.01:raise ValueError('invalid trim')
        total+=length; cuts.append((p,start,length))
    if total>180 or out.exists():raise ValueError('duration or output conflict')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp=Path(td); names=[]
        for i,(p,start,length) in enumerate(cuts):
            q=tmp/f'{i:03}.mp4';names.append(q.name)
            run('ffmpeg','-nostdin','-v','error','-y','-ss',str(start),'-i',str(p),'-t',str(length),'-an','-vf',f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(q))
        lst=tmp/'list.txt';lst.write_text(''.join(f'file {n}\n' for n in names)); final=tmp/'final.mp4'
        run('ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','1','-i',str(lst),'-c:v','copy','-movflags','+faststart',str(final))
        run('ffmpeg','-nostdin','-v','error','-xerror','-i',str(final),'-f','null','-')
        actual=float(probe(final)['format']['duration'])
        if abs(actual-total)>.25:raise ValueError('duration mismatch')
        final.replace(out)
    report={'mode':mode,'duration_s':actual,'elapsed_s':round(time.monotonic()-t,3),'size':[w,h],'sha256':sha(out),'bytes':out.stat().st_size,'reused_seconds':total,'credits':sorted({by[s['id']]['attribution'] for s in recipe['shots'] if by[s['id']].get('attribution')}),'technical_decode':'passed','visual_quality':'not inferred from decode'}
    out.with_suffix('.report.json').write_text(json.dumps(report,indent=2));return report
if __name__=='__main__':
    root,cat,recipe,out=map(Path,sys.argv[1:]);print(json.dumps(assemble(root,json.loads(cat.read_text()),json.loads(recipe.read_text()),out),indent=2))
