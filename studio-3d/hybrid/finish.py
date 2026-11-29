import json,sys,tempfile,time,math
from pathlib import Path
from engine import assemble,sha,probe,run

def finish(root,catalog,recipe,out):
    root=root.resolve();out=out.resolve();t=time.monotonic()
    if out.exists():raise ValueError('output exists')
    mode=recipe.get('mode','production'); by={a['id']:a for a in catalog['assets']}
    def asset(id,kind):
        a=by[id];p=(root/a['path']).resolve()
        if a.get('kind')!=kind or not p.is_relative_to(root) or not p.is_file() or sha(p)!=a['sha256'] or a.get('status')=='rejected':raise ValueError('invalid media asset')
        if mode=='production' and (a.get('status')!='gold' or not a.get('rights_review') or not a.get('source') or a.get('license') not in ('owned','licensed','CC0-1.0','CC-BY-4.0') or (a.get('license')=='CC-BY-4.0' and not a.get('attribution')) or (kind=='voice' and not a.get('voice_consent_review'))):raise ValueError('unapproved audio or captions')
        return p,a
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp=Path(td);visual=tmp/'visual.mp4';final=tmp/'final.mp4';report=assemble(root,catalog,recipe,visual);d=report['duration_s'];args=['ffmpeg','-nostdin','-v','error','-y','-i',str(visual)];filters=[];labels=[];credits=set(report['credits']);i=1
        for kind,volume in [('voice',1.0),('music',0.15),('sfx',0.35)]:
            if kind not in recipe:continue
            p,a=asset(recipe[kind],kind);args+=['-i',str(p)];label=f'a{i}';filters.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={volume},apad,atrim=duration={d}[{label}]');labels.append(f'[{label}]');i+=1
            if a.get('attribution'):credits.add(a['attribution'])
        captions=recipe.get('captions');subidx=None
        if captions:
            p,a=asset(captions,'captions');args+=['-i',str(p)];subidx=i
            if a.get('attribution'):credits.add(a['attribution'])
        if labels:
            filters.append(''.join(labels)+f'amix=inputs={len(labels)}:duration=longest:normalize=0,alimiter=limit=0.9[mix]');args+=['-filter_complex',';'.join(filters)]
        args+=['-map','0:v:0','-c:v','copy']
        if labels:args+=['-map','[mix]','-c:a','aac','-b:a','192k']
        if subidx is not None:args+=['-map',f'{subidx}:s:0','-c:s','mov_text','-metadata:s:s:0','language=por']
        args+=['-t',str(d),'-movflags','+faststart',str(final)];run(*args);run('ffmpeg','-nostdin','-v','error','-xerror','-i',str(final),'-f','null','-');p=probe(final);types=[s['codec_type'] for s in p['streams']]
        if abs(float(p['format']['duration'])-d)>.25 or (labels and 'audio' not in types) or (captions and 'subtitle' not in types):raise ValueError('failed stream validation')
        final.replace(out)
    report.update({'elapsed_s':round(time.monotonic()-t,3),'sha256':sha(out),'bytes':out.stat().st_size,'streams':types,'credits':sorted(credits),'captions':'selectable' if captions else 'none','scope':'technical validation only'});out.with_suffix('.report.json').write_text(json.dumps(report,indent=2));return report
if __name__=='__main__':
    root,cat,recipe,out=map(Path,sys.argv[1:]);print(json.dumps(finish(root,json.loads(cat.read_text()),json.loads(recipe.read_text()),out),indent=2))
