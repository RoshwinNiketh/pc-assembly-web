"""Read-only Blender geometry inventory and six-axis evidence for a delivery.

Usage: blender --background --python-exit-code 1 --python scripts/fidelity/audit.py
       -- baseline [asset IDs...]
Candidate input is assets-src/fidelity/candidates.json. No .blend is saved here.
"""
import bpy,bmesh,json,sys,math,hashlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['baseline']
label=args[0];ids=args[1:]
file=ROOT/('assets-src/fidelity/baseline-delivery.json' if label=='baseline' else 'assets-src/fidelity/candidates.json')
entries=json.loads(file.read_text(encoding='utf-8'));entries=entries['assets'] if isinstance(entries,dict) else entries
OUT=ROOT/'test-artifacts/fidelity'/label;OUT.mkdir(parents=True,exist_ok=True)
views={'face_X+':(1,0,0),'reverse_X-':(-1,0,0),'top_Y+':(0,0,1),'bottom_Y-':(0,0,-1),'rear_Z+':(0,-1,0),'front_Z-':(0,1,0),'oblique':(1,-1,.8)}
for a in entries:
 if ids and a['id'] not in ids:continue
 folder=OUT/a['id'];folder.mkdir(exist_ok=True)
 hashes={k:hashlib.sha256(Path(a[p]).read_bytes()).hexdigest() for p,k in [('source','glbSha256'),('blend','blendSha256')]}
 previous=json.loads((folder/'audit.json').read_text(encoding='utf-8')) if (folder/'audit.json').exists() else {}
 if all(previous.get(k)==v for k,v in hashes.items()) and all((folder/(v+'.png')).exists() for v in views):print('AUDIT_ALREADY',a['id'],flush=True);continue
 for v in views:
  file=folder/(v+'.png')
  if file.exists():file.unlink()
 bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 objects=[];points=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  eval=o.evaluated_get(dg);me=eval.to_mesh();bm=bmesh.new();bm.from_mesh(me)
  vs=[o.matrix_world@Vector(v) for v in eval.bound_box]
  if not o.hide_render:points.extend(vs)
  objects.append({'name':o.name,'parent':o.parent.name if o.parent else None,'hidden':o.hide_render,'vertices':len(me.vertices),'faces':len(me.polygons),'boundaryEdges':sum(e.is_boundary for e in bm.edges),'nonManifoldEdges':sum(not e.is_manifold for e in bm.edges),'zeroAreaFaces':sum(f.calc_area()<1e-14 for f in bm.faces),'looseVertices':sum(not v.link_edges for v in bm.verts),'min':[min(v[i] for v in vs) for i in range(3)],'max':[max(v[i] for v in vs) for i in range(3)],'materials':[m.name for m in me.materials if m]})
  bm.free();eval.to_mesh_clear()
 lo=Vector([min(p[i] for p in points) for i in range(3)]);hi=Vector([max(p[i] for p in points) for i in range(3)]);center=(lo+hi)/2;extent=max((hi-lo))
 (folder/'audit.json').write_text(json.dumps({'id':a['id'],'source':a['source'],'blend':a['blend'],**hashes,'dimensionsGltfMm':[(hi.x-lo.x)*1000,(hi.z-lo.z)*1000,(hi.y-lo.y)*1000],'meshObjects':len(objects),'vertices':sum(o['vertices'] for o in objects),'objects':objects,'note':'Boundary-edge counts identify review targets; legitimate vents/open surfaces and disconnected mechanisms are not automatically defects.'},indent=2)+'\n',encoding='utf-8')
 # Renders use the actual exported GLB, rather than the higher-detail authoring file.
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=a['source']);bpy.context.view_layer.update()
 pts=[o.matrix_world@Vector(v) for o in bpy.context.scene.objects if o.type=='MESH' for v in o.bound_box]
 lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)]);center=(lo+hi)/2;extent=max(hi-lo)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True
 scene.world=bpy.data.worlds.new('fidelity_neutral_studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.55,.55,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
 scene.view_settings.view_transform='AgX';scene.render.film_transparent=True;scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
 for offset,power in [((2,-1,3),120),((1,2,1),75),((-2,-1,2),100)]:
  bpy.ops.object.light_add(type='AREA',location=center+Vector(offset)*extent);light=bpy.context.object;light.data.energy=power*extent*extent;light.data.size=extent*2;light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam;cam.data.clip_start=max(1e-6,extent*.001);cam.data.clip_end=max(10,extent*30)
 for name,direction in views.items():
  if (folder/(name+'.png')).exists():continue
  cam.location=center+Vector(direction).normalized()*extent*3;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();mat=cam.rotation_euler.to_matrix();right=mat@Vector((1,0,0));up=mat@Vector((0,1,0));xs=[right.dot(p-center) for p in pts];ys=[up.dot(p-center) for p in pts];cam.data.ortho_scale=max(max(xs)-min(xs),max(ys)-min(ys))*1.12
  scene.render.filepath=str(folder/(name+'.png'));bpy.ops.render.render(write_still=True)
 print('AUDIT_RENDER_OK',label,a['id'],flush=True)
