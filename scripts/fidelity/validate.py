"""Validate candidate contracts and evidence without approving visual fidelity."""
import bpy,bmesh,json,hashlib,struct,math,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import exported_dimensions
ROOT=Path(__file__).resolve().parents[2]
base=json.loads((ROOT/'assets-src/fidelity/baseline-delivery.json').read_text(encoding='utf-8'))['assets'];base={a['id']:a for a in base}
candidates=json.loads((ROOT/'assets-src/fidelity/candidates.json').read_text(encoding='utf-8'))['assets']
assert len(candidates)==len(base)==36 and {a['id'] for a in candidates}==set(base)
reports=[]
for a in candidates:
    id=a['id'];old=base[id]
    for key,h in [('source','sha256'),('blend','blendSha256')]:
        p=Path(a[key]).resolve();p.relative_to((ROOT/'assets-src').resolve())
        assert p!=Path(old[key]).resolve(),('Candidate overwrites baseline',id)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==a[h],('Stale descriptor',id,key)
        assert hashlib.sha256(Path(old[key]).read_bytes()).hexdigest()==old[h],('Baseline altered',id,key)
    raw=Path(a['source']).read_bytes();gltf=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    assert not any('uri' in b for b in gltf.get('buffers',[]))
    assert all(im.get('bufferView') is not None for im in gltf.get('images',[]))
    assert a['status']=='FIDELITY_CANDIDATE_REVIEW_REQUIRED'
    bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False);bpy.context.view_layer.update()
    for ar in a['anchors']:
        node=bpy.data.objects.get(ar['node']);assert node,('Missing anchor',id,ar['node'])
        p=node.matrix_world.translation;actual=[p.x,p.z,-p.y]
        assert max(abs(x-y) for x,y in zip(actual,ar['position_m']))<1e-6,(id,ar['name'],actual,ar['position_m'])
    for moving in a['movingParts']:
        ob=bpy.data.objects.get(moving['node']);assert ob and ((ob.type=='MESH' and len(ob.data.vertices)>0) or ob.children_recursive),('Empty moving mechanism',id,moving['node'])
    # Finite nonzero geometry bounds, evaluated after all modifiers.
    dg=bpy.context.evaluated_depsgraph_get();pts=[o.matrix_world@Vector(p) for o in bpy.context.scene.objects if o.type=='MESH' for p in o.evaluated_get(dg).bound_box]
    editable_dims=[(max(p[i] for p in pts)-min(p[i] for p in pts))*1000 for i in [0,2,1]]
    dims=exported_dimensions(gltf)
    assert all(math.isfinite(d) and 0<d<2000 for d in dims),(id,dims)
    assert max(abs(x-y) for x,y in zip(dims,a['dimensionsMm']))<.06,('Descriptor bounds mismatch',id,dims,a['dimensionsMm'])
    assert max(abs(x-y) for x,y in zip(dims,editable_dims))<.25,('Editable/export bounds diverge beyond small text/curve tessellation',id,dims,editable_dims)
    assertions=[]
    if id.startswith('mb_'):
        pcb=bpy.data.objects['PCB_'+id];actual=[pcb.dimensions.x*1000,pcb.dimensions.z*1000,pcb.dimensions.y*1000]
        assert max(abs(x-y) for x,y in zip(actual,a['pcbDimensionsMm']))<.02
        # The side closures must not cover a real USB opening.
        probes={'mb_asus_b650a':(-16.5,-5,281.5,190),'mb_msi_z790p':(-6,7,141,191.5),'mb_gigabyte_b550m':(-10.5,0,47,69),'mb_b550i_aorus':(-4.5,0,377.5,106)}
        face,start,px,py=probes[id]
        frame=a.get('fidelity',{}).get('calibration',{}).get('rearIO')
        if frame:face,start=frame['faceMm'],frame['startFromPcbTopMm']
        low=frame['apertureLowMm'] if frame else .8
        h=low+(300-py)/300*44.45;v=start+px/1000*158.75
        origin=Vector((h/1000,(face-.8-a['pcbDimensionsMm'][2]/2)/1000,(a['pcbDimensionsMm'][1]/2-v)/1000))
        hit,point,normal,index,obj,matrix=bpy.context.scene.ray_cast(dg,origin,Vector((0,1,0)),distance=.05)
        assert hit and 'USB' in obj.name and (point-origin).length>.0015,('Blocked rear USB',id,obj.name if hit else None)
        assertions.append('PCB envelope and rear USB aperture ray passed')
        if frame:
            assert abs(frame['faceMm']+1.143)<.001 and abs(frame['apertureLowMm']+3.01)<.001
            shield=bpy.data.objects.get('integrated_IO_shield_with_real_apertures')
            if shield:
                q=[shield.matrix_world@Vector(p) for p in shield.bound_box]
                assert abs((min(p.x for p in q)*1000)-frame['apertureLowMm'])<.02
                assert abs((max(p.x for p in q)*1000)-frame['apertureHighMm'])<.02
                assert abs((min(p.y for p in q)*1000)+a['pcbDimensionsMm'][2]/2-frame['shieldPlaneMm'])<.02
            assertions.append('Nominal Intel ATX connector/shield frame verified')
            usb=a['fidelity']['calibration']['usb3Headers']
            assert len(usb)==(2 if id=='mb_msi_z790p' else 1)
            for header in usb:
                j=header['index'];pins=[o for o in bpy.context.scene.objects if o.name.startswith('USB3_'+str(j)+'_contact_')]
                assert len(pins)==19,('USB3 pin count',id,j,len(pins))
                centers=[sum((o.matrix_world@Vector(p) for p in o.bound_box),Vector())/8*1000 for o in pins]
                axis=2 if header['vertical'] else 1
                positions=sorted(set(round(p[axis],3) for p in centers))
                assert len(positions)==10 and all(abs(y-x-2)<.005 for x,y in zip(positions,positions[1:])),('USB3 pitch',id,j,positions)
            assert not any(o.name.startswith('USB19_header_shroud') for o in bpy.context.scene.objects)
            assertions.append('USB3 headers: correct count, nineteen contacts and 2 mm pitch')
        if id=='mb_asus_b650a' and frame:
            for name in ['VRM_IO_sculpted_shroud','top_VRM_aluminium']:
                ob=bpy.data.objects[name];q=[ob.matrix_world@Vector(p) for p in ob.bound_box]
                assert max(p.z for p in q)*1000<=a['pcbDimensionsMm'][1]/2+.05,('Cap still above PCB top',name)
            assertions.append('ASUS raised caps no longer exceed PCB top edge')
    if id.startswith('case_'):
        expected=[185,292,376] if id=='case_nr200p' else old['dimensionsMm']
        # NR200P's removed fictitious front stripes caused a 0.5 mm overhang in
        # the baseline. Use Cooler Master's documented outer envelope there.
        assert max(abs(x-y) for x,y in zip(dims,expected))<.2,('Case exterior changed',id,dims,expected)
        assertions.append('Official 185 × 292 × 376 mm NR200P envelope verified' if id=='case_nr200p' else 'Baseline case outer envelope retained within 0.2 mm')
        count=0
        for ob in bpy.context.scene.objects:
            if ob.type!='MESH' or not any(s in ob.name for s in ['punched_steel','case_right_side_panel']):continue
            evaluated=ob.evaluated_get(dg);me=evaluated.to_mesh();bm=bmesh.new();bm.from_mesh(me)
            bad=sum(not e.is_manifold for e in bm.edges);bm.free();evaluated.to_mesh_clear()
            assert bad==0,('Perforated sheet is not closed',id,ob.name,bad)
            count+=1
        assert count>=3,('Missing perforated panels',id,count)
        assertions.append(f'{count} perforated sheets checked: zero non-manifold edges')
    if id.startswith('ram_'):
        assert dims[2]<8.6,('Floating RAM geometry',id,dims)
        assertions.append('RAM thickness no longer includes detached label geometry')
    if id=='plug_gpu16':
        power=[o for o in bpy.context.scene.objects if o.name.startswith('GPU16_power_') and o.name.endswith('_keyed_cell')]
        sense=[o for o in bpy.context.scene.objects if o.name.startswith('GPU16_sense_') and o.name.endswith('_keyed_cell')]
        assert len(power)==12 and len(sense)==4,(len(power),len(sense))
        assertions.append('Twelve power plus four sense cavities present')
    if id=='cooler_u12s_redux':
        assert len([o for o in bpy.context.scene.objects if o.name.startswith('Noctua_public_CAD_')])==3
        imp=bpy.data.objects['Noctua_public_CAD_NF-P12_impeller-public'];assert imp.parent.name=='NF_P12_redux_1700_fan_blades_0'
        assertions.append('Three official CAD parts present; impeller attached to original rotor pivot')
    reports.append({'id':id,'sha256':a['sha256'],'blendSha256':a['blendSha256'],'dimensionsMm':dims,'editableMeshDimensionsMm':editable_dims,'anchors':len(a['anchors']),'movingParts':len(a['movingParts']),'embeddedImages':len(gltf.get('images',[])),'assertions':assertions,'contractPass':True,'visualFidelityApproved':False})
    print('CONTRACT_PASS',id,flush=True)
(ROOT/'assets-src/reports/fidelity-contract-validation.json').write_text(json.dumps(reports,indent=2)+'\n',encoding='utf-8')
