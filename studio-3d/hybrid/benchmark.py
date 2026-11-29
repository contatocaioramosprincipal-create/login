import json,sys,statistics
from pathlib import Path
from engine import assemble,sha
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
p=root/'AXIS_Science_in_Motion_01.mp4';bad=root/'AXIS_O_Universo_Dentro_de_Voce.mp4'
cat={'assets':[{'id':'v1','path':p.name,'sha256':sha(p),'status':'candidate','license':'owned','native_height':768},{'id':'v2','path':bad.name,'sha256':sha(bad),'status':'rejected'}]}
(out/'catalog.json').write_text(json.dumps(cat,indent=2));base={'mode':'test','size':[720,1280],'shots':[{'id':'v1','duration':2},{'id':'v1','start':4,'duration':2}]}
for name,r in [('reject-v2',{**base,'shots':[{'id':'v2','duration':2}]}),('reject-production',{**base,'mode':'production','size':[1080,1920]}),('reject-corrupt',base)]:
    c=json.loads(json.dumps(cat))
    if name=='reject-corrupt':c['assets'][0]['sha256']='0'*64
    try:assemble(root,c,r,out/(name+'.mp4'))
    except ValueError as e:print(name,'PASS',e,flush=True)
    else:raise AssertionError(name)
reports=[]
for i in range(10):
    r={**base,'shots':[{'id':'v1','start':i%4,'duration':2},{'id':'v1','start':4+i%2,'duration':2}]};reports.append(assemble(root,cat,r,out/f'bench-{i:02}.mp4'));print(i,reports[-1]['elapsed_s'],flush=True)
summary={'tests_passed':3,'videos':len(reports),'median_s':statistics.median([r['elapsed_s'] for r in reports]),'max_s':max(r['elapsed_s'] for r in reports),'scope':'4s 720p silent test assembly, same candidate reused; not cinematic production benchmark','reports':reports}
(out/'benchmark.json').write_text(json.dumps(summary,indent=2));print({k:v for k,v in summary.items() if k!='reports'})
