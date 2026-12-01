import urllib.request,json,pathlib,concurrent.futures,hashlib,shutil
p=pathlib.Path('models');p.mkdir(exist_ok=True)
models=[('depth','onnx-community/depth-anything-v2-small','4472b7362082ad9968fee890ca0f1e5aca36b93d','onnx/model.onnx'),('biref','onnx-community/BiRefNet_lite-ONNX','de15b22ba131738a16dff04aab8bdf8dc32e3ac1','onnx/model.onnx')]
def get(url,f):
 if f.exists():return
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'node'}),timeout=100) as r, f.with_suffix('.partial').open('wb') as o:shutil.copyfileobj(r,o)
 f.with_suffix('.partial').replace(f)
def model(t):
 n,r,rev,key=t; u='https://huggingface.co/'+r+'/resolve/'+rev+'/'; f=p/(n+'.onnx');get(u+key,f);get(u+'preprocessor_config.json',p/(n+'.json'));print(n,f.stat().st_size,hashlib.file_digest(f.open('rb'),'sha256').hexdigest(),flush=True)
def rvm():
 f=p/'rvm.onnx';get('https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx',f);print('rvm',f.stat().st_size,hashlib.file_digest(f.open('rb'),'sha256').hexdigest(),flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as e:
 a=[e.submit(model,t) for t in models]+[e.submit(rvm)]
 for f in a:
  try:f.result()
  except Exception as e:print('FAIL',repr(e),flush=True)
