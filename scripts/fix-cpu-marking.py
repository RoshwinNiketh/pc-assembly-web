import bpy,json,os,hashlib,shutil
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
catpath=os.path.join(ROOT,'src/assets/web-catalogue.json');data=json.load(open(catpath,encoding='utf-8'));a=next(x for x in data if x['id']=='cpu_i5_14400')
bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False)
for ob in bpy.data.objects:
 if ob.name=='cpu_model':ob.location.x=.0045
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=a['blend'])
bpy.ops.export_scene.gltf(filepath=a['source'],export_format='GLB',export_yup=True,export_apply=True,export_animations=False)
raw=open(a['source'],'rb').read();a['sha256']=hashlib.sha256(raw).hexdigest();a['blendSha256']=hashlib.sha256(open(a['blend'],'rb').read()).hexdigest();a['bytes']=len(raw);a['url']='/assets/models/web/cpu_i5_14400_web_r001.glb?v='+a['sha256'][:12]
g=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')]);a['nodes']=[{'index':i,'name':n.get('name','node_'+str(i)),'children':n.get('children',[])} for i,n in enumerate(g['nodes'])]
pts=[ob.matrix_world@Vector(v) for ob in bpy.data.objects if ob.type=='MESH' for v in ob.bound_box];a['dimensionsMm']=[(max(v[i] for v in pts)-min(v[i] for v in pts))*1000 for i in [0,2,1]]
shutil.copyfile(a['source'],os.path.join(ROOT,'public/assets/models/web/cpu_i5_14400_web_r001.glb'))
json.dump(data,open(catpath,'w'),indent=2)
p=os.path.join(ROOT,'assets-src/web-delivery.json');m=json.load(open(p));m['assets']=data;json.dump(m,open(p,'w'),indent=2)
print('CPU_LABEL_CORRECTED')
