import bpy,os,json,hashlib
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a=json.load(open(os.path.join(ROOT,'src/assets/web-catalogue.json'),encoding='utf-8'))
checks=[]
for entry in a:
 bpy.ops.wm.open_mainfile(filepath=entry['blend'],load_ui=False)
 if entry['id'].startswith('mb_'):
  mesh=next((o for o in bpy.data.objects if o.name in ['PCB','170mm_ITX_PCB']),None)
  if mesh:
   pts=[mesh.matrix_world@Vector(v) for v in mesh.bound_box];dims=[(max(v[i] for v in pts)-min(v[i] for v in pts))*1000 for i in [0,2,1]]
   target=[170,170] if entry['id']=='mb_b550i_aorus' else [244,244] if entry['id']=='mb_gigabyte_b550m' else [305,244]
   delta=[abs(dims[1]-target[0]),abs(dims[2]-target[1])];checks.append({'asset':entry['id'],'check':'PCB nominal outline','measured_mm':dims[1:],'expected_mm':target,'tolerance_mm':.5,'pass':max(delta)<.5})
 if entry['id'] in ['cooler_ax120','cooler_u12s_redux']:
  meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('aluminium_fin','fan_square_frame','TL_C','NF_P','heatpipe','coldplate'))]
  pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
  dims=[(max(v[i] for v in pts)-min(v[i] for v in pts))*1000 for i in [0,2,1]]
  expected=[148,120,71] if entry['id']=='cooler_ax120' else [158,125,71]
  checks.append({'asset':entry['id'],'check':'heatsink/fan body excluding optional mounting kits','measured_mm':dims,'expected_mm':expected,'tolerance_mm':2,'pass':max(abs(x-y) for x,y in zip(dims,expected))<2})
 checks.append({'asset':entry['id'],'check':'editable Blender reopen','pass':True})
json.dump(checks,open(os.path.join(ROOT,'assets-src/reports/accuracy-checks.json'),'w'),indent=2)
print('ACCURACY_CHECKS',json.dumps([x for x in checks if not x['pass']]),flush=True)
