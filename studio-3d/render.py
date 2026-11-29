"""AXIS Studio: import portable GLB, prepare a Cycles studio, render and export.
Run with Blender --background --factory-startup --python-exit-code 1 --python render.py -- --input file.glb --out folder
"""
import argparse, sys, json, pathlib, hashlib, math
import bpy
from mathutils import Vector
p=argparse.ArgumentParser()
p.add_argument('--input',required=True);p.add_argument('--out',required=True)
p.add_argument('--hdri');p.add_argument('--samples',type=int,default=32)
p.add_argument('--width',type=int,default=960);p.add_argument('--height',type=int,default=540)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert 4<=a.samples<=128 and 320<=a.width<=1920 and 180<=a.height<=1080
src=pathlib.Path(a.input).resolve();out=pathlib.Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
assert src.is_file() and src.suffix.lower()=='.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
scene=bpy.context.scene
assets=[o for o in scene.objects if o.type=='MESH']
assert assets
scene.render.engine='CYCLES';scene.cycles.samples=a.samples;scene.cycles.use_denoising=True;scene.cycles.device='CPU'
scene.render.threads_mode='FIXED';scene.render.threads=2
scene.render.resolution_x=a.width;scene.render.resolution_y=a.height;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new('AXIS World');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.075,.09,.08,1);bg.inputs['Strength'].default_value=.35
if a.hdri:
    hdr=pathlib.Path(a.hdri).resolve();assert hdr.is_file() and hdr.suffix.lower() in ('.hdr','.exr')
    node=world.node_tree.nodes.new('ShaderNodeTexEnvironment');node.image=bpy.data.images.load(str(hdr));world.node_tree.links.new(node.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.7
def aim(o,point):o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,energy,size,color,point=(0,0,2)):
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=color
    o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=loc;aim(o,point)
area('Key softbox',(-5,-5,8),2500,5,(1,.93,.82))
area('Rim emerald',(5,3,6),2100,3,(.57,1,.76))
area('Overhead',(0,0,9),1700,4,(1,1,.95))
area('Fill',(4,-5,3),900,5,(.86,.94,1))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015))
floor=bpy.context.object;floor.name='Studio floor (render only)'
m=bpy.data.materials.new('Dark polished floor');m.use_nodes=True
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.024,.048,.035,1);bs.inputs['Roughness'].default_value=.23;bs.inputs['Metallic'].default_value=.22
floor.data.materials.append(m)
bpy.ops.object.camera_add(location=(9,-13,7));cam=bpy.context.object;aim(cam,(0,0,2.55));cam.data.lens=48;scene.camera=cam
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'studio.blend'))
scene.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action='DESELECT')
for obj in assets:obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'model.glb'),export_format='GLB',use_selection=True)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
report={f.name:{'bytes':f.stat().st_size,'sha256':digest(f)} for f in [out/'preview.png',out/'model.glb',out/'studio.blend']}
assert all(v['bytes']>0 for v in report.values())
(out/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('AXIS_STUDIO_OK',json.dumps(report))
