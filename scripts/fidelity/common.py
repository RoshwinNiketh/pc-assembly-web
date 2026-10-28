"""Candidate-only Blender tools. Never opens or saves the original AR library.

The baseline descriptor and all prior revisions are immutable inputs. Outputs are
new numbered web-project files, with provenance and explicit review status.
"""
import bpy, json, math, hashlib, struct, re
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion

ROOT=Path(__file__).resolve().parents[2]
BASE=json.loads((ROOT/'assets-src/fidelity/baseline-delivery.json').read_text(encoding='utf-8'))
BASE={a['id']:a for a in BASE['assets']}
MM=.001

def material(name,color,metal=0,rough=.45):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    return m

def mesh(name,verts,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if mat:me.materials.append(mat)
    # Recalculate a consistent exterior on each connected closed solid.
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    # A UV layer also keeps future marking/texture editing straightforward.
    me.uv_layers.new(name='candidate_projection')
    for lp in me.loops:me.uv_layers.active.data[lp.index].uv=(me.vertices[lp.vertex_index].co.y,me.vertices[lp.vertex_index].co.z)
    return o

def box(name,center,size,mat,edge=0):
    c=Vector(center)*MM;s=Vector(size)*MM
    vs=[c+Vector((x*s.x/2,y*s.y/2,z*s.z/2)) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    ob=mesh(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    if edge:bevel(ob,edge)
    return ob

def bevel(o,r=.2,n=2):
    mod=o.modifiers.new('edge_radius','BEVEL');mod.width=r*MM;mod.segments=n;mod.limit_method='ANGLE';return o

def prism(name,poly,low,high,mat):
    n=len(poly);vs=[(h*MM,u*MM,v*MM) for h in [low,high] for u,v in poly]
    fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,vs,fs,mat)

def cylinder(name,center,r,length,mat,axis='X',inner=0,n=32):
    c=Vector(center);vs=[];fs=[]
    def p(h,u,v):
        return (c+Vector({'X':(h,u,v),'Y':(u,h,v),'Z':(u,v,h)}[axis]))*MM
    radii=[r,inner] if inner else [r]
    for h in [-length/2,length/2]:
        for radius in radii:vs.extend(p(h,radius*math.cos(i*math.tau/n),radius*math.sin(i*math.tau/n)) for i in range(n))
    if inner:
        for i in range(n):
            j=(i+1)%n;fs.extend([(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i)])
    else:
        fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,vs,fs,mat)

def tube(name,points,r,mat):
    curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.bevel_depth=r*MM;curve.bevel_resolution=2
    sp=curve.splines.new('POLY');sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*[c*MM for c in co],1)
    ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob);curve.materials.append(mat);return ob

def remove(prefix):
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith(prefix):bpy.data.objects.remove(ob,do_unlink=True)

def cut(ob,cutter,name='physical_aperture'):
    mod=ob.modifiers.new(name,'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)

def parent(ob,root):
    bpy.context.view_layer.update();world=ob.matrix_world.copy();ob.parent=root;ob.matrix_world=world

def face_text(name,value,origin,right,up,size,mat):
    from mathutils import Matrix
    curve=bpy.data.curves.new(name,'FONT');curve.body=value;curve.size=size*MM;curve.align_x='CENTER';curve.align_y='CENTER';curve.extrude=.006*MM
    ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob);curve.materials.append(mat)
    right,up=Vector(right),Vector(up);normal=right.cross(up)
    ob.matrix_world=Matrix(((right.x,up.x,normal.x,origin[0]*MM),(right.y,up.y,normal.y,origin[1]*MM),(right.z,up.z,normal.z,origin[2]*MM),(0,0,0,1)))
    return ob

def open_baseline(id):
    a=BASE[id]
    for key,h in [('blend','blendSha256'),('source','sha256')]:
        p=Path(a[key]).resolve();p.relative_to((ROOT/'assets-src').resolve())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==a[h],f'Changed baseline: {id} {key}'
    bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False)
    return a

def exported_dimensions(gltf):
    """Exact static scene bounds from exported accessors and node transforms.

    Includes exporter-tessellated text and curves, which an editable-mesh-only
    Blender bounds pass omits. Matches Three.js Box3's static scene calculation.
    """
    points=[];nodes=gltf.get('nodes',[]);accessors=gltf.get('accessors',[])
    def visit(index,parent_matrix,chain):
        assert index not in chain,'Cycle in exported scene hierarchy'
        node=nodes[index]
        if 'matrix' in node:
            values=node['matrix'];local=Matrix([values[i:i+4] for i in range(0,16,4)]).transposed()
        else:
            t=Matrix.Translation(node.get('translation',[0,0,0]));q=node.get('rotation',[0,0,0,1]);r=Quaternion((q[3],q[0],q[1],q[2])).to_matrix().to_4x4();s=Matrix.Diagonal([*node.get('scale',[1,1,1]),1]);local=t@r@s
        world=parent_matrix@local
        if 'mesh' in node:
            for primitive in gltf['meshes'][node['mesh']]['primitives']:
                acc=accessors[primitive['attributes']['POSITION']];lo,hi=acc['min'],acc['max']
                points.extend(world@Vector((x,y,z)) for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]])
        for child in node.get('children',[]):visit(child,world,chain|{index})
    for root in gltf['scenes'][gltf.get('scene',0)]['nodes']:visit(root,Matrix.Identity(4),set())
    return [(max(p[i] for p in points)-min(p[i] for p in points))*1000 for i in range(3)]

def publish_candidate(id,changes,refs,unresolved,revision=None):
    old=BASE[id];rev=revision or ('web_r003' if id.startswith('mb_') else 'web_r002')
    path=ROOT/'assets-src/fidelity/candidates.json'
    delivery=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'version':1,'assets':[]}
    previous=next((a for a in delivery['assets'] if a['id']==id),None)
    assert re.fullmatch(r'web_r\d{3}',rev),('Invalid candidate revision',rev)
    if previous and int(previous['revision'][-3:])>int(rev[-3:]):
        raise RuntimeError(f"Preserved newer {id} {previous['revision']}; refusing to overwrite its prior input {rev}. Use the latest phase builder.")
    blend=ROOT/'assets-src/blender'/f'{id}_{rev}.blend';glb=ROOT/'assets-src/exports'/f'{id}_{rev}.glb'
    assert blend!=Path(old['blend']) and glb!=Path(old['source'])
    for ob in list(bpy.context.scene.objects):
        if ob.type=='CURVE':
            bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.convert(target='MESH')
    for im in bpy.data.images:
        if im.source=='FILE' and not im.packed_file:im.pack()
    scene=bpy.context.scene;scene['revision']=rev;scene['candidate_review_required']=True
    scene['accuracy']='Reference-informed visual candidate. Undocumented geometry is estimated; not a certified manufacturing replica.'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),check_existing=False)
    # Keep moving mechanisms, removable panels and marking objects independent.
    protected={p['node'] for p in old.get('movingParts',[])}
    groups={}
    for ob in list(scene.objects):
        if ob.type!='MESH':continue
        chain=[ob]+list(ob.parent_recursive) if hasattr(ob,'parent_recursive') else [ob]
        ancestor=ob.parent
        while ancestor:chain.append(ancestor);ancestor=ancestor.parent
        if any(n.name in protected or any(t in n.name.lower() for t in ['m2_cover','cpu_transport_cover','case_side','case_right','case_top','case_front','mounting_am','mounting_lga']) for n in chain):continue
        bpy.context.view_layer.objects.active=ob
        for mod in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
        groups.setdefault(tuple(m.name if m else '' for m in ob.data.materials),[]).append(ob)
    for key,group in groups.items():
        if len(group)<2:continue
        bpy.ops.object.select_all(action='DESELECT')
        for ob in group:ob.select_set(True)
        bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join();bpy.context.object.name='candidate_static_'+(key[0] if key else 'unpainted')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_extras=True,export_image_format='JPEG',export_jpeg_quality=96)
    raw=glb.read_bytes();gltf=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    pts=[ob.matrix_world@Vector(co) for ob in scene.objects if ob.type=='MESH' for co in ob.evaluated_get(dg).bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)])
    dims=exported_dimensions(gltf)
    names={n.get('name') for n in gltf.get('nodes',[])}
    missing=[p['node'] for p in old.get('anchors',[])+old.get('movingParts',[]) if p['node'] not in names]
    assert not missing,('Missing named interfaces',id,missing)
    assert not any('uri' in im for im in gltf.get('images',[])),id+' has external images'
    entry={**old,'source':str(glb),'blend':str(blend),'revision':rev,'url':f'/assets/models/web/{id}_{rev}.glb','sha256':hashlib.sha256(raw).hexdigest(),'blendSha256':hashlib.sha256(blend.read_bytes()).hexdigest(),'bytes':len(raw),'dimensionsMm':dims,'nodes':[{'index':i,'name':n.get('name',str(i)),'children':n.get('children',[])} for i,n in enumerate(gltf.get('nodes',[]))],'status':'FIDELITY_CANDIDATE_REVIEW_REQUIRED','corrections':changes,'warnings':list(dict.fromkeys(old.get('warnings',[])+unresolved)),'fidelity':{'manufacturerCAD':False,'classification':'reference_informed_candidate','baselineSha256':old['sha256'],'referenceUrls':refs,'unresolved':unresolved,'reviewStatus':'not_promoted'}}
    # Candidate builders run sequentially. Read immediately before replacing one
    # descriptor so an unrelated candidate update cannot be lost.
    delivery=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'version':1,'assets':[]}
    delivery['assets']=[a for a in delivery['assets'] if a['id']!=id]+[entry]
    path.write_text(json.dumps(delivery,indent=2)+'\n',encoding='utf-8')
    ledgerfile=ROOT/'assets-src/fidelity/progress.json';ledger=json.loads(ledgerfile.read_text(encoding='utf-8'))
    record=next(a for a in ledger['assets'] if a['id']==id);record.update(status='candidate_authored',candidate={'source':str(glb),'blend':str(blend),'sha256':entry['sha256'],'blendSha256':entry['blendSha256'],'revision':rev},referenceUrls=list(dict.fromkeys(record['referenceUrls']+refs)),unresolved=unresolved,geometryCheck='exported; embedded dependencies and named interfaces checked',promotion='not_promoted')
    ledgerfile.write_text(json.dumps(ledger,indent=2)+'\n',encoding='utf-8')
    print('CANDIDATE_OK',id,rev,len(raw),dims,flush=True)
    return entry
