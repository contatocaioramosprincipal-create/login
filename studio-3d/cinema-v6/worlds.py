import bpy,math,pathlib,sys
from mathutils import Vector
P=pathlib.Path('/tmp/axis-cinema-v6');O=P/'worlds';O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=6;s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=50;s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('World');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.15,.13,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.3
def mat(name,c,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
def cube(name,loc,size,m,bevel=.035):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:b=o.modifiers.new('Rounded edges','BEVEL');b.width=bevel;b.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def light(loc,power,c,size,aim=(0,0,1)):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(loc,aim,lens=42):
 bpy.ops.object.camera_add(location=loc);o=bpy.context.object;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;s.camera=o;return o
names=['executive','technology','clinic','product','architecture','intelligence','laboratory','dark-cinema','editorial','interface']
for i,name in enumerate(names):
 for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
 dark=mat(name+' dark',(.025,.08,.055),.32,.3);stone=mat(name+' stone',(.22,.28,.25),.08,.5);white=mat(name+' white',(.65,.72,.65),0,.42);metal=mat(name+' metal',(.21,.27,.24),.87,.22);wood=mat(name+' wood',(.23,.11,.05),0,.48);mint=mat(name+' mint',(.12,.65,.34),.35,.24)
 cube('floor',(0,0,-.12),(18,18,.24),stone,.01)
 if name in ('executive','clinic','laboratory'):
  cube('back wall',(0,4,2.5),(12,.24,5),white if name=='clinic' else wood);cube('worktop',(0,0,1.1),(5,2,.18),white if name=='laboratory' else dark)
  for x in [-2,2]:cube('desk support',(x,0,.5),(.22,1.6,1),metal)
  for x in [-3,-1,1,3]:cube('vertical mullion',(x,3.7,2.6),(.08,.12,5),dark)
  cube('device',(0,0,1.35),(1.3,.75,.18),metal)
 elif name in ('product','dark-cinema','editorial'):
  cube('pedestal',(0,0,.55),(2.7,2.2,1.1),dark if name!='editorial' else white)
  cube('product',(0,0,1.35),(2,1.4,.45),metal,.12)
  for j in range(4):cube('groove',(0,-.43+j*.28,1.59),(1.7,.045,.018),mint,.005)
 elif name in ('technology','interface'):
  for j in range(5):
   x=(j-2)*1.5;cube('panel',(x,1.8,1.6),(1.2,.18,2.7),dark,.04);cube('panel accent',(x,1.68,1.7),(.95,.025,.06),mint,.01)
  cube('center console',(0,-.8,.7),(2,1.3,1.4),metal)
 elif name=='architecture':
  for j in range(5):cube('architectural pillar',((j-2)*2,2,.5+j*.32),(1.5,2,1+j*.64),white)
  for j in range(3):cube('beam',(0,2,3.5+j*.55),(10,.2,.16),metal)
 else:
  for j in range(8):
   a=j*math.tau/8;bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.35,location=(2*math.cos(a),2*math.sin(a),1.2+.3*math.sin(2*a)));bpy.context.object.data.materials.append(mint)
  bpy.ops.mesh.primitive_torus_add(major_radius=1.4,minor_radius=.065,location=(0,0,1.2));bpy.context.object.data.materials.append(metal)
 light((2,-4,6),1000,(1,.93,.81),4);light((-4,2,4),800,(.25,1,.62),3);light((4,4,5),500,(.8,.9,1),4)
 camera=cam((5.8,-8,4.0),(0,.5,1.2),40 if name!='product' else 53)
 s.render.filepath=str(O/(name+'.png'));bpy.ops.wm.save_as_mainfile(filepath=str(O/(name+'.blend')));bpy.ops.render.render(write_still=True);print('WORLD',name,flush=True)
 if name=='product':
  s.render.resolution_percentage=100;s.render.fps=60;s.frame_start=1;s.frame_end=24;s.cycles.samples=8
  if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=True
  camera.location=(5.8,-8,4.0);camera.rotation_euler=(Vector((0,0,1.25))-camera.location).to_track_quat('-Z','Y').to_euler();camera.keyframe_insert('location',frame=1);camera.keyframe_insert('rotation_euler',frame=1)
  camera.location=(5.2,-7.4,3.65);camera.rotation_euler=(Vector((0,0,1.25))-camera.location).to_track_quat('-Z','Y').to_euler();camera.keyframe_insert('location',frame=24);camera.keyframe_insert('rotation_euler',frame=24)
  (O/'product-frames').mkdir(exist_ok=True);s.render.filepath=str(O/'product-frames'/'frame-');bpy.ops.wm.save_as_mainfile(filepath=str(O/'product-animated.blend'));bpy.ops.render.render(animation=True);print('ANIMATION product',flush=True)
