"""Functional hierarchy copies only. Original delivery/library stays immutable."""
import bpy,json,sys,hashlib,struct,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
base=json.loads((ROOT/'assets-src/web-delivery.json').read_text(encoding='utf-8'))['assets']
out=[]
for a in base:
 if a['id'] not in ['mb_asus_b650a','cooler_laminar','cooler_ax120','cooler_u12s_redux','cooler_le520','cooler_le520_radiator']:continue
 assert hashlib.sha256(Path(a['blend']).read_bytes()).hexdigest()==a['blendSha256']
 bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False);bpy.context.view_layer.update()
 id=a['id'];anchors=list(a['anchors']);bindings=[];service_fan=None;m2_latches=[]
 if id in ['cooler_ax120','cooler_u12s_redux']:
  prefix='TL_C12C' if id=='cooler_ax120' else 'NF_P12_redux_1700'
  fan_parts=[o for o in bpy.context.scene.objects if o.name.startswith((prefix,'fan_square_frame','fan_corner_pad','fan_clip'))]
  assert len(fan_parts)>1,('Missing serviceable fan geometry',id)
  service_fan=bpy.data.objects.new('motion_service_fan',None);bpy.context.collection.objects.link(service_fan)
  selected=set(fan_parts)
  for ob in fan_parts:
   if ob.parent in selected:continue
   world=ob.matrix_world.copy();ob.parent=service_fan;ob.matrix_world=world
 if id=='mb_asus_b650a':
  # ASUS manual 2-1 / 2-2: cap stays on the plate until CPU retention closes.
  # Separate functional geometry; cosmetic stamped lettering remains deferred.
  prefixes=[]
  x,y,z=next(p['position_m'] for p in anchors if p['name']=='cpu_install')
  bpy.ops.mesh.primitive_cube_add(size=1,location=(x+.0025,-z,y));cap=bpy.context.object;cap.name='cpu_transport_cover';cap.scale=(.0015,.044,.042)
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  mat=bpy.data.materials.new('motion_protective_cap_polymer');mat.use_nodes=True;mat.diffuse_color=(.045,.05,.055,1);mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.045,.05,.055,1);cap.data.materials.append(mat)
  bevel=cap.modifiers.new('cap_edge_radius','BEVEL');bevel.width=.0004;bevel.segments=2
  world=cap.matrix_world.copy();cap.parent=bpy.data.objects['cpu_load_plate_pivot'];cap.matrix_world=world
  for n in range(3):
   end=Vector(next(p['position_m'] for p in anchors if p['name']=='m2_screw_'+str(n)));start=Vector(next(p['position_m'] for p in anchors if p['name']=='m2_install_'+str(n)))
   d=(start-end).normalized();open_direction=Vector((0,-d.z,d.y));center=end+Vector((.0015,0,0))
   latch=bpy.data.objects.new('m2_q_latch_'+str(n),None);bpy.context.collection.objects.link(latch);latch.location=(center.x,-center.z,center.y);bpy.context.view_layer.update()
   point=center+open_direction*.003
   bpy.ops.mesh.primitive_cube_add(size=1,location=(point.x,-point.z,point.y));arm=bpy.context.object;arm.name='m2_q_latch_arm_'+str(n);arm.scale=(.0015,.008,.0025);arm.rotation_euler.x=math.atan2(open_direction.y,-open_direction.z);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);arm.data.materials.append(mat)
   world=arm.matrix_world.copy();arm.parent=latch;arm.matrix_world=world
   m2_latches.append({'node':latch.name,'target':'ssd'+str(n),'rangeDegrees':-90})
 elif id=='cooler_laminar':prefixes=['pushpin_head']
 elif id=='cooler_le520':prefixes=['am4_fastener','am5_fastener','lga1700_fastener']
 elif id=='cooler_le520_radiator':prefixes=['radiator_case_screw']
 else:
  prefixes=['cooler_mount_screw']
  # The baseline towers have mounting anchors but no independent crossbar
  # screw geometry. Add functional screws only at those declared positions.
  steel=bpy.data.materials.get('silver') or bpy.data.materials.new('motion_mount_steel')
  steel.diffuse_color=(.42,.45,.48,1)
  for n,anchor in enumerate(x for x in anchors if x['name'].startswith('mount_screw_')):
   x,y,z=anchor['position_m'];bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.002,depth=.004,location=(x,-z,y),rotation=(0,1.57079632679,0));ob=bpy.context.object;ob.name='cooler_mount_screw'+('' if n==0 else '.'+str(n).zfill(3));ob.data.materials.append(steel)

 for prefix in prefixes:
  objects=sorted([o for o in bpy.context.scene.objects if o.type=='MESH' and (o.name==prefix or (o.name.startswith(prefix+'.') and o.name[len(prefix)+1:].isdigit()))],key=lambda o:o.name)
  for n,ob in enumerate(objects):
   corners=[ob.matrix_world@Vector(p) for p in ob.bound_box];center=sum(corners,Vector())/8
   pivot=bpy.data.objects.new('motion_'+prefix+'_'+str(n),None);bpy.context.collection.objects.link(pivot);pivot.parent=ob.parent;pivot.matrix_world.translation=center;bpy.context.view_layer.update()
   suffix=ob.name[len(prefix):];recess=bpy.data.objects.get(prefix+'_driver_recess'+suffix);children=[ob]+([recess] if recess else [])
   for child in children:
    world=child.matrix_world.copy();child.parent=pivot;child.matrix_world=world
   position=[center.x,center.z,-center.y]
   bindings.append({'node':pivot.name,'kind':'pushpin' if id=='cooler_laminar' else 'screw','index':n,'kit':prefix.split('_')[0] if id=='cooler_le520' else None,'axis':[1,0,0],'travelM':.002,'practiceTurns':3})
   if id in ['cooler_le520','cooler_le520_radiator']:
    name=('mount_'+prefix+'_'+str(n))
    anchors.append({'name':name,'node':pivot.name,'position_m':position,'confidence':'existing_mesh_fastener_center; not torque specification'})
 assert bindings or id=='mb_asus_b650a',('No functional geometry',id)
 # Save before export batching; hierarchy is editable in the separate copy.
 blend=ROOT/'assets-src/blender'/f'{id}_motion_r001.blend';source=ROOT/'assets-src/exports'/f'{id}_motion_r001.glb'
 bpy.ops.wm.save_as_mainfile(filepath=str(blend),check_existing=False)
 protected={b['node'] for b in bindings}|{p['node'] for p in a['movingParts']}|{'cpu_transport_cover','motion_service_fan'}|{o.name for o in bpy.context.scene.objects if o.name.startswith(('m2_cover_','m2_q_latch_'))}
 groups={}
 for ob in list(bpy.context.scene.objects):
  if ob.type=='CURVE':
   bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
 for ob in list(bpy.context.scene.objects):
  if ob.type!='MESH':continue
  p=ob;skip=False
  while p:
   if p.name in protected or p.name.startswith('mounting_'):skip=True
   p=p.parent
  if skip:continue
  bpy.context.view_layer.objects.active=ob
  for mod in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
  groups.setdefault(tuple(m.name if m else '' for m in ob.data.materials),[]).append(ob)
 for key,group in groups.items():
  if len(group)<2:continue
  bpy.ops.object.select_all(action='DESELECT')
  for ob in group:ob.select_set(True)
  bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join()
 bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=str(source),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_extras=True)
 raw=source.read_bytes();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 assert all(b['node'] in {n.get('name') for n in g['nodes']} for b in bindings)
 assert not any('uri' in x for x in g.get('images',[]))
 url='/assets/models/motion/'+source.name;dest=ROOT/'public'/url.lstrip('/');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
 out.append({**a,'source':str(source),'blend':str(blend),'url':url+'?v='+hashlib.sha256(raw).hexdigest()[:12],'sha256':hashlib.sha256(raw).hexdigest(),'blendSha256':hashlib.sha256(blend.read_bytes()).hexdigest(),'bytes':len(raw),'revision':'motion_r001','nodes':[{'index':i,'name':n.get('name',str(i)),'children':n.get('children',[])} for i,n in enumerate(g['nodes'])],'anchors':anchors,'motionBindings':bindings,'m2Latches':m2_latches,'serviceFanNode':service_fan.name if service_fan else None,'baselineSha256':a['sha256']})
 print('MOTION_RIG',id,len(bindings),len(raw),flush=True)
(ROOT/'src/assets/motion-catalogue.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
(ROOT/'assets-src/reports/motion-rigs.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
