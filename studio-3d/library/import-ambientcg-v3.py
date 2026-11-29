#!/usr/bin/env python3
"""AXIS Asset Vault: bounded ambientCG v3 importer, no GPU, no credentials.
Run on a CPU host with a persistent /workspace volume. Never starts or stops pods.
"""
import argparse, concurrent.futures, hashlib, json, pathlib, re, time, urllib.request, zipfile
p=argparse.ArgumentParser()
p.add_argument("catalog",type=pathlib.Path)
p.add_argument("--out",type=pathlib.Path,default=pathlib.Path("/workspace/axis-asset-vault-v1/ambientcg"))
p.add_argument("--max-bytes",type=int,default=200_000_000)
a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
catalog=json.loads(a.catalog.read_text())
ids=list(dict.fromkeys(r["id"] for r in catalog["assets"]))
assert len(ids)<=100 and all(re.fullmatch(r"[A-Za-z0-9_-]{1,90}",i) for i in ids)
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"AXIS-Asset-Vault/1.0"}),timeout=35)
def metadata(i):
    with get("https://ambientcg.com/api/v3/assets?id="+i+"&include=downloads") as f:
        asset=next(x for x in json.load(f)["assets"] if x["id"]==i)
    fmt="1K" if "HDRI" in i else "1K-JPG"
    x=next(x for x in asset["downloads"] if x["attributes"]==fmt and x["extension"]=="zip")
    assert x["url"].startswith("https://ambientcg.com/get?file=") and 0<x["size"]<=20_000_000
    return i,fmt,x
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    jobs=list(pool.map(metadata,ids))
if sum(j[2]["size"] for j in jobs)>a.max_bytes:raise SystemExit("Batch byte limit exceeded")
oldpath=a.out/"manifest.json"
old={r["id"]:r for r in json.loads(oldpath.read_text())} if oldpath.exists() else {}
def verify(path,size):
    b=path.read_bytes()
    assert len(b)==size
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        names=z.namelist()
    return hashlib.sha256(b).hexdigest(),names
def work(job):
    i,fmt,x=job
    path=a.out/(i+".zip")
    tmp=path.with_suffix(".partial")
    try:
        if path.exists() and i in old:
            try:
                digest,names=verify(path,x["size"])
                if digest==old[i]["sha256"]:
                    return dict(id=i,bytes=x["size"],sha256=digest,source=x["url"],format=fmt,license="CC0",files=names,status="verified",persistent_verified=True,persistent_path=str(path))
            except Exception:pass
        for attempt in range(2):
            try:
                with get(x["url"]) as f:b=f.read(x["size"]+1)
                assert len(b)==x["size"]
                tmp.write_bytes(b)
                digest,names=verify(tmp,x["size"])
                tmp.replace(path)
                assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
                return dict(id=i,bytes=len(b),sha256=digest,source=x["url"],format=fmt,license="CC0",files=names,status="verified",persistent_verified=True,persistent_path=str(path))
            except Exception:
                tmp.unlink(missing_ok=True)
                if attempt:raise
                time.sleep(1)
    except Exception as e:return dict(id=i,status="failed",error=str(e),persistent_verified=False)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    rows=list(pool.map(work,jobs))
tmp=oldpath.with_suffix(".partial")
tmp.write_text(json.dumps(rows,indent=2));tmp.replace(oldpath)
print(json.dumps({"verified":sum(r.get("persistent_verified",False) for r in rows),"bytes":sum(r.get("bytes",0) for r in rows),"failures":[r for r in rows if not r.get("persistent_verified")]}))
