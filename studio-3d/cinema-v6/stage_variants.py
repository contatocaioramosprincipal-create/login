import pathlib,shutil,json,hashlib,os
P=pathlib.Path('/tmp/axis-cinema-v6');S=pathlib.Path('/workspace/axis100-v2');rows=json.loads((P/'original-registry.json').read_text());mapr={'video-shotcraft':'shotcraft','opus-motion-library':'opus','marketing-videos':'marketing'}
for variant in ['A','B']:
 for name in ('shotcraft','opus','marketing'):
  dest=P/'staged'/variant/name;dest.mkdir(parents=True,exist_ok=True)
  dirs=['demos','template/src'] if name=='shotcraft' else ['src']
  for d in dirs:
   if not (dest/d).exists():shutil.copytree(S/name/d,dest/d,symlinks=True)
  root=dest/'template' if name=='shotcraft' else dest;sr=S/name/('template' if name=='shotcraft' else '')
  for d in ['node_modules','public']:
   if (sr/d).exists() and not (root/d).exists():(root/d).symlink_to(sr/d,target_is_directory=True)
  for f in ['package.json','tsconfig.json','remotion.config.ts']:
   if (sr/f).exists():shutil.copy2(sr/f,root/f)
  if name=='shotcraft' and not (dest/'node_modules').exists():(dest/'node_modules').symlink_to(sr/'node_modules',target_is_directory=True)
  for row in rows:
   if mapr[row['repo']]!=name:continue
   f=P/'source-variants'/row['id']/(variant+'.tsx')
   if f.exists():(dest/row['rel']).write_bytes(f.read_bytes())
  print('STAGED',variant,name,flush=True)
for row in rows:
 f=S/mapr[row['repo']]/row['rel'];assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==row['sourceSHA256']
print('100 original files unchanged',flush=True)
