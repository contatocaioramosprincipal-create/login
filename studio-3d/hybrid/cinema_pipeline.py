"""Adapter to AXIS Hybrid Studio finish.py. Never auto-promote a technical pass."""
import hashlib, json, math, sys
from pathlib import Path
WEIGHTS=dict(realism=20,art=15,motion=15,lighting=10,composition=10,sound=10,voice=10,editing=5,color=5)
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def preflight(recipe,plan):
    if plan.get('status')!='DRAFT' or plan.get('paid_generation') is not False:raise ValueError('director plan or cost policy invalid')
    fps=plan.get('fps'); shots=plan.get('shots',[]); cuts=recipe.get('shots',[])
    if fps not in (24,25,30,48,60) or len(shots)!=len(cuts) or not shots:raise ValueError('plan mismatch')
    end=0
    for s,c in zip(shots,cuts):
        if s.get('frame_in')!=end or type(s.get('frame_out'))!=int or s['frame_out']<=end:raise ValueError('non-contiguous plan')
        if not all(s.get(k) for k in ('visual','camera','sound_cue')) or s.get('id')!=c.get('director_shot'):raise ValueError('shot not bound to director')
        duration=float(c['duration']); expected=(s['frame_out']-end)/fps
        if not math.isfinite(duration) or abs(duration-expected)>1/fps:raise ValueError('duration mismatch')
        end=s['frame_out']
    if end!=plan.get('frames'):raise ValueError('total mismatch')
    return True

def assemble_candidate(root,catalog,recipe,plan,out,finisher=None):
    preflight(recipe,plan)
    if finisher is None:
        from finish import finish as finisher
    out=Path(out)
    if out.parent.name!='review_candidates':raise ValueError('output must be in review_candidates')
    report=finisher(Path(root),catalog,recipe,out)
    receipt={'status':'HOLD','technical':report,'artifact_sha256':sha(out),'plan_sha256':hashlib.sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest(),'medical':plan.get('medical',True),'voice_expected':bool(recipe.get('voice')),'reason':'full visual/audio and rights review required'}
    out.with_suffix('.cinema.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    return receipt

def review(out,review_data):
    out=Path(out); receipt=read(out.with_suffix('.cinema.json')); checks=['full_decode','full_playback_review','licensed_assets','picture_review','audio_review','sync_review','reference_match','reviewer_confirmed']; errors=[]
    if receipt.get('medical',True):checks.append('clinical_review')
    if sha(out)!=receipt['artifact_sha256'] or review_data.get('artifact_sha256')!=receipt['artifact_sha256']:errors.append('artifact hash mismatch')
    if not str(review_data.get('reviewer','')).strip():errors.append('reviewer missing')
    for c in checks:
        if review_data.get(c) is not True:errors.append('missing '+c)
    if review_data.get('critical_errors')!=[]:errors.append('critical errors unresolved')
    scores=review_data.get('scores',{}); weights=dict(WEIGHTS)
    if not receipt.get('voice_expected'):weights['sound']+=weights.pop('voice')
    for k in weights:
        v=scores.get(k)
        if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=10:errors.append('invalid '+k)
    total=None if any(e.startswith('invalid ') for e in errors) else round(sum(scores[k]*w/10 for k,w in weights.items()),2)
    if total is not None and (total<85 or any(scores[k]<7 for k in ('motion','sound','composition')+ (('voice',) if 'voice' in weights else ()))):errors.append('quality threshold')
    return {'status':'HOLD' if errors else 'GOLD_REVIEW_PASSED','score':total,'errors':errors,'artifact_sha256':receipt['artifact_sha256'],'note':'review record only; no auto-publication or catalog promotion'}
if __name__=='__main__':
    if sys.argv[1]=='assemble':
        root,cat,rec,plan,out=sys.argv[2:]; print(json.dumps(assemble_candidate(Path(root),read(cat),read(rec),read(plan),Path(out)),indent=2))
    elif sys.argv[1]=='review':
        r=review(Path(sys.argv[2]),read(sys.argv[3]));print(json.dumps(r,indent=2));sys.exit(2 if r['status']=='HOLD' else 0)
    else:raise SystemExit('assemble or review')
