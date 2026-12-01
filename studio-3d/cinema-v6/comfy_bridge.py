import os,urllib.request,json,pathlib,time,hashlib,sys
P=pathlib.Path(__file__).parent;A=P/'generated';A.mkdir(exist_ok=True)
URL='http://127.0.0.1:8188';H={'Authorization':'Bearer '+os.environ['COMFYUI_PASSWORD']}
def req(path,data=None):
 r=urllib.request.Request(URL+path,headers={**H,**({'Content-Type':'application/json'}if data is not None else {})},data=json.dumps(data).encode()if data is not None else None)
 return urllib.request.urlopen(r,timeout=40).read()
prompts=[
('product','Photorealistic luxury commercial still photograph of a precision machined dark emerald titanium computer device on black polished stone, close macro lens, subtle green rim lighting, natural reflections, extremely refined industrial design, no text, no logos'),
('human','Photorealistic editorial portrait of an adult professional woman in a contemporary executive studio, elegant dark charcoal clothing, natural skin texture, realistic hair, soft window light, subtle emerald accents, medium shot, no text, no logos'),
('architecture','Photorealistic interior photograph of a modern executive office with floor to ceiling glass, polished concrete, dark green architectural details, warm sunlight, architectural photography, realistic materials, no text, no people')]
def graph(prompt,seed):
 n=lambda c,**i:{'class_type':c,'inputs':i}
 return {'1':n('UNETLoader',unet_name='wan2.2_ti2v_5B_fp16.safetensors',weight_dtype='default'),'2':n('CLIPLoader',clip_name='umt5_xxl_fp8_e4m3fn_scaled.safetensors',type='wan',device='default'),'3':n('VAELoader',vae_name='wan2.2_vae.safetensors'),'4':n('CLIPTextEncode',text=prompt,clip=['2',0]),'5':n('CLIPTextEncode',text='low quality, text, watermark, blurry, cartoon, oversaturated, deformed, extra fingers',clip=['2',0]),'6':n('Wan22ImageToVideoLatent',vae=['3',0],width=832,height=480,length=1,batch_size=1),'7':n('ModelSamplingSD3',model=['1',0],shift=5.0),'8':n('KSampler',model=['7',0],seed=seed,steps=20,cfg=5,sampler_name='uni_pc',scheduler='simple',positive=['4',0],negative=['5',0],latent_image=['6',0],denoise=1.0),'9':n('VAEDecode',samples=['8',0],vae=['3',0]),'10':n('SaveImage',images=['9',0],filename_prefix='AXIS_V6_'+str(seed))}
def run(name,prompt,seed):
 f=A/(name+'.png');j=A/(name+'.json');g=graph(prompt,seed)
 if f.exists() and j.exists():
  old=json.loads(j.read_text())
  if old['graph']==g and old['sha256']==hashlib.file_digest(f.open('rb'),'sha256').hexdigest():return old
 (A/(name+'-workflow.json')).write_text(json.dumps(g,indent=2))
 response=json.loads(req('/prompt',{'prompt':g,'client_id':'axis-v6-'+name}))
 id=response['prompt_id'];print('SUBMITTED',name,id,flush=True)
 t=time.monotonic()
 while time.monotonic()-t<300:
  h=json.loads(req('/history/'+id)).get(id)
  if h:
   if h.get('status',{}).get('status_str')!='success':raise RuntimeError(str(h.get('status'))[:2000])
   item=h['outputs']['10']['images'][0]
   from urllib.parse import urlencode
   data=req('/view?'+urlencode({k:item[k]for k in ('filename','subfolder','type')}));f.write_bytes(data)
   from PIL import Image
   im=Image.open(f);im.verify();im=Image.open(f)
   info={'name':name,'prompt_id':id,'graph':g,'size':im.size,'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest(),'seconds':time.monotonic()-t,'rights':'candidate, model and asset review required'}
   j.write_text(json.dumps(info,indent=2));print('GENERATED',name,info['size'],info['seconds'],flush=True);return info
  time.sleep(3)
 raise TimeoutError(name)
if __name__=='__main__':
 for i,(name,prompt) in enumerate(prompts):
  try:run(name,prompt,6601+i)
  except Exception as e:print('FAILED',name,repr(e),flush=True);break
