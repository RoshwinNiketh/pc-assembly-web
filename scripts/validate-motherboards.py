"""Check measured PCB, real geometry/UV data and articulated r002 Blender sources."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
entries=json.loads((ROOT/'assets-src/reports/motherboard-r002-build.json').read_text(encoding='utf-8'))
reports=[]
for a in entries:
    for key,field in [('source','sha256'),('blend','blendSha256')]:assert hashlib.sha256(Path(a[key]).read_bytes()).hexdigest()==a[field],('Stale build descriptor',a['id'],key)
    bpy.ops.wm.open_mainfile(filepath=a['blend'])
    board=bpy.data.objects['PCB_'+a['id']]
    expected=a['pcbDimensionsMm'];actual=[board.dimensions.x*1000,board.dimensions.z*1000,board.dimensions.y*1000]
    assert max(abs(x-y) for x,y in zip(expected,actual))<.02,(a['id'],actual,expected)
    bpy.context.view_layer.update()
    anchors=[]
    for ar in a['anchors']:
        o=bpy.data.objects[ar['node']];p=o.matrix_world.translation;gltf=[p.x,p.z,-p.y]
        assert max(abs(x-y) for x,y in zip(gltf,ar['position_m']))<1e-6,(ar['node'],gltf)
        anchors.append(ar['name'])
    articulations=[]
    for p in a['movingParts']:
        node=bpy.data.objects[p['node']];children=node.children_recursive
        assert children,p['node']+' has no movable geometry'
        if 'cpu_' in p['node']:
            idx={'X':0,'Y':2,'Z':1}[p['axis_gltf']];angle=p['range_degrees'][1]*math.pi/180*(-1 if p['axis_gltf']=='Z' else 1)
            closed=max((ch.matrix_world@v.co).x for ch in children if ch.type=='MESH' for v in ch.data.vertices)
            node.rotation_euler[idx]=angle;bpy.context.view_layer.update()
            opened=max((ch.matrix_world@v.co).x for ch in children if ch.type=='MESH' for v in ch.data.vertices)
            assert opened>closed+.01,(p['node'],closed,opened)
            node.rotation_euler[idx]=0;bpy.context.view_layer.update()
            articulations.append({'node':p['node'],'closedMaxNormalMm':closed*1000,'openMaxNormalMm':opened*1000})
    photos=[im for im in bpy.data.images if im.source=='FILE']
    assert len(photos)==3,(a['id'],len(photos))
    assert all(im.packed_file for im in photos),'Unpacked image'
    assert all(o.data.uv_layers for o in bpy.data.objects if o.type=='MESH'),'Missing UV layer'
    covers={'mb_asus_b650a':('VRM_IO_sculpted_shroud',5000),'mb_msi_z790p':('VRM_left_MSI_extended',1500),'mb_b550i_aorus':('AORUS_VRM_IO_extended_heatsink',1500)}
    cover_area=None
    if a['id'] in covers:
        name,minimum=covers[a['id']];ob=bpy.data.objects[name]
        cover_area=sum(p.area*abs(p.normal.x)*1e6 for p in ob.data.polygons if p.material_index==0)
        assert cover_area>minimum,('Missing textured shroud face',a['id'],cover_area)
    # A ray into a real USB aperture must reach the connector, not a solid shroud wall.
    probes={'mb_asus_b650a':(-16.5,-5,281.5,190),'mb_msi_z790p':(-6,7,141,191.5),'mb_gigabyte_b550m':(-10.5,0,47,69),'mb_b550i_aorus':(-4.5,0,377.5,106)}
    face,start,px,py=probes[a['id']];h=.8+(300-py)/300*44.45;v=start+px/1000*158.75
    origin=Vector((h/1000,(face-.8-expected[2]/2)/1000,(expected[1]/2-v)/1000))
    hit,point,normal,index,obj,matrix=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,Vector((0,1,0)),distance=.05)
    assert hit,'USB aperture ray did not reach connector'
    distance=(point-origin).length*1000
    assert 'USB' in obj.name and distance>1.5,('Blocked USB aperture',a['id'],obj.name,distance)
    reports.append({'id':a['id'],'glbSha256':a['sha256'],'blendSha256':a['blendSha256'],'pcbExpectedMm':expected,'pcbMeasuredMm':actual,'meshObjects':sum(o.type=='MESH' for o in bpy.data.objects),'editableVertices':sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH'),'embeddedImages':len(photos),'anchorsVerified':len(anchors),'articulatedNodes':len(a['movingParts']),'socketOpening':articulations,'texturedShroudAreaMm2':cover_area,'rearUSBApertureRay':{'hitObject':obj.name,'depthMm':distance,'unobstructedByShroud':True},'pass':True})
    print('VALIDATED',a['id'],flush=True)
(ROOT/'assets-src/reports/motherboard-r002-validation.json').write_text(json.dumps(reports,indent=2)+'\n',encoding='utf-8')
