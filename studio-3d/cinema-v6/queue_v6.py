"""Persistent, candidate-only stage runner with owner lease and hash checkpoints."""
import sqlite3,hashlib,json,time,uuid,pathlib,os,subprocess,sys,shutil
P=pathlib.Path(__file__).parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
class Store:
 def __init__(self,root,lease=45):
  self.root=pathlib.Path(root).resolve();self.root.mkdir(exist_ok=True,parents=True);self.db=sqlite3.connect(self.root/'jobs.sqlite3',timeout=15,isolation_level=None);self.db.execute('PRAGMA journal_mode=WAL');self.lease=lease
  self.db.executescript("CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,status TEXT,owner TEXT,lease_until REAL,plan TEXT,updated REAL);CREATE TABLE IF NOT EXISTS stages(job TEXT,name TEXT,sha TEXT,path TEXT,done REAL,PRIMARY KEY(job,name));CREATE TABLE IF NOT EXISTS events(job TEXT,ts REAL,event TEXT,detail TEXT);")
 def event(self,id,event,detail=''):self.db.execute('INSERT INTO events VALUES(?,?,?,?)',(id,time.time(),event,str(detail)))
 def submit(self,plan):
  s=json.dumps(plan,sort_keys=True,separators=(',',':'));id=hashlib.sha256(s.encode()).hexdigest()[:24]
  self.db.execute('INSERT OR IGNORE INTO jobs VALUES(?,?,?,?,?,?)',(id,'queued',None,0,s,time.time()));return id
 def claim(self,id):
  owner=uuid.uuid4().hex;now=time.time();self.db.execute('BEGIN IMMEDIATE')
  try:
   r=self.db.execute('SELECT status,lease_until FROM jobs WHERE id=?',(id,)).fetchone()
   if not r:raise KeyError(id)
   if r[0]=='running' and r[1]>now:raise RuntimeError('active lease')
   self.db.execute('UPDATE jobs SET status=?,owner=?,lease_until=?,updated=? WHERE id=?',('running',owner,now+self.lease,now,id));self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
  self.event(id,'claim',owner);return owner
 def heartbeat(self,id,owner):
  now=time.time();r=self.db.execute('UPDATE jobs SET lease_until=?,updated=? WHERE id=? AND owner=? AND status=? AND lease_until>?',(now+self.lease,now,id,owner,'running',now))
  if r.rowcount!=1:raise RuntimeError('lease lost')
 def cached(self,id,stage):
  r=self.db.execute('SELECT sha,path FROM stages WHERE job=? AND name=?',(id,stage)).fetchone()
  if not r:return None
  p=(self.root/r[1]).resolve()
  if not p.is_relative_to(self.root) or not p.is_file() or sha(p)!=r[0]:raise RuntimeError('checkpoint integrity error '+stage)
  self.event(id,'cache_hit',stage);return p
 def stage(self,id,owner,name,ext,fn):
  self.heartbeat(id,owner);p=self.cached(id,name)
  if p:return p
  if not name.isidentifier() or ext not in ('.json','.mp4','.zip'):raise ValueError('bad stage')
  dest=self.root/id/(name+ext);dest.parent.mkdir(exist_ok=True);tmp=dest.parent/(name+'.'+owner+'.partial'+ext)
  if dest.exists():raise RuntimeError('untracked output: manual review required')
  fn(tmp);assert tmp.is_file() and tmp.stat().st_size>0;self.heartbeat(id,owner);h=sha(tmp)
  self.db.execute('BEGIN IMMEDIATE')
  try:
   row=self.db.execute('SELECT owner,status,lease_until FROM jobs WHERE id=?',(id,)).fetchone()
   if row[0]!=owner or row[1]!='running' or row[2]<=time.time():raise RuntimeError('lease lost')
   # Atomic no-overwrite promotion on the same volume.
   os.link(tmp,dest);tmp.unlink()
   self.db.execute('INSERT INTO stages VALUES(?,?,?,?,?)',(id,name,h,str(dest.relative_to(self.root)),time.time()));self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
  self.event(id,'checkpoint',name);return dest
 def finish(self,id,owner,ok=True):
  self.heartbeat(id,owner);self.db.execute('UPDATE jobs SET status=?,owner=NULL,lease_until=0,updated=? WHERE id=? AND owner=?',('done' if ok else 'failed',time.time(),id,owner));self.event(id,'finish','done' if ok else 'failed')
def pipeline(root,source,crash=False,fail=False):
 source=pathlib.Path(source).resolve();store=Store(root,lease=3 if crash else 45)
 plan={'source_sha':sha(source),'frames':12,'status':'candidate','version':'6.0'}
 id=store.submit(plan);owner=store.claim(id)
 def render(p):subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-frames:v','12','-an','-c:v','libx264','-threads','2','-pix_fmt','yuv420p',str(p)],check=True)
 # Render timeout under 3s for the crash fixture; a real production worker must heartbeat during long subprocesses.
 try:
  mp=store.stage(id,owner,'render','.mp4',render)
  if crash:os._exit(77)
  def audit(p):
   subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(mp),'-f','null','-'],check=True)
   q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,width,height,avg_frame_rate','-of','json',str(mp)]));assert q['streams'][0]['nb_frames']=='12'
   p.write_text(json.dumps({'probe':q,'sha256':sha(mp),'status':'candidate','commercial':'HOLD'}))
  report=store.stage(id,owner,'audit','.json',audit)
  def transfer(p):
   if fail:raise OSError('simulated transfer failure')
   p.write_text(json.dumps({'local_checkpoint':sha(mp),'remote':'not attempted in this test'}))
  store.stage(id,owner,'transfer_receipt','.json',transfer)
  store.finish(id,owner);return id,sha(mp)
 except Exception:store.finish(id,owner,False);raise
if __name__=='__main__':
 mode=sys.argv[1];root=sys.argv[2];src=sys.argv[3]
 print(pipeline(root,src,crash=mode=='crash',fail=mode=='fail'))
