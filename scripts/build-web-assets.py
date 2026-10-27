"""PC Labz web-only revisions. Never writes into the source library."""
import bpy,json,os,math,hashlib
from mathutils import Vector, Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
delivery=os.path.join(ROOT,'assets-src','web-delivery.json')
if os.path.exists(delivery) and any(a.get('revision','web_r001')>'web_r001' for a in json.load(open(delivery,encoding='utf-8'))['assets']):
 raise SystemExit('Legacy r001 regeneration would supersede newer reviewed assets. Use npm run assets:motherboards for the four current board revisions. Preserve newer revisions before rebuilding legacy assets.')
OUT=os.path.join(ROOT,'assets-src','blender');GLB=os.path.join(ROOT,'public','assets','models','web')
os.makedirs(OUT,exist_ok=True);os.makedirs(GLB,exist_ok=True)
BASE=json.load(open(os.path.join(ROOT,'src/assets/catalogue.json'),encoding='utf-8'))
REF=json.load(open(os.path.join(ROOT,'assets-src/references/sources.json')))
report=[];entries=[]
def B(p):return Vector((p[0],-p[2],p[1]))
def mat(name,c,metal=0,rough=.45):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
def materials():
 global black,silver,gold,pcb,white,blue,copper
 black=mat('web_graphite',(.025,.032,.04));silver=mat('web_brushed_aluminium',(.43,.47,.51),.7);gold=mat('web_gold_contacts',(.73,.47,.12),.7);pcb=mat('web_matte_pcb',(.025,.045,.037));white=mat('web_labels',(.8,.84,.86));blue=mat('web_USB_blue',(.02,.15,.35));copper=mat('web_copper',(.55,.23,.08),.8)
def box(name,p,s,m= None,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=B(p));o=bpy.context.object;o.name=name;o.dimensions=(s[0],s[2],s[1]);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if m:o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('edge highlights','BEVEL');mod.width=bevel;mod.segments=2
 return o
def cyl(name,p,r,depth,m,axis='X',vertices=16):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=B(p));o=bpy.context.object;o.name=name
 direction=B({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[axis]);o.rotation_euler=direction.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def text(name,value,p,size=.003):
 bpy.ops.object.text_add(location=B(p));o=bpy.context.object;o.name=name;o.data.body=value;o.data.size=size;o.data.extrude=.00001;o.data.materials.append(white)
 # Text front normal +X, text horizontal toward -Z and vertical +Y.
 o.rotation_euler=(math.pi/2,0,math.pi/2);bpy.ops.object.convert(target='MESH');return o

def anchor(name,p):
 o=bpy.data.objects.new('anchor__'+name,None);bpy.context.collection.objects.link(o);o.location=B(p);return o

def hose(name,points,r=.004):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;c.resolution_u=10
 sp=c.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for bp,p in zip(sp.bezier_points,points):bp.co=B(p);bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(black);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False);return o

def new_board():
 box('170mm_ITX_PCB',(0,0,0),(.0016,.17,.17),pcb,.0004)
 box('AM4_socket',(.003,.012,.012),(.006,.051,.051),black)
 box('socket_contact_field',(.0062,.012,.012),(.0006,.039,.039),black)
 for y in range(12):
  for z in range(12):cyl('PGA_socket_hole',(.0067,-.006+y*.0032,-.006+z*.0032),.00035,.0004,black)
 # Product-specific AORUS I/O shroud, left/top VRMs and two DDR4 slots.
 box('AORUS_IO_shroud',(.019,.02,.071),(.038,.117,.027),black,.002)
 for zz in [.05,.056,.062,.068]:box('VRM_fin',(.023,.066,zz),(.045,.028,.002),silver)
 box('M2_thermal_guard',(.014,-.041,.013),(.026,.025,.08),black,.001)
 for i,z in enumerate([-.055,-.067]):
  box('DDR4_slot_'+str(i),(.005,.007,z),(.009,.142,.006),black)
  for y in [-.068,.082]:box('dimm_'+str(i)+'_latch_'+str(y),(.008,y,z),(.012,.009,.009),white)
  anchor('ram_'+('A1' if i==0 else 'B1'),(.006,.007,z))
 box('PCIEX16',(.005,-.067,.005),(.009,.009,.09),black)
 box('pcie_latch',(.009,-.067,-.043),(.01,.012,.008),white)
 box('ATX24',(.008,.022,-.079),(.016,.051,.01),black)
 box('EPS8',(.007,.079,.032),(.014,.01,.021),black)
 for i in range(6):
  for j in range(2):box('SATA_pin',(.017,-.065+i*.002,.069+j*.004),(.002,.001,.002),gold)
 for y in [-.055,-.024,.007,.036]:
  box('USB_stack_support',(.012,y,.083),(.024,.016,.014),silver)
  box('USB_A_port',(.013,y,.0905),(.014,.008,.0015),blue)
 box('HDMI',(.008,-.069,.083),(.012,.011,.015),silver)
 box('RJ45',(.013,.058,.083),(.025,.016,.016),silver)
 for y in [.056,.069]:cyl('WiFi_SMA',(.009,y,.094),.003,.01,gold,'Z')
 for y in [-.065,-.055,-.045]:cyl('Audio_jack',(.007,y,.092),.003,.009,black,'Z')
 for i in range(20):
  y=-.06+(i%5)*.026;z=-.038+(i//5)*.024
  if abs(y-.012)>.028 or abs(z-.012)>.028:box('SMD_controller_'+str(i),(.0015,y,z),(.002,.006,.005),black)
 anchors={'motherboard_mount':(0,0,0),'cpu_install':(.006,.012,.012),'cooler_contact':(.01,.012,.012),'gpu_install':(.004,-.067,.05),'m2_install_0':(.003,-.043,.045),'m2_screw_0':(.003,-.043,-.035),'m2_install_1':(-.002,-.01,.04),'atx_power':(.018,.022,-.079),'eps_power':(.014,.079,.032),'fan_header_0':(.006,.076,-.01),'front_panel':(.006,-.079,-.065)}
 for n,p in anchors.items():anchor(n,p)
 for i,(y,z) in enumerate([(-.078,-.078),(-.078,.078),(.078,-.078),(.078,.078)]):
  cyl('mount_land_'+str(i),(.001,y,z),.0035,.0003,silver);anchor('board_screw_'+str(i),(.002,y,z))
 for i,(dy,dz) in enumerate([(-.027,-.045),(-.027,.045),(.027,-.045),(.027,.045)]):anchor('cooler_mount_'+str(i),(.002,.012+dy,.012+dz))
 pivot=bpy.data.objects.new('cpu_retention_lever_pivot',None);bpy.context.collection.objects.link(pivot);pivot.location=B((.007,-.015,.04))
 lever=cyl('AM4_locking_lever',(.007,.01,.04),.001,.05,silver,'Y');world=lever.matrix_world.copy();lever.parent=pivot;lever.matrix_world=world
 for slot,z in [('A1',-.055),('B1',-.067)]:
  pivot=bpy.data.objects.new('dimm_'+slot+'_latch',None);bpy.context.collection.objects.link(pivot);pivot.location=B((.007,-.068,z))
  handle=box('DIMM_latch_handle_'+slot,(.008,-.068,z),(.012,.009,.009),white);world=handle.matrix_world.copy();handle.parent=pivot;handle.matrix_world=world
 for y in [.048,.058]:
  for z in [-.032,-.018,-.004,.01,.024,.038]:box('VRM_power_stage',(.005,y,z),(.008,.007,.008),black)
 for i in range(70):
  y=-.075+(i%10)*.015;z=-.075+(i//10)*.024
  if abs(y-.012)>.032 or abs(z-.012)>.032:box('SMD_resistor_'+str(i),(.0011,y,z),(.0006,.0018,.001),silver)
 text('board_product','B550I AORUS PRO AX',(.002,-.024,.05),.004)
 return anchors

def new_psu():
 box('SFX_steel_housing',(0,0,0),(.125,.0635,.1),black,.001)
 # Recessed fan face, grille wires and internal fan visible through the opening.
 cyl('92mm_fan',(.0,.030,0),.044,.003,black,'Y',48)
 for i in range(9):box('fan_grille_'+str(i),(-.04+i*.01,.0312,0),(.001,.001,.085),silver)
 box('AC_inlet',(0,0,.0505),(.028,.021,.003),black)
 for x in [-.008,0,.008]:box('IEC_pin',(x,0,.0525),(.002,.006,.002),silver)
 box('power_switch',(.037,0,.052),(.014,.019,.003),black)
 for i in range(4):
  for j in range(2):box('Type5_socket_'+str(i)+'_'+str(j),(-.04+i*.025,-.012+j*.024,-.051),(.018,.017,.003),black)
 for i,p in enumerate([(-.05,-.024,.049),(.05,-.024,.049),(-.05,.024,.049),(.05,.024,.049)]):anchor('mount_screw_'+str(i),p)
 anchor('mount_rear',(0,0,.05));anchor('modular_connector_0',(-.03,0,-.053));anchor('AC_input',(0,0,.053));text('model_label','SF750 / 750W',(.0626,-.018,.04),.006)


def correct(a):
 id=a['id'];notes=[]
 if id.startswith('case_lancool'):
  # The floor filter and vented shroud are different surfaces: retain official shroud perforation.
  for o in list(bpy.data.objects):
   if o.name.startswith('bottom_filter_vent_bridge'):
    centre=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
    if centre.y>0: bpy.data.objects.remove(o,do_unlink=True)
  box('web_solid_forward_floor',(0,.019,-.115),(.201,.001,.22),black)
  # Move rear-fan assembly upward 12mm as one assembly, preserving its pivot.
  for o in bpy.data.objects:
   if o.parent and 'rear_exhaust' in o.parent.name:continue
   if o.name.startswith('rear_exhaust'):o.location.z+=.012
  box('web_drive_cage_side_access_support',(-.053,.066,-.10),(.002,.08,.095),black)
  notes+=['Limited floor-filter slots to PSU region; preserved perforated shroud (not the floor).','Rear fan/pivot raised together 12 mm for I/O separation; visual fit estimate.','Added side-access cage support; no HDD product is currently selectable.']
 if id=='case_nr200p':
  # Structural detail from original NR200P, not V2/MAX.
  for z in [-.175,.175]:box('web_reinforced_frame',(0,.282,z),(.17,.006,.01),black)
  box('web_SFX_front_bracket',(.026,.215,-.11),(.129,.006,.105),black)
  for i in range(16):box('web_front_panel_perforation',(-.072+i*.009,.15,-.188),(.002,.21,.001),black)
  notes+=['Added original-model SFX bracket, reinforcement and front detail; estimated inaccessible internal geometry.']
 if id=='cooler_u12s_redux':
  for ob in bpy.data.objects:
   if ob.name in ['mounting_am4','mounting_am5']:ob.rotation_euler.x+=math.pi/2
  notes+=['Corrected AMD bracket axis; 71 mm body/fan depth is distinct from the optional mounting-kit envelope.']
 if id.startswith('cooler_') and id!='cooler_le520_radiator':
  if id in ['cooler_u12s_redux','cooler_ax120','cooler_le520']:
   for y in [-.039,.039]:
    box('web_mount_bridge_support',(.005,y,0),(.003,.009,.065),silver)
    cyl('web_captive_mount_spacer',(.003,y,0),.003,.006,silver)
   notes+=['Added supported captive-mount hardware. Platform brackets remain separate named groups; viewer selects one kit.']
  if id=='cooler_laminar':
   for y,z in [(-.039,-.039),(-.039,.039),(.039,-.039),(.039,.039)]:
    box('web_RM1_pushpin_arm',(.009,y*.75,z*.75),(.004,.024,.01),black)
   notes+=['Added connected push-pin support arms; RM1 is restricted to supported 65 W Intel CPUs and cannot be used with catalogue K CPUs.']
 if id.startswith('mb_'):
  # Support each external I/O stack back to the PCB; preserve source port profiles.
  for o in list(bpy.data.objects):
   if o.type=='MESH' and any(o.name.startswith(p) for p in ['USB_A','USB_C','HDMI','DisplayPort','RJ45','rear_audio']):
    pts=[o.matrix_world@Vector(v) for v in o.bound_box];c=sum(pts,Vector())/8
    if c.x>.002:box('web_IO_PCB_support',(c.x/2,c.z,-c.y),(max(.001,c.x),.002,.003),black)
  notes+=['Added PCB-connected I/O support geometry; nominal PCB and total accessory bounds reported separately.']
 if id.startswith('gpu_'):
  p=next((x['position_m'] for x in a['anchors'] if x['name']=='gpu_power'),[.1,0,0])
  box('web_GPU_power_socket',p,(.012,.012,.022 if 'rx' not in id else .032),black)
  for i in range(12 if 'rx' not in id else 16):box('web_power_contact',(p[0]+.0065,p[1]+(i%2)*.003-.0015,p[2]+(i//2)*.003-.009),(.001,.0018,.0018),gold)
  notes+=['Added recessed power socket/contact geometry; cable type is product-specific. Existing display ports annotated by web hotspot metadata.']
 if id.startswith('psu_'):
  box('web_internal_PCB',(0,-.025,0),(.12,.002,.105),pcb)
  for x in [-.032,.025]:cyl('web_internal_capacitor',(x,-.006,.025),.011,.033,black,'Y')
  for z in [-.025,-.012,0]:box('web_internal_heatsink',(0,-.009,z),(.09,.028,.003),silver)
  box('web_IEC_inlet_back',(0,0,.06),(.03,.022,.003),black)
  notes+=['Added illustrative opaque inlet housing and internal PCB/heatsinks; not an electrical servicing model.']
 if id.startswith('ram_'):
  text('web_capacity_label','16 GB DDR5' if 'ddr5' in id else '8 GB DDR4',(.023,0,.005),.005)
  notes+=['Added per-module capacity label tied to documented SKU.']
 return notes


def export_entry(a,notes):
 id=a['id'];blend=os.path.join(OUT,id+'_web_r001.blend');out=os.path.join(GLB,id+'_web_r001.glb')
 # Export visible meshes plus every named empty; convert labels and evaluated modifiers.
 bpy.ops.object.select_all(action='DESELECT')
 for o in bpy.context.scene.objects:
  if o.type in ['MESH','EMPTY'] and not o.hide_render:o.hide_set(False);o.select_set(True)
 bpy.ops.wm.save_as_mainfile(filepath=blend,check_existing=False)
 # Batch static meshes by material for browser draw-call cost. Editable .blend retains named parts.
 protected={p['node'] for p in a.get('movingParts',[])}
 buckets={}
 for ob in list(bpy.context.scene.objects):
  if ob.type!='MESH' or ob.hide_render:continue
  chain=[ob];par=ob.parent
  while par:chain.append(par);par=par.parent
  if any(n.name in protected or any(t in n.name.lower() for t in ['case_side','case_right','case_top','case_front','mounting_am','mounting_lga']) for n in chain):continue
  if len(ob.data.materials)!=1:continue
  buckets.setdefault(ob.data.materials[0].name,[]).append(ob)
 for key,group in buckets.items():
  if len(group)<2:continue
  bpy.ops.object.select_all(action='DESELECT')
  for ob in group:
   world=ob.matrix_world.copy();ob.parent=None;ob.matrix_world=world;ob.hide_set(False);ob.select_set(True);bpy.context.view_layer.objects.active=ob
   for modifier in list(ob.modifiers):
    if modifier.type in ['BEVEL','WEIGHTED_NORMAL']:bpy.ops.object.modifier_apply(modifier=modifier.name)
  bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join();group[0].name='web_static_'+key
 bpy.ops.object.select_all(action='DESELECT')
 for ob in bpy.context.scene.objects:
  if ob.type in ['MESH','EMPTY'] and not ob.hide_render:ob.select_set(True)
 bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_extras=True,export_animations=False)
 raw=open(out,'rb').read();g=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')]);nodes=g.get('nodes',[]);names={n.get('name') for n in nodes}
 new=dict(a);new.update({'url':'/assets/models/web/'+os.path.basename(out),'source':out,'blend':blend,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'nodes':[{'index':i,'name':n.get('name','node_'+str(i)),'children':n.get('children',[])} for i,n in enumerate(nodes)],'revision':'web_r001','originalSource':a.get('source'),'corrections':notes,'referenceUrl':REF.get(id,REF.get(id.replace('_aio',''),'')),'status':'WEB_REVIEW_CANDIDATE'})
 # Newly authored anchors are read from their Blender world frame and converted to glTF.
 new['anchors']=[{'name':o.name[8:],'node':o.name,'position_m':[o.matrix_world.translation.x,o.matrix_world.translation.z,-o.matrix_world.translation.y],'rotation_quaternion_xyzw':[0,0,0,1],'confidence':'layout_estimate','coordinate_frame':'asset_local_gltf_Y_up','units':'metres'} for o in bpy.context.scene.objects if o.name.startswith('anchor__')]
 new['missingNodes']=[p['node'] for p in a.get('movingParts',[]) if p['node'] not in names]
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=out)
 pts=[o.matrix_world@Vector(p) for o in bpy.context.scene.objects if o.type=='MESH' for p in o.bound_box]
 dims=[(max(p[i] for p in pts)-min(p[i] for p in pts))*1000 for i in range(3)] if pts else [0,0,0]
 new['dimensionsMm']=[dims[0],dims[2],dims[1]]
 new['warnings']=[w for w in a.get('warnings',[]) if 'no compatible board' not in w.lower()]+['Web geometry is educational, not tolerance-certified CAD.']
 entries.append(new);report.append({'id':id,'blend':blend,'glb':out,'sha256':new['sha256'],'dimensionsMm':new['dimensionsMm'],'missingNodes':new['missingNodes'],'changes':notes})
 print('WEB_EXPORT_OK',id,flush=True)

for a in BASE:
 bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False);materials();notes=correct(a);export_entry(a,notes)
for id,name,fn in [('mb_b550i_aorus','B550I AORUS PRO AX (rev. 1.0)',new_board),('psu_sf750','Corsair SF750 (2024)',new_psu)]:
 bpy.ops.wm.read_factory_settings(use_empty=True);materials();fn()
 a={'id':id,'kind':'product','name':name,'anchors':[],'movingParts':[],'animations':[],'textures':0,'warnings':[],'frame':'X outward, Y up, Z rearward; metres'}
 if id=='mb_b550i_aorus':a['movingParts']=[{'node':'cpu_retention_lever_pivot','axis_gltf':'Z','range_degrees':[0,90]}]+[{'node':'dimm_'+slot+'_latch','axis_gltf':'Z','range_degrees':[0,35]} for slot in ['A1','B1']]
 export_entry(a,['New Blender-authored product model from manufacturer dimensions and layout imagery. Internal/connector details are visual estimates.'])
# Training hardware: actual authored GLB connector bodies, not product stand-ins.
for id,pins,w in [('plug_atx24',24,.051),('plug_eps8',8,.021),('plug_pcie8',8,.021),('plug_gpu16',16,.022),('plug_fan4',4,.01),('plug_front2',2,.005)]:
 bpy.ops.wm.read_factory_settings(use_empty=True);materials();box('keyed_plug',(0,0,0),(.016,.01,w),black,.0006);box('locking_tab',(.002,.006,0),(.01,.003,.007),black)
 for n in range(pins):box('contact_'+str(n),(.0085,(n%2)*.004-.002,(n//2)*.004-w/2+.003),(.001,.002,.002),gold)
 anchor('mating',(.009,0,0));a={'id':id,'kind':'tool','name':id,'anchors':[],'movingParts':[],'animations':[],'textures':0,'warnings':[],'frame':'Metres; connector profile illustrative'};export_entry(a,['Blender-authored training connector with pin-count/key distinction; PSU-end wiring is specific to selected PSU, not interchangeable.'])
for id in ['screw_m3','paste_tool']:
 bpy.ops.wm.read_factory_settings(use_empty=True);materials()
 if id=='screw_m3':
  cyl('threaded_shaft',(0,0,0),.0015,.006,silver);cyl('cross_head',(.0035,0,0),.003,.0015,silver);box('driver_slot',(.0043,0,0),(.0001,.0005,.004),black)
 else:
  cyl('paste_syringe',(0,0,0),.006,.06,silver);cyl('plunger',(-.04,0,0),.008,.012,black);cyl('nozzle',(.035,0,0),.002,.012,black)
 a={'id':id,'kind':'tool','name':id,'anchors':[],'movingParts':[],'animations':[],'textures':0,'warnings':[],'frame':'Metres; training tool'};export_entry(a,['Blender-authored training tool.'])
# A documented RM1-compatible boxed processor, sharing the mechanical LGA1700 package family.
a=dict(next(x for x in BASE if x['id']=='cpu_i5_14600k'));bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False);materials()
for ob in list(bpy.data.objects):
 if ob.name=='cpu_model':bpy.data.objects.remove(ob,do_unlink=True)
text('cpu_model','i5-14400',(.0045,-.005,.008),.003)
a.update({'id':'cpu_i5_14400','name':'Intel Core i5-14400','source':None});REF['cpu_i5_14400']='https://www.intel.com/content/www/us/en/support/articles/000089190/processors/intel-core-processors.html'
export_entry(a,['New web-only LGA1700 package variant with i5-14400 marking. Intel documents this boxed CPU with RM1. Underside contacts are illustrative.'])
json.dump(entries,open(os.path.join(ROOT,'src/assets/web-catalogue.json'),'w'),indent=2)
json.dump(report,open(os.path.join(ROOT,'assets-src/reports/web-revisions.json'),'w'),indent=2)
print('ALL_WEB_ASSETS_DONE',len(entries),flush=True)

