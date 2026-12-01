"""Export verified V4 pilot clips to the existing AXIS Hybrid candidate schema."""
import hashlib,json,sys
from pathlib import Path

def export(root):
    root=Path(root).resolve()
    report=json.loads((root/'report.json').read_text())
    if report.get('test_mode') is not True:raise ValueError('candidate only')
    assets=[];seen=set()
    for item in report['scenes']:
        p=(root/item['path']).resolve();id='v4-'+item['id']
        if not p.is_relative_to(root) or id in seen or not p.is_file():raise ValueError('invalid candidate')
        with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        if sha!=item['sha256'] or item['status']!='candidate':raise ValueError('invalid candidate evidence')
        seen.add(id);assets.append({'id':id,'path':p.name,'sha256':sha,'status':'candidate','source':{'engine':'AXIS Cinema V4','source_template':item['id']},'native_height':item['dimensions'][1],'native_width':item['dimensions'][0],'fps':item['fps'],'duration':item['seconds'],'license':'review_required','matte':item['matte'],'depth':item['depth']})
    return {'schema_version':1,'assets':assets,'production_gate':'HOLD','engine':'axis-cinema-v4'}
if __name__=='__main__':
    print(json.dumps(export(sys.argv[1]),ensure_ascii=False,indent=2))
