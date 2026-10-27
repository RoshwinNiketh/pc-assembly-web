import bpy,json,os
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assets=json.load(open(os.path.join(ROOT,'src/assets/catalogue.json'),encoding='utf-8'))
result={}
for a in assets:
 bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False)
 objects=[]
 for o in bpy.data.objects:
  if o.type=='MESH':
   pts=[o.matrix_world@Vector(v) for v in o.bound_box]
   objects.append({'name':o.name,'location':list(o.location),'world':list(o.matrix_world.translation),'min':[min(p[i] for p in pts) for i in range(3)],'max':[max(p[i] for p in pts) for i in range(3)],'hidden':o.hide_render,'parent':o.parent.name if o.parent else None})
 result[a['id']]=objects
json.dump(result,open(os.path.join(ROOT,'assets-src/reports/blender-source-inspection.json'),'w'),indent=2)
print('READ_ONLY_INSPECTION_DONE',len(result))
