import json,sys,os,shutil,datetime
from pathlib import Path
from finish import finish

def process(home):
    home=home.resolve();queue=home/'queue';out=home/'exports';reports=home/'reports';media=home/'media'
    for p in [queue,out,reports,media]:p.mkdir(parents=True,exist_ok=True)
    lock=home/'runner.lock'
    try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:return {'status':'locked'}
    os.close(fd);results=[]
    try:
        if shutil.disk_usage(home).free<5*1024**3:return {'status':'low_disk'}
        catpath=home/'catalog.json'
        if not catpath.is_file():return {'status':'missing_catalog'}
        cat=json.loads(catpath.read_text(encoding='utf-8-sig'))
        for job in sorted(queue.glob('*.json'))[:10]:
            if (home/'STOP').exists():break
            dest=out/(job.stem+'.mp4');receipt=reports/(job.stem+'.json')
            if receipt.exists() or dest.exists():continue
            try:
                recipe=json.loads(job.read_text(encoding='utf-8-sig'))
                if recipe.get('mode','production')!='production':raise ValueError('scheduled queue accepts production only')
                result=finish(media,cat,recipe,dest);result['status']='done'
            except Exception as e:result={'status':'blocked','error':str(e)}
            result['job']=job.name;result['timestamp']=datetime.datetime.now().astimezone().isoformat();temp=receipt.with_suffix('.tmp');temp.write_text(json.dumps(result,indent=2));temp.replace(receipt);results.append(result)
        return {'status':'done','jobs':results}
    finally:lock.unlink(missing_ok=True)
if __name__=='__main__':print(json.dumps(process(Path(sys.argv[1])),indent=2))
