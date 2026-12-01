import pathlib,zipfile,json,hashlib,subprocess
P=pathlib.Path('/tmp/axis-cinema-v6');O=P/'out';S=pathlib.Path('/workspace/axis100-v2')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def pack(n,files):
 dest=P/n
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED)as z:
  for f in files:
   f=pathlib.Path(f)
   if f.is_file():z.write(f,str(f.relative_to(P)))
 with zipfile.ZipFile(dest)as z:assert z.testzip() is None;count=len(z.namelist())
 print('ZIP',n,count,dest.stat().st_size,sha(dest),flush=True);return {'file':n,'entries':count,'bytes':dest.stat().st_size,'sha256':sha(dest)}
a={}
for f in sorted((P/'remotion-tests').glob('*.jsonl')):
 for l in f.read_text().splitlines():
  j=json.loads(l);a.setdefault(j['id'],{})[j['variant']]=j
pairs={k:v['A']['sha256']!=v['B']['sha256'] for k,v in a.items()if all(x in v and v[x]['ok']for x in ['A','B'])}
assert len(pairs)==27 and all(pairs.values())
r={'pairs':pairs,'evidence':a,'new_runtime_still_pairs':27,'prior_v5_native_adapted':['axis-009','axis-038','axis-049'],'new_native_excerpt_count':sum(bool(v.get('A',{}).get('excerpt'))for v in a.values()),'status':'candidate','limits':'A/B still hashes differ; not full paired videos or commercial approval. Compile-time JSON variants not universal live props.'}
(P/'remotion-report.json').write_text(json.dumps(r,indent=2))
licenses=P/'licenses';licenses.mkdir(exist_ok=True)
for n in ['shotcraft','opus','marketing']:(licenses/(n+'-LICENSE')).write_bytes((S/n/'LICENSE').read_bytes())
readme="""# AXIS Cinema V6 candidate checkpoint
Preserve V5 and the original 100 source files. 100 verified original SHA-256/Git blob hashes, 1713 indexed slots, 100 A/B source compilations with valid TypeScript syntax; 96 differing source pairs. Four marketing parent/child compositions have no direct editable slot in the automated compiler. 27 new A/B runtime still pairs changed, 7 native render excerpts from variant A, plus 3 previously adapted V5 components. The tests are not full paired video validation. Source compiler uses compile-time JSON substitution, not universal dynamic runtime props. Manual MethodScene card-title adaptation is recorded in source variants; not yet integrated into generic compiler.
20 actual ComfyUI Wan 2.2 single-frame generations with workflows, seeds, prompt IDs and SHA-256. Three 832x480, seventeen 1280x736. Candidate rights and visual review required. Existing V5 photographs, masks and models remain in V5 archive. Five refined V5 masks, no new 15-photo or 3-video full validation. Ten simple procedural Blender reference scenes (480x270 stills) and 24 animated product frames at 960x540/60. These are blockouts, not photorealistic environments. Full-frame shutter exposure: 72 frames 1080p60, 8 samples and sharp comparison. Three static/motion/zero unit tests. Integration candidate 12s, 720 frames 1080p60, one whole-scene exposure shot, animated Blender and new Comfy assets embedded below native full-frame resolution, refined matte, original V5 Remotion component. Not premium/Gold. Queue test with actual worker termination, lease expiry, simulated transfer failure, cache reuse, HOLD gate. Not installed on Jarvis. Real transfer separately verified. No credentials bundled.
To resume: restore files under /tmp/axis-cinema-v6 or adjust fixed paths; original repo cache /workspace/axis100-v2, V5 /workspace/axis-cinema-v5. Use source_compiler.cjs, stage_variants.py, render_variants.cjs; stage dependencies and licensed browser. Do not run compiler over manually improved axis-100 without merging. Comfy bridge expects authorized local API with existing credentials; configure isolated instance output directory on writable disk if shared quota exhausted. World builder uses Blender Cycles. Existing V5 cinema.py and assets needed to reproduce. Use actual assets and reports, preserve HOLD. Do not claim completed V6: remaining full paired renders, 4 source adapters, advanced rights/quality tests, production queue heartbeat, Jarvis deployment, three premium V6 pilots and 50s final.
"""
(P/'README.md').write_text(readme)
names=['README.md','source_compiler.cjs','stage_variants.py','render_variants.cjs','cinema.py','director.py','transitions.py','shutter.py','test_shutter.py','render_blur.py','matte_refine.py','comfy_bridge.py','comfy_batch.py','comfy_remaining.py','worlds.py','integration.py','audit_v6.py','queue_v6.py','test_queue.py','original-registry.json','source-variants-report.json','remotion-report.json','queue-report.json']
f=[P/n for n in names]+list((P/'source-variants').glob('*/*'))+list((P/'remotion-tests').glob('*'))+list(licenses.glob('*'))
packs=[pack('v6-source.zip',f),pack('v6-assets.zip',list((P/'generated').glob('*'))+list((P/'refined').glob('*'))+[P/'comfy-sheet.jpg']),pack('v6-worlds.zip',list((P/'worlds').glob('*.blend'))+list((P/'worlds').glob('*.png'))+list((P/'worlds/product-frames').glob('*.png'))+[P/'worlds-sheet.jpg'])]
j=json.loads((O/'integration-report.json').read_text());status={'version':'6.0-candidate','commercial':'HOLD','source_original_hashes':100,'source_slots':1713,'source_compiled_pairs':100,'source_different_pairs':96,'selected_runtime_still_pairs':27,'previously_adapted':3,'new_native_excerpts':r['new_native_excerpt_count'],'comfy_generated':20,'refined_still_masks':5,'blender_reference_blockouts':10,'blender_motion_frames':24,'whole_scene_shutter_samples':8,'whole_scene_shutter_frames':72,'queue_tests':json.loads((P/'queue-report.json').read_text())['passed'],'integration':j,'packages':packs,'pending':['100 full paired render validations; four direct source adaptations','15-photo/3-video neural validation and full-frame depth quality','premium Blender environments and 3D passes','20 asset commercial rights approval and additional Comfy workflows','full blur on every relevant shot','production queue heartbeat, Jarvis install and end-to-end deployment','3 full V6 pilots and 50s film'],'note':'Candidate technical progress. No premium commercial approval.'}
(P/'v6-status.json').write_text(json.dumps(status,indent=2));print('STATUS',json.dumps({k:v for k,v in status.items()if k not in ['integration','packages','pending']}))
