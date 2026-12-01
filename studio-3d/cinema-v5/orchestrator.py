"""Checkpointed candidate jobs; no automatic commercial promotion or GPU spend."""
import pathlib,sqlite3,json,hashlib,sys,subprocess,time
from director import compile_plan
P=pathlib.Path(__file__).parent
def run(brief):
 plan=compile_plan(brief);id=hashlib.sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest()[:16];out=P/'jobs'/id;out.mkdir(parents=True,exist_ok=True)
 db=sqlite3.connect(P/'queue.sqlite3',timeout=20);db.execute('CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,status TEXT NOT NULL,plan TEXT NOT NULL,updated REAL NOT NULL)');db.execute('INSERT OR IGNORE INTO jobs VALUES(?,?,?,?)',(id,'queued',json.dumps(plan),time.time()));db.commit()
 row=db.execute('SELECT status FROM jobs WHERE id=?',(id,)).fetchone()
 if row[0]=='running':raise RuntimeError('running or interrupted job; inspect lock before retry')
 if row[0]=='done':
  report=json.loads((out/'result.json').read_text())
  f=out/report['file']
  if f.exists() and hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==report['sha256']:return {'id':id,'reused':True,'result':report}
 db.execute('UPDATE jobs SET status=?,updated=? WHERE id=?',('running',time.time(),id));db.commit()
 try:
  import cinema
  cinema.O=out;style=plan['style'];cinema.PLANS[style]=[(x['layout'],x['asset'],x['label'])for x in plan['scenes']]
  cinema.film(style)
  r=json.loads((out/(style+'-report.json')).read_text());r['approval']='HOLD';(out/'result.json').write_text(json.dumps(r,indent=2))
  db.execute('UPDATE jobs SET status=?,updated=? WHERE id=?',('done',time.time(),id));db.commit();return {'id':id,'reused':False,'result':r}
 except BaseException:
  db.execute('UPDATE jobs SET status=?,updated=? WHERE id=?',('failed',time.time(),id));db.commit();raise
if __name__=='__main__':print(json.dumps(run(' '.join(sys.argv[1:])),ensure_ascii=False))
