"""r003 candidate repairs to the r002 boards; no delivery promotion.

Closes incomplete cover walls while preserving real rear port apertures. B550I
reverse plate is traced from UNIKO's teardown photographs (reference only).
"""
import sys, json, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

LAYOUTS=json.loads((ROOT/'assets-src/references/motherboards/layouts.json').read_text(encoding='utf-8'))

def px(p):
    l,t,r,b=S['pcbPixels'];return ((p[0]-l)/(r-l)*W,(p[1]-t)/(b-t)*H)
def point(u,v,h):return (h*MM,(u-W/2)*MM,(H/2-v)*MM)
def cub(name,u,v,w,d,h0,h1,mat,edge=0):return box(name,((h0+h1)/2,u-W/2,H/2-v),(h1-h0,w,d),mat,edge)
def plate(name,poly,h0,h1,mat):return prism(name,[(u-W/2,H/2-v) for u,v in poly],h0,h1,mat)

def cover_walls():
    count=0
    for spec in S['heatsinks']:
        name=spec['name']
        if name not in ['VRM_IO_sculpted_shroud','AORUS_VRM_IO_extended_heatsink','VRM_left_MSI_extended']:continue
        poly=[px(p) for p in spec['poly']]
        heights={'VRM_IO_sculpted_shroud':[42,42,23,23,27,42],'AORUS_VRM_IO_extended_heatsink':[39,38,27,25,28,39]}.get(name,[spec['height']]*len(poly))
        min_u=min(p[0] for p in poly)
        for i,(u,v) in enumerate(poly):
            j=(i+1)%len(poly);uu,vv=poly[j]
            # Rear shield and real open connector shells already occupy this plane.
            if max(u,uu)<min_u+2:continue
            du,dv=uu-u,vv-v;ln=math.hypot(du,dv);nx,ny=-dv/ln*1.1,du/ln*1.1
            # Closed thin wall, sharing the existing cap edge. No nonplanar cap booleans.
            outline=[(u,v),(uu,vv),(uu+nx,vv+ny),(u+nx,v+ny)]
            lower=2.0;hs=[heights[i]-1.2,heights[j]-1.2,heights[j]-1.2,heights[i]-1.2]
            verts=[point(a,b,lower) for a,b in outline]+[point(a,b,h) for (a,b),h in zip(outline,hs)]
            ob=mesh(name+'_folded_wall_'+str(i),verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],SIDE)
            bevel(ob,.12);ob['evidence']='cover outline from official photo; wall thickness and hidden lower contour estimated'
            count+=1
        # End return flanges connect the folded shroud to the PCB without obscuring ports.
        for v in [min(p[1] for p in poly)+3,max(p[1] for p in poly)-3]:
            cub(name+'_mounting_return',max(17,min_u+30),v,9,3,1,2.5,SIDE,.15)
    return count

def right_angle_sata():
    if ID not in ['mb_asus_b650a','mb_msi_z790p']:return 0
    # Rotate the complete existing physical receptacle assemblies, not just their markings.
    groups={}
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith('SATA6G_'):
            key='_'.join(ob.name.split('_')[:2]);groups.setdefault(key,[]).append(ob)
    repaired=0
    for key,parts in groups.items():
        pts=[ob.matrix_world@Vector(c) for ob in parts for c in ob.bound_box]
        center=Vector([sum((min(p[i] for p in pts),max(p[i] for p in pts)))/2 for i in range(3)])
        # Board-edge paired ports are right-angle on these exact product front/angle views.
        if center.y<(.5*W-22)*MM:continue
        from mathutils import Matrix
        rotation=Matrix.Rotation(math.pi/2,4,'Z')
        for ob in parts:ob.matrix_world=Matrix.Translation(center)@rotation@Matrix.Translation(-center)@ob.matrix_world
        repaired+=1
    # Contact geometry was previously batched outside each housing: replace it with
    # independent recessed contacts in the rotated cavity rather than leave loose pins.
    if repaired:
        remove('SATA_7_contacts')
        for key,parts in groups.items():
            if not parts:continue
            pts=[ob.matrix_world@Vector(c) for ob in parts for c in ob.bound_box]
            minx,maxx=min(p.x for p in pts)*1000,max(p.x for p in pts)*1000
            miny,maxy=min(p.y for p in pts)*1000,max(p.y for p in pts)*1000
            cz=(min(p.z for p in pts)+max(p.z for p in pts))*500
            for j in range(7):box(key+'_recessed_SATA_contact_'+str(j),((minx+maxx)/2,miny+1.6,cz-3+j),( .25,2,.4),GOLD)
    return repaired

def b550i_back():
    remove('AORUS_aluminium_thermal_baseplate_estimated')
    # Rear image is mirrored relative to component-side board coordinates. Plate
    # outline/cutouts calibrated to 170 mm board; folded lip depth is an estimate.
    outer=[(3,20),(18,4),(151,4),(166,17),(166,151),(150,166),(18,166),(3,150)]
    p=plate('B550I_full_thermal_baseplate_reference_outline',outer,-4.1,-2.65,DARK)
    opening=[(38,18),(45,8),(123,8),(134,20),(134,105),(123,116),(47,116),(38,107)]
    cut(p,plate('temporary_socket_window',opening,-7,0,None))
    cut(p,cub('temporary_rear_M2_window',86,138,94,24,-7,0,None))
    # Through mounting clearances visible in the teardown, not filled by screw discs.
    for pixel in S['mounts']:
        u,v=px(pixel);cut(p,cylinder('temporary_plate_mount',(-3.4,u-W/2,H/2-v),3.8,7,None))
    bevel(p,.3)
    for u,v in [(8,25),(8,52),(8,130),(148,162),(148,9)]:
        cylinder('B550I_plate_fastener',(-4.35,u-W/2,H/2-v),2.3,.65,DARK,n=24)
        cub('B550I_fastener_recess',u,v,2.5,.45,-4.73,-4.69,BLACK)
    # Rear M.2 is a genuine second slot. Retain its cavity and mounting boss.
    cub('B550I_rear_M2_connector_base',128,138,8,22,-3.8,-.9,BLACK,.15)
    for v in [128,148]:cub('B550I_rear_M2_end_wall',124,v,6,1.2,-3.9,-.9,BLACK)
    cylinder('B550I_rear_M2_2280_standoff',(-2.5,49-W/2,H/2-138),2,3,STEEL,inner=.8,n=20)
    # The AM4 socket's reverse support is a stamped plate with a small central
    # component window, not the large open rectangular ring used by the baseline.
    remove('socket_underside_support_backplate');remove('backplate_screw_boss')
    cu,cv=px(S['cpuCenter'])
    outline=[(cu-36,cv-46),(cu-31,cv-51),(cu+31,cv-51),(cu+36,cv-46),(cu+36,cv+46),(cu+31,cv+51),(cu-31,cv+51),(cu-36,cv+46)]
    socket_plate=plate('B550I_AM4_stamped_socket_backplate',outline,-3.8,-1.1,DARK)
    cut(socket_plate,cub('temporary_socket_component_window',cu,cv,22,25,-6,1,None))
    for du in [-27,27]:
        for dv in [-45,45]:
            u,v=cu+du,cv+dv
            cut(socket_plate,cylinder('temporary_socket_fastener_hole',(-2.5,u-W/2,H/2-v),1.55,7,None))
            cylinder('B550I_AM4_threaded_backplate_boss',(-2,u-W/2,H/2-v),2.5,3,STEEL,inner=1.25,n=24)
    bevel(socket_plate,.5)
    p['reference']='UNIKO Hardware B550I AORUS PRO AX teardown; manually reconstructed, not CAD'

def reinforced_dimms():
    if ID!='mb_b550i_aorus':return
    a=px((S['dimms'][0],S['dimmEnds'][0]))[1];b=px((S['dimms'][0],S['dimmEnds'][1]))[1]
    for i,x in enumerate(S['dimms']):
        u=px((x,0))[0]
        for sign in [-1,1]:
            cub('B550I_stainless_DIMM_armour_'+str(i),u+sign*2.8,(a+b)/2,.35,abs(b-a)-4,2,12.5,STEEL,.08)
            for v in [a+3,b-3]:cub('B550I_DIMM_armour_fold',u+sign*2.8,v,1.6,2,1,12,STEEL,.08)

def ps2_insert():
    count=0
    for ob in list(bpy.context.scene.objects):
        if 'PS2' not in ob.name or not ob.name.endswith('hollow_barrel'):continue
        pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
        x=(min(p.x for p in pts)+max(p.x for p in pts))*500
        z=(min(p.z for p in pts)+max(p.z for p in pts))*500
        y=min(p.y for p in pts)*1000+4
        insert=cylinder('B550M_PS2_six_contact_dielectric',(x,y,z),4.3,2,BLACK,'Y',n=32)
        for dx,dz in [(-2.2,1.8),(2.2,1.8),(-2.5,-.5),(2.5,-.5),(-1.3,-2.4),(1.3,-2.4)]:
            cut(insert,cylinder('temporary_PS2_contact_bore',(x+dx,y,z+dz),.48,4,None,'Y',n=16))
        cut(insert,box('temporary_PS2_polarisation_key',(x,y,z+.2),(1.6,4,1.1),None))
        count+=1
    return count

selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(LAYOUTS)
for ID in selected:
    S=LAYOUTS[ID];W,H=S['sizeMm'];a=open_baseline(ID)
    SIDE=material('reference_aluminium_sides',(.53,.56,.59) if ID=='mb_asus_b650a' else (.09,.10,.115),.6,.35)
    DARK=material('anodised_rear_plate',(.022,.026,.031),.45,.48)
    BLACK=material('connector_moulded_black',(.009,.011,.013),0,.6)
    STEEL=material('reinforcement_stainless',(.48,.51,.54),.7,.28)
    GOLD=material('connector_contact_tin_gold',(.48,.31,.1),.6,.3)
    walls=cover_walls();sata=right_angle_sata();reinforced_dimms();ps2=ps2_insert()
    changes=[f'Added {walls} closed end/side wall solids to incomplete I/O/VRM covers; retained rear port apertures.',f'Reoriented {sata} board-edge SATA receptacles and recessed contacts toward their cable-entry direction.']
    changes=[s for s in changes if not s.startswith(('Added 0 ','Reoriented 0 '))]
    if ps2:changes.append('Added a recessed six-contact PS/2 insert and physical polarisation key behind the rear barrel.')
    refs=[{'mb_asus_b650a':'https://rog.asus.com/motherboards/rog-strix/rog-strix-b650-a-gaming-wifi-model/','mb_msi_z790p':'https://www.msi.com/Motherboard/PRO-Z790-P-WIFI','mb_gigabyte_b550m':'https://www.gigabyte.com/Motherboard/B550M-DS3H-rev-10-11-12-13','mb_b550i_aorus':'https://www.gigabyte.com/Motherboard/B550I-AORUS-PRO-AX-rev-10'}[ID]]
    unresolved=['No manufacturer full-board CAD located. Hidden circuitry, precise moulding dimensions and fine reverse traces are not independently measured.','r002 photo-calibration perspective and component-height estimates still require physical or orthographic dimensional validation.']
    if ID=='mb_b550i_aorus':
        b550i_back();changes.extend(['Replaced undersized L-shaped rear plate with a full-board plate, socket and rear M.2 cutouts and folded corner outline from teardown.','Added DIMM stainless side reinforcement and rear M.2 connector/standoff.'])
        refs.append('https://unikoshardware.com/2020/07/90a-mosfet-b550i-aorus-pro-ax-review-english.html')
        unresolved.append('Rear plate thickness/fold depth and tiny rear components remain visual estimates; reviewer photographs are references only, not exported textures.')
    elif ID=='mb_asus_b650a':refs.append('https://pausehardware.com/test-asus-rog-strix-b650-a-gaming-wifi/3/')
    publish_candidate(ID,changes,refs,unresolved)
