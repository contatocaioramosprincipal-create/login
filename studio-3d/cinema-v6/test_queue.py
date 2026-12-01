import pathlib,subprocess,time,sqlite3,json,hashlib,sys
P=pathlib.Path(__file__).parent;root=P/'queue-test';source=P/'out'/'blender-product.mp4';root.mkdir(exist_ok=True)
cmd=[sys.executable,str(P/'queue_v6.py')]
def call(mode):return subprocess.run(cmd+[mode,str(root),str(source)],capture_output=True,text=True)
r=call('crash');assert r.returncode==77,(r.returncode,r.stderr);print('PASS actual worker interruption')
db=sqlite3.connect(root/'jobs.sqlite3');id=db.execute('SELECT id FROM jobs').fetchone()[0];before=db.execute('SELECT sha,path FROM stages WHERE name="render"').fetchone();assert before
time.sleep(3.2);r=call('fail');assert r.returncode!=0 and 'simulated transfer failure'in r.stderr;assert db.execute('SELECT status FROM jobs').fetchone()[0]=='failed';print('PASS resume + simulated transfer failure')
r=call('resume');assert r.returncode==0,r.stderr;assert db.execute('SELECT status FROM jobs').fetchone()[0]=='done';assert before==db.execute('SELECT sha,path FROM stages WHERE name="render"').fetchone();print('PASS resumed and preserved render')
r=call('resume');assert r.returncode==0,r.stderr;assert before==db.execute('SELECT sha,path FROM stages WHERE name="render"').fetchone();events=db.execute('SELECT event,detail FROM events').fetchall();assert sum(e[0]=='cache_hit' for e in events)>=3;print('PASS repeated job cache reuse')
report=json.loads((root/id/'audit.json').read_text());assert report['commercial']=='HOLD';print('PASS candidate approval gate')
(P/'queue-report.json').write_text(json.dumps({'passed':['actual child process killed via os._exit','lease expiry recovery','transfer failure retry (simulated)','render hash preserved','cache reuse','candidate HOLD'],'events':events,'render_sha':before[0],'limitations':['standalone queue integration test, not Jarvis installation','lease heartbeat for long render jobs pending','transfer test simulated, actual R2 upload separately verified']},indent=2))
