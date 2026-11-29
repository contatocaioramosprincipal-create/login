import bpy, math, pathlib, json, hashlib
from mathutils import Vector
R=pathlib.Path('/tmp/axis-materials'); O=R/'output';O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(R/'input.glb'))
scene=bpy.context.scene
assets=[o for o in scene.objects if o.type=='MESH'];assert len(assets)==11
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='CUDA';prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='CUDA'
assert any(d.use for d in prefs.devices)
print('AXIS_GPU',[(d.name,d.type,d.use) for d in prefs.devices],flush=True)
scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=96;scene.cycles.use_denoising=True;scene.cycles.max_bounces=10
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('HDRI studio');scene.world=world;world.use_nodes=True
n=world.node_tree.nodes;bg=n.get('Background');bg.inputs['Strength'].default_value=.35
hdr=n.new('ShaderNodeTexEnvironment');hdr.image=bpy.data.images.load(str(R/'assets/studio_small_09/hdri.hdr'));world.node_tree.links.new(hdr.outputs['Color'],bg.inputs['Color'])
def physical(name,color,metal=0,rough=.3,emission=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=.45;b.inputs['Coat Roughness'].default_value=.12;b.inputs['Emission Color'].default_value=(*color,1);b.inputs['Emission Strength'].default_value=emission;return m
def pbr(name,asset,tint=None,rough=.22,scale=1):
 m=physical(name,(.5,.5,.5),0,rough);n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,scale,scale);l.new(tc.outputs['UV'],mp.inputs['Vector'])
 def im(key,noncolor=False):
  path=R/'assets'/asset/(key+'.jpg')
  if not path.exists():return None
  tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path),check_existing=True);tex.image.colorspace_settings.name='Non-Color' if noncolor else 'sRGB';l.new(mp.outputs['Vector'],tex.inputs['Vector']);return tex
 col=im('Diffuse')
 if tint:
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1);l.new(col.outputs['Color'],mix.inputs[1]);l.new(mix.outputs[0],b.inputs['Base Color'])
 else:l.new(col.outputs['Color'],b.inputs['Base Color'])
 r=im('Rough',True)
 if r:
  mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.65;l.new(r.outputs['Color'],mul.inputs[0]);l.new(mul.outputs[0],b.inputs['Roughness'])
 nm=im('nor_gl',True)
 if nm:
  normal=n.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.35;l.new(nm.outputs['Color'],normal.inputs['Color']);l.new(normal.outputs['Normal'],b.inputs['Normal'])
 return m
ivory=pbr('AXIS Ivory Marble | Poly Haven marble_01','marble_01',(.94,.86,.70),scale=1)
green=pbr('AXIS Emerald Stone | Poly Haven marble_01','marble_01',(.055,.28,.13),scale=1.8)
floor=pbr('AXIS polished floor | Poly Haven floor_tiles_06','floor_tiles_06',(.17,.28,.20),scale=6)
chrome=physical('AXIS polished chrome',(.66,.70,.66),1,.11)
emerald=physical('AXIS emerald lacquer',(.016,.19,.075),.72,.12)
lamp=physical('AXIS warm white LED',(.95,.82,.58),.1,.2,5)
wall=physical('AXIS forest panel',(.025,.065,.040),.36,.28)
trim=physical('AXIS satin bronze',(.42,.38,.27),.8,.2)
for o in assets:
 name=o.name.lower()
 old=o.data.materials[0].name if len(o.data.materials) else ''
 mat={'ivory':ivory,'obsidian':green,'chrome':chrome,'emerald':emerald,'light':lamp}.get(old,green)
 o.data.materials.clear();o.data.materials.append(mat)
 if mat in (green,ivory):
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.02);bpy.ops.object.mode_set(mode='OBJECT')
 if 'anel' not in name and 'friso orbital' not in name:
  bevel=o.modifiers.new('Micro bevel','BEVEL');bevel.width=.018;bevel.segments=3
def box(name,loc,size,mat,bevel=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if bevel:md=o.modifiers.new('Edge finish','BEVEL');md.width=bevel;md.segments=3
 return o
box('Floor',(0,0,-.06),(24,25,.1),floor,0)
box('Rear wall',(0,7,3.4),(23,.3,6.8),wall)
for x in range(-10,11,2):
 box('Vertical architectural ribs',(x,6.8,3.4),(.045,.10,6.7),trim,.008)
for x in [-7.3,7.3]:
 box('Side wall',(x,1,3.3),(.22,12,6.6),wall)
 box('Side LED',(x*.984,1,3.9),(.035,12,.035),lamp,.006)
box('Back horizontal light',(0,6.7,5.8),(14,.07,.045),lamp,.005)
for x in [-4,-1.5,1.5,4]:
 box('Overhead linear fixture',(x,2,6.2),(.12,8,.05),lamp,.01)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,w,size,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=w;d.shape='DISK';d.size=size;d.color=col;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;aim(o,(0,0,2))
area('Large softbox',(-4,-6,7),1800,5,(1,.92,.79));area('Green edge',(5,3,5),1300,3,(.72,1,.82));area('Ceiling',(0,0,7),900,4,(1,.94,.85));area('Fill',(4,-4,4),700,3,(.9,.96,1))
bpy.ops.object.camera_add(location=(5.7,-13.9,5.1));cam=bpy.context.object;aim(cam,(0,0,2.5));cam.data.lens=43;scene.camera=cam
scene.render.filepath=str(O/'cinematic.png');bpy.ops.render.render(write_still=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(O/'cinematic.blend'))
print('AXIS_CINEMATIC_OK',flush=True)
