"""Deterministic semantic brief-to-storyboard compiler. Candidate-only."""
from pathlib import Path
import json,re,hashlib,sys,unicodedata
P=Path(__file__).parent
def norm(x):return ''.join(c for c in unicodedata.normalize('NFKD',x.lower()) if not unicodedata.combining(c))
def compile_plan(brief):
 from cinema import PLANS,DURS
 c=json.loads((P/'catalog.json').read_text())['assets'];by={x['id']:x for x in c};t=norm(brief)
 scores={'human':sum(k in t for k in ['pessoa','human','equipe','atendimento','cliente','confianca']),'product':sum(k in t for k in ['produto','objeto','design','dispositivo','macro','material']),'intelligence':sum(k in t for k in ['dados','automacao','tecnologia','inteligencia','sistema','processo'])}
 style=max(scores,key=scores.get) if max(scores.values()) else 'intelligence';base=PLANS[style]
 families=[x[0]for x in base];ids=[x[1]for x in base];assert len(ids)==len(set(ids))==10
 phrases=[re.sub(r'\s+',' ',x.strip()).upper() for x in re.split(r'[.!?;\n]+',brief) if x.strip()];words=[p for p in phrases if len(p)<=24]
 if words:
  labels=[words[i%len(words)] if i in (0,3,6) else base[i][2]for i in range(10)]
 else:labels=[x[2]for x in base]
 rows=[]
 for i,(family,id) in enumerate(zip(families,ids)):
  x=by[id];assert min(x['size'])>=1080
  if family in ('portrait','hero'):assert (P/'cache'/(id+'-alpha.png')).exists()
  if family in ('macro','wide','detail'):assert (P/'cache'/(id+'-depth.png')).exists()
  rows.append(dict(index=i,layout=family,asset=id,label=labels[i],frames=DURS[i],source=x['url'],license=x['license'],camera={'macro':'push-in','wide':'pan','portrait':'independent matte','hero':'independent matte','network':'orbit','orbital':'roll','product':'perspective'}.get(family,'multi-plane')))
 return dict(brief=brief,style=style,score=scores,frames=sum(DURS),duration=12,scenes=rows,status='candidate',method='keyword heuristic; not LLM semantic understanding')
if __name__=='__main__':
 print(json.dumps(compile_plan(' '.join(sys.argv[1:]) or 'Automação. Dados. Sistemas conectados.'),ensure_ascii=False,indent=2))
