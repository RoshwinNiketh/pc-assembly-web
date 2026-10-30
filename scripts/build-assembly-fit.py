"""Assembly-fit revisions from immutable selected .blend sources; no baseline overwrite.
Run with Blender --background --python scripts/build-assembly-fit.py.
"""
import bpy,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
base=json.loads((ROOT/'src/assets/web-catalogue.json').read_text());motion=json.loads((ROOT/'src/assets/motion-catalogue.json').read_text())
base=[next((m for m in motion if m['id']==a['id']),a) for a in base]
out=[]
def B(p):return Vector((p[0],-p[2],p[1]))
def box(name,p,size,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=B(p));o=bpy.context.object;o.name=name;o.scale=(size[0],size[2],size[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
def anchor(a,name,p):
 ob=bpy.data.objects.get('anchor__'+name)
 if ob is None:ob=bpy.data.objects.new('anchor__'+name,None);bpy.context.collection.objects.link(ob)
 ob.location=B(p)
 a['anchors']=[x for x in a['anchors'] if x['name']!=name]+[{'name':name,'node':ob.name,'position_m':p,'confidence':'assembly_fit_measured_geometry'}]
for source in base:
 id=source['id']
 if not id.startswith(('mb_','gpu_')) and id not in ['psu_sf750','case_lancool_216','case_lancool_216_aio','cooler_u12s_redux','cooler_ax120','case_nr200p']:continue
 a=json.loads(json.dumps(source));bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False);bpy.context.view_layer.update()
 if id in ['cooler_u12s_redux','cooler_ax120']:
  anchor(a,'fan_cable',[.044 if id=='cooler_u12s_redux' else .034,.054,-.054])
 elif id=='case_nr200p':
  # Mini-ITX slot is near the board bottom, not the ATX slot row used by the old case.
  # Correct the chassis aperture and removable covers; motherboard and PCIe seating stay fixed.
  shift=.04766
  for o in bpy.context.scene.objects:
   if o.name.startswith('pcie_slot_cover_') and o.type=='EMPTY':o.location.z-=shift
  for x in a['anchors']:
   if x['name'].startswith('pcie_cover_screw_'):
    x['position_m'][1]-=shift;bpy.data.objects[x['node']].location.z-=shift
  for part in a['movingParts']:
   if part['node'].startswith('pcie_slot_cover_'):part['pivot_gltf_m'][1]-=shift
  rear=bpy.data.objects['rear_panel'];mat=rear.data.materials[0]
  fill=box('temporary_old_slot_fill',[.022,.142,.186],[.086,.044,.002],mat)
  bpy.context.view_layer.objects.active=rear;mod=rear.modifiers.new('close_old_slot_row','BOOLEAN');mod.operation='UNION';mod.object=fill;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(fill,do_unlink=True)
  cutter=box('temporary_ITX_expansion_aperture',[.005,.0875,.186],[.122,.065,.010],mat)
  bpy.context.view_layer.objects.active=rear;mod=rear.modifiers.new('ITX_slot_aperture','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
 elif id.startswith('case_'):

  # Cable-management notch in the shroud behind the tray. Retain all chassis panels.
  shroud=bpy.data.objects['psu_shroud_original_top'];mat=shroud.data.materials[0]
  cutter=box('temporary_cable_pass_through',[-.098,.117,-.065],[.025,.018,.040],mat)
  bpy.context.view_layer.objects.active=shroud;mod=shroud.modifiers.new('cable_management_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
  anchor(a,'cable_shroud_pass',[-.098,.117,-.065])
 elif id.startswith('mb_'):

  if id=='mb_b550i_aorus':
   # Saved manufacturer front photograph: CPU_FAN at the top DIMM end; F_PANEL below ATX.
   old=next(x['position_m'] for x in a['anchors'] if x['name']=='fan_header_0')
   new=[.0078,(.5-(103-78)/822)*.170,(.5-(742-52)/818)*.170]
   delta=B(new)-B(old)
   for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    pts=[o.matrix_world@Vector(v) for v in o.bound_box];center=sum(pts,Vector())/8
    if o.name.startswith('header_0_') or (o.name.startswith('header_square_gold_pins') and abs(center.y+B(old).y*-1)<.006 and abs(center.z-old[1])<.003):o.location+=delta
   anchor(a,'fan_header_0',new)
   anchor(a,'front_panel',[.0078,(.5-(437-78)/822)*.170,(.5-(842-52)/818)*.170])
  # Only the portion beyond the PCB rear edge is shortened. PCB, slots, mounts stay fixed.
  edge=a['pcbDimensionsMm'][2]/2000
  for o in bpy.context.scene.objects:
   if o.type!='MESH':continue
   inv=o.matrix_world.inverted()
   for v in o.data.vertices:
    w=o.matrix_world@v.co;z=-w.y
    if z>edge: w.y=-(edge+(z-edge)*.12);v.co=inv@w
 elif id.startswith('gpu_'):
  gold=bpy.data.objects.get('PCIe_gold_finger').data.materials[0];pcb=bpy.data.objects['PCIe_edge_PCB'].data.materials[0]
  for o in list(bpy.context.scene.objects):
   if o.name.startswith(('PCIe_gold_finger','PCIe_edge_PCB','web_GPU_power_socket','web_power_contact')):bpy.data.objects.remove(o,do_unlink=True)
  # 11 + 71 pads per face, 1 mm pitch, with a 3 mm key gap; 1.6 mm PCB.
  for lo,hi,count in [(-.0545,.0175,71),(.0205,.0325,11)]:
   box('PCIe_keyed_edge_PCB',(.005,0,(lo+hi)/2),(.010,.0016,hi-lo),pcb)
   for side in [-1,1]:
    for n in range(count):box('PCIe_gold_contact',(.0035,side*.00084,lo+.001+n*.001),(.0064,.00008,.0007),gold)
  anchor(a,'pcie_mating',[.006,0,.020])
  # Existing recessed socket geometry faces +X; redundant solid web socket was removed.
  p=next(x['position_m'] for x in a['anchors'] if x['name']=='gpu_power');p=[p[0]-.0015,p[1],p[2]]
  anchor(a,'gpu_power',p)
  if id=='gpu_rx7800xt':anchor(a,'gpu_power_1',[p[0],p[1],p[2]+.012])
 else:
  # Centres of the actual Type5 socket meshes, not a shared arbitrary point.
  for n,p in [(0,[-.040,-.012,-.0525]),(1,[-.040,.012,-.0525]),(2,[-.015,.012,-.0525]),(5,[.010,.012,-.0525])]:anchor(a,'modular_connector_'+str(n),p)
 blend=ROOT/'assets-src/blender'/f'{id}_assembly_r001.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),check_existing=False)
 protected={x['node'] for x in a['movingParts']}|{x['node'] for x in a.get('motionBindings',[])}|{x['node'] for x in a.get('m2Latches',[])}|{'cpu_transport_cover','case_side_panel','case_side_steel_panel','motion_service_fan'}
 groups={}
 for o in list(bpy.context.scene.objects):
  if o.type=='CURVE':
   bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
 for o in list(bpy.context.scene.objects):
  if o.type!='MESH':continue
  p=o;skip=False
  while p:
   if p.name in protected:skip=True
   p=p.parent
  if skip:continue
  bpy.context.view_layer.objects.active=o
  for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
  groups.setdefault(tuple(m.name if m else '' for m in o.data.materials),[]).append(o)
 for group in groups.values():
  if len(group)<2:continue
  bpy.ops.object.select_all(action='DESELECT')
  for o in group:o.select_set(True)
  bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join()
 dest=ROOT/'public/assets/models/assembly'/f'{id}_assembly_r001.glb';dest.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_extras=True)
 raw=dest.read_bytes();sha=hashlib.sha256(raw).hexdigest();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 out.append({**a,'url':'/assets/models/assembly/'+dest.name+'?v='+sha[:12],'source':str(dest),'blend':str(blend),'sha256':sha,'bytes':len(raw),'revision':'assembly_r001','baselineSha256':source['sha256'],'nodes':[{'index':i,'name':n.get('name',str(i)),'children':n.get('children',[])} for i,n in enumerate(g['nodes'])]})
 print('ASSEMBLY_FIT',id,flush=True)
(ROOT/'src/assets/assembly-catalogue.json').write_text(json.dumps(out,indent=2)+'\n')
