"""r004: correct the rear-I/O frame and the largest photographic overhangs.

Intel ATX 2.2 figures 3–5 define a chassis interface, not a full product CAD
model. ASUS shroud parallax remains a constrained estimate and is labelled so.
Input r003 copies are snapshotted and hash checked; no selected delivery changes.
"""
import sys,json,hashlib,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from mathutils.geometry import tessellate_polygon
import bmesh

DIR=ROOT/'assets-src/fidelity'
SNAPSHOT=DIR/'boards-r003.json'
if not SNAPSHOT.exists():
    source=json.loads((DIR/'candidates.json').read_text(encoding='utf-8'))
    boards=[a for a in source['assets'] if a['id'].startswith('mb_')]
    assert len(boards)==4 and all(a['revision']=='web_r003' for a in boards)
    SNAPSHOT.write_text(json.dumps({'assets':boards},indent=2)+'\n',encoding='utf-8')
inputs=json.loads(SNAPSHOT.read_text(encoding='utf-8'))['assets']
layouts=json.loads((ROOT/'assets-src/references/motherboards/layouts.json').read_text(encoding='utf-8'))
SPEC='https://analytika.sk/fileadmin/user_upload/developer_specs_atx2_2.PDF'
# Fig. 5: connector face .445 in from datum, PCB edge .400 in.
FACE=-(.445-.400)*25.4
# Fig. 4: aperture plane .483 in from datum. PCB top is 0.8 mm.
SHIELD=-(.483-.400)*25.4
LOW=.8-.150*25.4
# Fig. 4 and PCB 12.000 in: aperture begins 0.096 in before PCB top.
START=(12-.650-5.196-6.250)*25.4
TARGET={'faceMm':FACE,'shieldPlaneMm':SHIELD,'apertureLowMm':LOW,
        'apertureHighMm':LOW+44.45,'startFromPcbTopMm':START,
        'widthMm':158.75,'heightMm':44.45,'source':SPEC,
        'interpretation':'ATX 2.2 nominal chassis interface; not exact product connector drawings'}
USB_SPEC='https://www.intel.sg/content/dam/doc/technical-specification/usb3-internal-connector-cable-specification.pdf'

def edit_vertices(ob,operation):
    inv=ob.matrix_world.inverted()
    # Copies can share material datablocks, but no editable mesh is shared here.
    for v in ob.data.vertices:
        p=ob.matrix_world@v.co;p*=1000;operation(p);v.co=inv@(p*.001)
    ob.data.update()

def io_frame(id,w,h,s):
    old_face={'mb_asus_b650a':-16.5,'mb_msi_z790p':-6,
              'mb_gigabyte_b550m':-10.5,'mb_b550i_aorus':-4.5}[id]
    dv=START-s['ioStartMm']
    counts=0
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        is_shield=ob.name.startswith('integrated_IO_shield') or 'shield_round_aperture_surround' in ob.name
        is_io=ob.name.startswith(('rear_IO_','rear_USB_contacts','RJ45_8_spring_contacts','display_connector_contacts','B550M_PS2_'))
        if not(is_io or is_shield):continue
        # A round surround is part of the shield even though its name has a
        # rear_IO prefix. Connector mouths use the connector datum instead.
        old_front=old_face if is_shield else old_face-.2
        new_front=SHIELD if is_shield else FACE
        def project(p):
            u=p.y+w/2
            if is_shield:
                u+=new_front-old_front
            else:
                # Shorten the front extension continuously to the fixed solder
                # end at u=4 mm; do not drag support legs off their PCB pads.
                weight=max(0,min(1,(4-u)/(4-old_front)))
                u+=(new_front-old_front)*weight
            p.y=u-w/2
            p.z-=dv
            if is_shield:p.x-=3.81
            elif 'PCB_support' in ob.name or 'PCB_solder_leg' in ob.name:
                p.x=max(.8,p.x-3.81)
            else:p.x-=3.81
        edit_vertices(ob,project)
        ob['mechanical_reference']='Intel ATX 2.2 figures 3, 4, 5, nominal frame'
        counts+=1
    return counts

def shroud_height(poly,levels,u,v):
    """Interpolate the height of the traced cap at an arbitrary wall point."""
    nodes=[Vector((a,b,c)) for (a,b),c in zip(poly,levels)]
    for tri in tessellate_polygon([nodes]):
        a,b,c=[nodes[p] if isinstance(p,int) else p for p in tri]
        den=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y)
        if abs(den)<1e-9:continue
        aa=((b.y-c.y)*(u-c.x)+(c.x-b.x)*(v-c.y))/den
        bb=((c.y-a.y)*(u-c.x)+(a.x-c.x)*(v-c.y))/den
        cc=1-aa-bb
        if min(aa,bb,cc)>=-.025:return aa*a.z+bb*b.z+cc*c.z
    best=(1e20,42)
    for i,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
        du,dv=b[0]-a[0],b[1]-a[1]
        t=max(0,min(1,((u-a[0])*du+(v-a[1])*dv)/(du*du+dv*dv)))
        dist=(u-a[0]-du*t)**2+(v-a[1]-dv*t)**2
        if dist<best[0]:best=(dist,levels[i]*(1-t)+levels[(i+1)%len(poly)]*t)
    return best[1]

def asus_caps(w,h,s):
    l,t,r,b=s['pcbPixels']
    spec=next(a for a in s['heatsinks'] if a['name']=='VRM_IO_sculpted_shroud')
    poly=[((u-l)/(r-l)*w,(v-t)/(b-t)*h) for u,v in spec['poly']]
    levels=[42,42,23,23,27,42]
    # Constrain the extreme cap point to a 1.65 mm rear cover return and to
    # the PCB top edge. These are parallax estimates, not a measured camera.
    ku=(-1.65-min(u for u,v in poly))/42
    kv=-min(v for u,v in poly)/42
    count=0
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        left=ob.name.startswith(('VRM_IO_sculpted_shroud','VRM_extrusion_core_below_IO_cover','IO_cover_connected_support','VRM_separate_cooling_fin'))
        top=ob.name.startswith(('top_VRM_aluminium','top_VRM_extruded_fin'))
        if not(left or top):continue
        def project(p):
            u,v=p.y+w/2,h/2-p.z
            height=27 if top else shroud_height(poly,levels,u,v)
            p.y+=ku*height;p.z-=kv*height
        edit_vertices(ob,project);ob['parallax_correction']='constrained estimate; hidden heights not measured'
        count+=1
    return {'objects':count,'uPerHeight':ku,'vPerHeight':kv,
            'confidence':'estimated inverse relief projection; improves excessive overhang, not full camera calibration'}

def msi_cap(h):
    ob=bpy.data.objects['MSI_top_VRM_raised_diagonal_cap']
    points=[ob.matrix_world@Vector(p) for p in ob.bound_box]
    over=max(p.z*1000-h/2 for p in points)
    edit_vertices(ob,lambda p:setattr(p,'z',p.z-max(0,over+1)))
    return max(0,over+1)

def usb_headers(id,w,h,s):
    """Separate USB3's 2 mm header from ordinary 2.54 mm front-panel pins."""
    black=material('USB3_moulded_PBT',(.009,.011,.014),0,.6)
    gold=material('USB3_plated_contacts',(.46,.29,.09),.55,.3)
    l,t,r,b=s['pcbPixels']
    def pixel(x,y):return ((x-l)/(r-l)*w,(y-t)/(b-t)*h)
    # Confirmed in the product manuals: ASUS has one USB19 header; the 20-pin
    # PANEL connector at its bottom edge must not receive a USB housing.
    indices={'mb_asus_b650a':[(3,True)],'mb_msi_z790p':[(4,True),(5,False)],
             'mb_gigabyte_b550m':[(7,False)],'mb_b550i_aorus':[]}[id]
    centers=[(*pixel(*s['headers'][i][:2]),vertical,i) for i,vertical in indices]
    # B550I's F_U32 was absent. Manual's board rectangle [242,300,954,1012]
    # and F_U32 centre [934,843] place it below SATA at the right edge.
    if id=='mb_b550i_aorus':centers.append(((934-242)/712*170,(843-300)/712*170,True,None))
    # The old batched pin mesh is disconnected boxes. Remove only connected
    # components belonging to the headers being rebuilt, not nearby fan pins.
    pins=bpy.data.objects.get('header_square_gold_pins')
    if pins and indices:
        bm=bmesh.new();bm.from_mesh(pins.data);seen=set();drop=[]
        for v in bm.verts:
            if v in seen:continue
            todo=[v];component=[];seen.add(v)
            while todo:
                x=todo.pop();component.append(x)
                for edge in x.link_edges:
                    n=edge.other_vert(x)
                    if n not in seen:seen.add(n);todo.append(n)
            c=sum((pins.matrix_world@v.co for v in component),Vector())/len(component)*1000
            u,v=c.y+w/2,h/2-c.z
            if any(abs(u-cu)<13.3 and abs(v-cv)<3.6 for cu,cv,vertical,i in centers if i is not None):drop+=component
        bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(pins.data);bm.free()
    remove('USB19_header_shroud')
    records=[]
    def cub(name,u,v,wu,dv,h0,h1,mat):
        return box(name,((h0+h1)/2,u-w/2,h/2-v),(h1-h0,wu,dv),mat)
    for j,(cu,cv,vertical,i) in enumerate(centers):
        if i is not None:remove('header_'+str(i)+'_moulded_base')
        du,dv=(7,22.85) if vertical else (22.85,7)
        iu,iv=(5.4,20.85) if vertical else (20.85,5.4)
        cub('USB3_'+str(j)+'_header_base',cu,cv,du,dv,1,2.3,black)
        rim=cub('USB3_'+str(j)+'_header_open_shroud',cu,cv,du,dv,2.3,7.8,black)
        cut(rim,cub('temporary_USB3_cavity',cu,cv,iu,iv,2.2,8.2,None))
        # Polarising notch in one long wall; pin 20 is absent in its corner.
        nu,nv=(6,2.4) if vertical else (2.4,6)
        cut(rim,cub('temporary_USB3_key_notch',cu+(du/2 if vertical else 0),cv+(0 if vertical else dv/2),nu,nv,5,8.2,None))
        for col in range(10):
            for row in range(2):
                if col==9 and row==1:continue
                a,b=(col-4.5)*2,(row-.5)*2
                u,v=(cu+b,cv+a) if vertical else (cu+a,cv+b)
                cub('USB3_'+str(j)+'_contact_'+str(col*2+row),u,v,.5,.5,2.3,7.3,gold)
        rim['reference']='Intel USB 3.0 Internal Connector & Cable Specification Fig 3-1; 2 mm pitch'
        records.append({'index':j,'centerMm':[cu,cv],'vertical':vertical,'pinPitchMm':2,'pins':19,'outerMm':[du,dv],'positionConfidence':'photo traced; B550I proportional from product manual'})
    return records

ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for a in inputs:
    id=a['id']
    if ids and id not in ids:continue
    for k,hashkey in [('source','sha256'),('blend','blendSha256')]:
        p=Path(a[k]).resolve();p.relative_to((ROOT/'assets-src').resolve())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==a[hashkey],('Changed r003 input',id,k)
    bpy.ops.wm.open_mainfile(filepath=a['blend'],load_ui=False)
    s=layouts[id];w,h=s['sizeMm'];count=io_frame(id,w,h,s)
    calibration={'rearIO':TARGET,'referenceRevision':'web_r003','usb3Headers':usb_headers(id,w,h,s)}
    changes=a['corrections']+[f'Recalibrated {count} rear-I/O mesh objects to the nominal Intel ATX chassis frame; removed excessive rearward and vertical displacement.']
    changes.append('Rebuilt USB3 internal headers at 2 mm pitch with 19 contacts and a physical key notch; oriented edge headers along the board and removed the false ASUS PANEL USB housing.')
    if id=='mb_asus_b650a':
        calibration['coverParallax']=asus_caps(w,h,s)
        changes.append('Corrected ASUS shroud/top-VRM relief parallax so the raised caps no longer project 13 mm above the PCB top or 15 mm behind it.')
    if id=='mb_msi_z790p':
        calibration['topCapTranslationMm']=msi_cap(h)
        changes.append('Moved the perspective-displaced MSI top-VRM decorative cap inside the PCB top edge.')
    unresolved=list(a['fidelity']['unresolved'])+['Rear-I/O uses nominal Intel ATX geometry; exact connector housing lengths, modern integrated-shield lips and case mating remain to be verified.']
    if id=='mb_asus_b650a':unresolved.append('ASUS relief correction is constrained by PCB/cover limits; its camera, cap height and intermediate surfaces remain estimates. CPU/DIMM/PCIe anchor positions were retained and need independent fit verification.')
    refs=list(dict.fromkeys(a['fidelity']['referenceUrls']+[SPEC,USB_SPEC,'https://www.protocase.com/resources/how-to-design-for-motherboards/How-to-Design-Enclosures-for-Motherboard.pdf']))
    entry=publish_candidate(id,changes,refs,unresolved,'web_r004')
    entry['fidelity']['calibration']=calibration
    file=DIR/'candidates.json';delivery=json.loads(file.read_text(encoding='utf-8'))
    delivery['assets']=[entry if b['id']==id else b for b in delivery['assets']]
    file.write_text(json.dumps(delivery,indent=2)+'\n',encoding='utf-8')
    print('CALIBRATED',id,json.dumps(calibration),flush=True)
