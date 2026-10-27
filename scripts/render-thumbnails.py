import bpy,os,json,math
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assets=json.load(open(os.path.join(ROOT,'src/assets/web-catalogue.json')))
OUT=os.path.join(ROOT,'public/assets/thumbnails');os.makedirs(OUT,exist_ok=True)
for a in assets:
 if a['kind']=='tool':continue
 if os.path.exists(os.path.join(OUT,a['id']+'.png')) and a['id'] not in ['mb_b550i_aorus','cpu_i5_14400']:continue
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=a['source'])
 for o in bpy.context.scene.objects:
  if any(x in o.name.lower() for x in ['mounting_lga','mounting_am5','case_side_panel','case_right_side_panel','case_side_steel_panel']):o.hide_render=True
 pts=[o.matrix_world@Vector(v) for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render for v in o.bound_box]
 lo=Vector([min(v[i] for v in pts) for i in range(3)]);hi=Vector([max(v[i] for v in pts) for i in range(3)]);center=(lo+hi)/2;extent=(hi-lo).length
 bpy.ops.object.camera_add(location=center+Vector((1.4,-1.2,.75))*extent);camera=bpy.context.object;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=extent*1.12;bpy.context.scene.camera=camera
 for offset,power,size in [((1,-1,2),400,2),((-1,1,1),250,2)]:
  bpy.ops.object.light_add(type='AREA',location=center+Vector(offset)*extent);light=bpy.context.object;light.data.energy=power*extent*extent;light.data.shape='DISK';light.data.size=size*extent;light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True;scene.world=bpy.data.worlds.new('studio');scene.world.color=(.28,.28,.28);scene.render.film_transparent=True;scene.render.resolution_x=480;scene.render.resolution_y=360;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(OUT,a['id']+'.png');bpy.ops.render.render(write_still=True);print('THUMB_OK',a['id'],flush=True)

