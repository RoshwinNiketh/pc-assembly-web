"""Exact SKU PSU candidates; exterior construction corrections only.

SF750 2024 gets the triangular fan ventilation visible in the official gallery.
Port positions not documented in mechanical drawings remain review estimates.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def vent_sheet(name,center,size,pitch,hole,axis='Z',mask=None):
    nx=int(size[0]/pitch);ny=int(size[1]/pitch);dx=size[0]/nx;dy=size[1]/ny;verts=[];faces=[]
    def p(x,y):return (Vector(center)+Vector({'Z':(x,y,0),'Y':(x,0,y),'X':(0,x,y)}[axis]))*MM
    for i in range(nx):
        for j in range(ny):
            x=-size[0]/2+(i+.5)*dx;y=-size[1]/2+(j+.5)*dy
            outer=[(x-dx/2,y-dy/2),(x+dx/2,y-dy/2),(x+dx/2,y+dy/2),(x-dx/2,y+dy/2)]
            k=len(verts);verts.extend(p(*co) for co in outer)
            if mask and not mask(x,y):faces.append((k,k+1,k+2,k+3));continue
            if hole=='triangle':
                r=min(dx,dy)*.32;inner=[(x-r,y-r*.7),(x+r,y-r*.7),(x,y+r)]
                verts.extend(p(*co) for co in inner)
                faces.extend([(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+6),(k+3,k,k+4,k+6)])
            else:
                r=min(dx,dy)*.37
                inner=[(x+r*math.cos(a*math.tau/6),y+r*math.sin(a*math.tau/6)) for a in range(6)]
                verts.extend(p(*co) for co in inner)
                # Polygon ring split into four corner sectors.
                faces.extend([(k,k+1,k+9,k+8),(k+1,k+2,k+5,k+4,k+9),(k+2,k+3,k+6,k+5),(k+3,k,k+8,k+7,k+6)])
    ob=mesh(name,verts,faces,STEEL)
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free()
    sol=ob.modifiers.new('folded_sheet_thickness','SOLIDIFY');sol.thickness=.0007;sol.offset=0
    return ob

def socket(name,center,cols,rows,pitch=3):
    x,y,z=center;w=(cols-1)*pitch+3.7;h=(rows-1)*pitch+4
    # Rear support and common moulded outer skirt; cable-entry cavities are open.
    box(name+'_back',(x,y-5.8,z),(w,1.2,h),PLASTIC,.2)
    for side in [-1,1]:
        box(name+'_rim_vertical',(x+side*w/2,y-2.7,z),(.7,6,h),PLASTIC,.15)
        box(name+'_rim_horizontal',(x,y-2.7,z+side*h/2),(w,6,.7),PLASTIC,.15)
    for r in range(rows):
        for c in range(cols):
            cx=x+(c-(cols-1)/2)*pitch;cz=z+(r-(rows-1)/2)*pitch
            for s in [-1,1]:
                box(name+'_cell_wall',(cx+s*(pitch/2-.2),y-2.7,cz),(.4,6,pitch),PLASTIC)
                box(name+'_cell_wall',(cx,y-2.7,cz+s*(pitch/2-.2)),(pitch,6,.4),PLASTIC)
            cylinder(name+'_recessed_terminal',(cx,y-3.5,cz),.52,2,TIN,'Y',inner=.3,n=12)
    box(name+'_latch_land',(x,y-.5,z+h/2+1),(4,2,1.5),PLASTIC,.2)

def sf750():
    # Preserve every anchor, but replace the block placeholder with a real sheet
    # enclosure and fan cavity. The selected generation remains CP-9020284.
    for prefix in ['SFX_steel_housing','92mm_fan','fan_grille','AC_inlet','IEC_pin','power_switch','Type5_socket','model_label']:remove(prefix)
    for x in [-62.15,62.15]:box('SF750_side_folded_steel',(x,0,0),(.7,100,63.5),STEEL,.4)
    box('SF750_rating_side_panel',(0,0,-31.4),(124,100,.7),STEEL,.4)
    fan=vent_sheet('SF750_triangular_fan_perforations',(0,0,31.4),(124,99),5,'triangle',mask=lambda x,y:x*x+y*y<44*44)
    rear=vent_sheet('SF750_hexagonal_AC_panel',(0,-49.65,0),(124,62.5),4.3,'hex','Y',mask=lambda x,y:x<16 or y<-25)
    # Inlet and switch on the right of the grille, as shown in Corsair's gallery.
    cut(rear,box('temporary_SF750_IEC_aperture',(37,-50,-12),(29,5,22),None))
    cut(rear,box('temporary_SF750_switch_aperture',(37,-50,14),(20,5,13),None))
    iec=box('SF750_IEC_C14_moulded_inlet',(37,-47.5,-12),(29,5,22),PLASTIC,.8)
    cut(iec,box('temporary_IEC_recess',(37,-50,-12),(24,7,17),None,1))
    for x,z in [(31,-15),(43,-15),(37,-7)]:box('SF750_IEC_contact',(x,-47,z),(2,3,4.5),TIN,.2)
    box('SF750_power_rocker',(37,-50.1,14),(17,2,10),PLASTIC,.7)
    face_text('SF750_rocker_I_O','I    O',(37,-51.2,14),(1,0,0),(0,0,1),2.4,WHITE)
    # Fan assembly is recessed behind the punched fan panel.
    cylinder('SF750_92mm_fan_frame',(0,0,25),45,9,PLASTIC,'Z',inner=41,n=64)
    cylinder('SF750_fan_motor',(0,0,23),12,8,PLASTIC,'Z',n=32)
    for i in range(9):
        a=i*math.tau/9;poly=[]
        for r,da in [(12,0),(40,-.16),(42,.2),(18,.5)]:poly.append((r*math.cos(a+da),r*math.sin(a+da)))
        vs=[(x*MM,y*MM,z*MM) for z in [24,25.1] for x,y in poly]
        mesh('SF750_swept_fan_blade',vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],PLASTIC)
    for i in range(4):
        a=i*math.tau/4+.5;tube('SF750_fan_stator',[(12*math.cos(a),12*math.sin(a),20),(44*math.cos(a),44*math.sin(a),20)],1,PLASTIC)
    modular=box('SF750_Type5_modular_panel',(0,49.65,0),(124,.7,62.5),STEEL,.3)
    # Positions are staging estimates until a matching orthographic port photo is available.
    for name,x,z,c in [('ATX18',-43,-15,9),('ATX10',-43,13,5),('CPU_PCIE_0',-4,14,4),('CPU_PCIE_1',16,14,4),('CPU_PCIE_2',36,14,4),('SATA_0',-4,-14,3),('SATA_1',14,-14,3),('SATA_2',32,-14,3)]:
        w=(c-1)*3+4;cut(modular,box('temporary_modular_cut',(x,50,z),(w,4,8),None));socket('SF750_Type5_'+name,(x,50,z),c,2)
    for x in [-62.54,62.54]:
        box('SF750_side_identity_label',(x,0,0),(.04,87,44),LABEL,.5)
        sign=1 if x>0 else -1
        face_text('SF750_product_identity','CORSAIR   SF750',(x+sign*.03,0,0),(0,sign,0),(0,0,1),7,WHITE)
    for x in [-54,54]:
        for y in [-42,42]:cylinder('SF750_case_fastener',(x,y,31.55),1.7,.25,PLASTIC,'Z',n=20)
    return ['Replaced solid SFX placeholder with six folded panels, real triangular fan apertures and hexagonal rear ventilation from the official 2024 product view.','Rebuilt recessed 92 mm fan, IEC inlet, rocker and physical Type-5-style connector cavities.','Added supported side identity panels and chassis fasteners; no internal electrical servicing geometry claimed.']

def atx(id):
    fan=bpy.data.objects.get('psu_fan_panel')
    # Existing modular ports already have real cavities; improve the case seams
    # and stationary bearing supports without changing the PSU cable family.
    if fan:
        pts=[fan.matrix_world@Vector(p) for p in fan.bound_box];z=sum(p.z for p in pts)*125
        radius=65 if id=='psu_rm850x' else 57
        for j in range(4):
            a=math.pi/4+j*math.pi/2;tube('PSU_stationary_fan_support',[(radius*.22*math.cos(a),radius*.22*math.sin(a),z+11),(radius*.95*math.cos(a+.14),radius*.95*math.sin(a+.14),z+11)],1,PLASTIC)
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith('IEC_sidewall'):
            ob['inspection_note']='Retained original cavity and contact geometry; exact moulded inlet profile requires review.'
    # Remove the duplicate filled inlet block previously placed behind a second
    # unrelated location; the existing product-specific IEC assembly stays intact.
    remove('web_IEC_inlet_back')
    return ['Added stationary fan motor supports and retained separately modelled modular cavities.','Removed duplicate filled IEC block; preserved exact catalogue PSU generation, case dimensions and named anchors.']

for ID in ['psu_focus1000','psu_rm650e','psu_rm850x','psu_sf750']:
    a=open_baseline(ID)
    STEEL=material('fidelity_PSU_powder_coat',(.035,.04,.045),.3,.55)
    PLASTIC=material('fidelity_PSU_PBT',(.009,.012,.014),0,.6)
    TIN=material('fidelity_PSU_tinned_contact',(.42,.45,.47),.7,.3)
    WHITE=material('fidelity_PSU_white_print',(.78,.8,.81),0,.6)
    LABEL=material('fidelity_PSU_side_label',(.01,.012,.014),0,.7)
    changes=sf750() if ID=='psu_sf750' else atx(ID)
    refs={'psu_focus1000':'https://seasonic.com/wp-content/uploads/2024/04/FOCUS-GX-FX.pdf','psu_rm650e':'https://www.corsair.com/us/en/p/psu/CP-9020302-NA/rme-series-rm650e-fully-modular-low-noise-atx-power-supply-cp-9020302-na','psu_rm850x':'https://www.corsair.com/us/en/p/psu/cp-9020180-na/rmx-series-rm850x-850-watt-80-plus-gold-certified-fully-modular-psu-cp-9020180-na','psu_sf750':'https://www.corsair.com/us/en/p/psu/cp-9020284-na/sf-series-sf750-fully-modular-80-plus-platinum-sfx-power-supply-cp-9020284-na'}
    unresolved=['Exact side/rating artwork, modular keying/layout, stamped vents and internal component arrangement still require matching-revision reference verification. Electrical pinouts are not inferred from geometry.']
    if ID=='psu_sf750':unresolved.append('SF750 port layout and estimated Micro-Fit-style mouldings need an orthographic photo before installation frames can be aligned. Fan perforation layout is traced in style from the official gallery, not manufacturer CAD.')
    publish_candidate(ID,changes,[refs[ID]],unresolved)
