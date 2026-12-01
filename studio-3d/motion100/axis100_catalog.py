import json,hashlib,pathlib,subprocess,sys
from pathlib import Path
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def catalog(root):
    root=root.resolve(); s=json.loads((root/'selection-30.json').read_text()); assets=[]; missing=[]
    logs={}
    for p in root.glob('native-*.jsonl'):
        for l in p.read_text().splitlines():
            x=json.loads(l)
            if x.get('ok'):logs[x['id']]=x
    ids=set()
    for x in s['items']:
        id=x['id']
        if id in ids or not __import__('re').fullmatch(r'axis-\d{3}',id):raise ValueError('duplicate/invalid id')
        ids.add(id); l=logs.get(id);p=(root/'masters'/(id+'.mp4')).resolve()
        if not l or not p.is_file():missing.append(id);continue
        if not p.is_relative_to(root) or digest(p)!=l['sha256']:raise ValueError('native file hash mismatch: '+id)
        q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]));v=next(y for y in q['streams'] if y['codec_type']=='video')
        if (v['width'],v['height'],v['avg_frame_rate'])!=(1280,720,'30/1') or not l.get('native') or l['source']!=x['source']:raise ValueError('native evidence mismatch: '+id)
        assets.append(dict(id=id,path=str(p.relative_to(root)).replace('\\','/'),sha256=l['sha256'],status='candidate',source={'repo':x['source'][0],'path':x['source'][1],'git_blob':x['source'][2]},native_height=v['height'],native_width=v['width'],fps=30,duration=float(q['format']['duration']),role=x['role'],license='review_required',review_scope='two preview frames plus technical decode; no clinical or commercial approval',r2_key='renders/axis100-production-v2/'+id+'.mp4',frame_range=l.get('frameRange')))
    return dict(schema_version=1,library='AXIS Motion100 v2',assets=assets,missing=missing,production_gate='HOLD: candidate assets are never promoted automatically')
if __name__=='__main__':
    root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.write_text(json.dumps(catalog(root),ensure_ascii=False,indent=2));print(json.dumps({'catalog':str(out),'assets':len(json.loads(out.read_text())['assets']),'missing':json.loads(out.read_text())['missing']}))
