"""CPU, DIMM and NVMe geometry candidates with explicit layout limitations."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from mathutils import Matrix

def face_text(name,value,origin,right,up,size,mat):
    curve=bpy.data.curves.new(name,'FONT');curve.body=value;curve.size=size*MM;curve.align_x='CENTER';curve.align_y='CENTER';curve.extrude=.006*MM
    ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob);curve.materials.append(mat)
    right,up=Vector(right),Vector(up);normal=right.cross(up)
    ob.matrix_world=Matrix(((right.x,up.x,normal.x,origin[0]*MM),(right.y,up.y,normal.y,origin[1]*MM),(right.z,up.z,normal.z,origin[2]*MM),(0,0,0,1)))
    return ob

def cpu(id):
    changes=['Added the visible substrate lamination edge and IHS adhesive/skirt transition.']
    substrate=bpy.data.objects['cpu_substrate'];pts=[substrate.matrix_world@v.co for v in substrate.data.vertices]
    ymin,ymax=min(p.y for p in pts)*1000,max(p.y for p in pts)*1000;zmin,zmax=min(p.z for p in pts)*1000,max(p.z for p in pts)*1000
    for y in [ymin+.08,ymax-.08]:box('CPU_edge_laminate_copper',( .78,y,(zmin+zmax)/2),(.07,.06,zmax-zmin-.6),COPPER)
    for z in [zmin+.08,zmax-.08]:box('CPU_edge_laminate_copper',(.78,0,z),(.07,ymax-ymin-.6,.06),COPPER)
    if id=='cpu_r7_7800x3d':
        remove('AM5_lobed_IHS')
        # Eight distinct peripheral support feet, rather than a four-corner H block.
        poly=[(-13,-14),(-13,-18),(-7,-18),(-7,-14),(7,-14),(7,-18),(13,-18),(13,-13),(18,-13),(18,-7),(14,-7),(14,7),(18,7),(18,13),(13,13),(13,18),(7,18),(7,14),(-7,14),(-7,18),(-13,18),(-13,13),(-18,13),(-18,7),(-14,7),(-14,-7),(-18,-7),(-18,-13),(-13,-13)]
        ihs=prism('AM5_eight_foot_nickel_IHS',poly,1.5,4.3,NICKEL);bevel(ihs,.4,3)
        skirt=prism('AM5_IHS_black_adhesive_skirt',[(u*.985,v*.985) for u,v in poly],1.35,1.52,ADHESIVE)
        remove('exposed_SMD')
        # Small passives are visible in the side cutouts. Exact routing/population
        # is not public in the specification and remains identified as illustrative.
        for turn in range(4):
            for s in [-4.5,-2.7,-.9,.9,2.7,4.5]:
                y,z=(s,16.2) if turn==0 else (16.2,s) if turn==1 else (s,-16.2) if turn==2 else (-16.2,s)
                box('AM5_exposed_decoupling_capacitor',(1.8,y,z),(.55,1.1,.6),SMD,.1)
        changes.append('Rebuilt AM5 IHS as an eight-foot outline with rounded edge transitions and separate exposed substrate cutouts.')
    else:
        ihs=bpy.data.objects['integrated_heat_spreader'];bounds=[ihs.matrix_world@v.co for v in ihs.data.vertices]
        lo=Vector([min(p[i] for p in bounds) for i in range(3)])*1000;hi=Vector([max(p[i] for p in bounds) for i in range(3)])*1000
        box('IHS_perimeter_adhesive_skirt',(1.43,(hi.y+lo.y)/2,(hi.z+lo.z)/2),(.16,hi.y-lo.y-.2,hi.z-lo.z-.2),ADHESIVE,.25)
        if id.startswith('cpu_i'):
            # Visible metal flange below the upper heat-spreading surface.
            box('LGA1700_IHS_lower_flange',(1.7,0,0),(.7,34.4,41.4),NICKEL,.7)
            changes.append('Added LGA1700 lower IHS flange; retained documented 45 × 37.5 mm substrate envelope.')
    return changes

def dimm(id):
    remove('web_capacity_label')
    ddr5=id.endswith('ddr5');width=8 if ddr5 else 7.2
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or not ob.name.startswith(('heat_spreader','stamped_diagonal_rib','product_mark','brand_mark','generation_label')):continue
        bpy.context.view_layer.update();world=[ob.matrix_world@v.co for v in ob.data.vertices]
        center=sum(p.y for p in world)/len(world);offset=-.24*MM if center>0 else .24*MM
        inv=ob.matrix_world.inverted()
        for vertex,p in zip(ob.data.vertices,world):p.y+=offset;vertex.co=inv@p
    # A label belongs on the wide face. The baseline's +X-facing text extended
    # 22 mm beyond the actual PCB thickness and was not attached to any surface.
    box('DIMM_rear_SKU_sticker',(24,-width/2-.03,0),(8,.04,39),LABEL)
    face_text('DIMM_SKU_print',('CMH32GX5M2B6000C30\n16GB DDR5-6000' if ddr5 else 'KF432C16BBK2/16\n8GB DDR4-3200'),(24,-width/2-.06,0),(0,0,-1),(1,0,0),1.8,PRINT)
    # Folded ends and top returns attach both independent aluminium sheets.
    for sign in [-1,1]:
        for z in [-64,64]:box('DIMM_spreader_folded_end',(22,sign*(width/2-.5),z),(24,1.1,2.3),SHELL,.25)
        box('DIMM_thermal_interface_strip',(16,sign*2.55,0),(10,.4,115),ADHESIVE,.2)
    changes=['Removed floating capacity text; placed a physical SKU sticker on the broad rear face.','Added folded spreader ends and internal thermal-interface strips.']
    if not ddr5:
        for ob in list(bpy.context.scene.objects):
            if ob.type=='MESH' and ob.name.startswith('DRAM_package'):
                c=sum((ob.matrix_world@Vector(p) for p in ob.bound_box),Vector())/8
                if c.y>0:bpy.data.objects.remove(ob,do_unlink=True)
        changes.append('Removed the second row of DRAM packages to match the Kingston 1Rx8/eight-package module datasheet.')
    else:
        # Ten addressable zones are behind an opal diffuser, not exposed luminous bricks.
        for j in range(10):box('VENGEANCE_ten_zone_LED',(39.5,0,-54+j*12),(1.2,1.8,2.2),LED,.2)
        changes.append('Added ten separate LED emitters under the existing RGB diffuser.')
    return changes

def ssd(id):
    is_samsung=id=='ssd_990pro'
    if is_samsung:
        box('990PRO_copper_heat_spreading_back_label',(-.09,43,0),(.07,62,20),COPPER,.25)
        box('990PRO_reverse_compliance_sticker',(-.145,43,0),(.035,60,19.5),LABEL,.25)
        face_text('990PRO_reverse_product_mark','SAMSUNG SSD 990 PRO\n2TB  |  M.2 2280',(-.17,43,0),(0,1,0),(0,0,-1),1.2,PRINT)
        # 990 PRO has a DRAM cache; SN770 is a DRAM-less HMB design.
        box('990PRO_LPDDR4_cache_package',(1.3,32,1),(.95,8,9),CHIP,.25)
    # Proper plated sides and substrate layers, kept within the existing 22 × 80 envelope.
    for z in [-10.9,10.9]:box('NVMe_FR4_exposed_edge',(.42,39,z),(.12,69,.1),LAMINATE)
    for j,y in enumerate([8,11,14,17,24,28,31,34,38,65,68,71]):
        for z in [-9.4,9.4]:
            box('NVMe_0402_passive_body',(1.05,y,z),(.4,1,.5),SMD,.06)
            for dy in [-.45,.45]:box('NVMe_0402_tinned_terminal',(1.05,y+dy,z),(.4,.2,.52),TIN)
    return ['Added copper-backed reverse thermal/compliance label and cache package on 990 PRO; retained DRAM-less SN770 identity.' if is_samsung else 'Retained DRAM-less SN770 design; added edge laminations and component terminals.','Added substrate edge lamination and separate tinned terminals on small passives.']

IDS=['cpu_i5_14600k','cpu_i9_14900k','cpu_i5_14400','cpu_r5_5600x','cpu_r7_7800x3d','ram_corsair_ddr5','ram_kingston_ddr4','ssd_990pro','ssd_sn770']
for ID in IDS:
    a=open_baseline(ID)
    NICKEL=material('fidelity_nickel_plated_copper',(.56,.58,.59),.72,.36)
    COPPER=material('fidelity_exposed_copper',(.38,.19,.08),.72,.4)
    ADHESIVE=material('fidelity_black_adhesive',(.014,.016,.018),0,.88)
    SMD=material('fidelity_ceramic_capacitor',(.16,.14,.11),0,.6)
    TIN=material('fidelity_SMD_solder',(.42,.44,.45),.7,.3)
    LABEL=material('fidelity_compliance_label',(.72,.73,.72),0,.7)
    PRINT=material('fidelity_label_print',(.02,.024,.027),0,.7)
    SHELL=material('fidelity_spreader_returns',(.035,.039,.042),.45,.5)
    CHIP=material('fidelity_chip_epoxy',(.018,.02,.024),0,.7)
    LAMINATE=material('fidelity_FR4_edge',(.14,.16,.09),0,.65)
    LED=material('fidelity_LED_package',(.75,.79,.8),0,.4)
    if ID.startswith('cpu_'):
        changes=cpu(ID);refs=['https://cdrdv2-public.intel.com/743844/743844-015.pdf'] if ID.startswith('cpu_i') else ['https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7800x3d.html'] if '7800' in ID else ['https://www.amd.com/en/products/processors/desktops/ryzen/5000-series/amd-ryzen-5-5600x.html']
        unresolved=['IHS local profiles, etching and component locations remain visual estimates. Exact land/pin map and package stepping require a matching underside reference; existing contact arrays remain illustrative.']
    elif ID.startswith('ram_'):
        changes=dimm(ID);refs=['https://help.corsair.com/hc/en-us/articles/34381966388881-RAM-Memory-Module-Dimensions'] if 'ddr5' in ID else ['https://www.kingston.com/datasheets/KF432C16BBK2_16.pdf']
        unresolved=['Spreader moulding/rib outlines and exact PCB population require higher-resolution matching-SKU references. Sticker shows product identity, not an invented serial number.']
    else:
        changes=ssd(ID);refs=['https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_NVMe_SSD_990_PRO_Datasheet_Rev.1.0_10129514049640.pdf','https://www.tech-critter.com/samsung-990-pro-2tb-review/'] if ID=='ssd_990pro' else ['https://documents.sandisk.com/content/dam/asset-library/en_us/assets/public/western-digital/product/internal-drives/wd-black-ssd/product-brief-wd-black-sn770-nvme-ssd.pdf']
        unresolved=['Passive positions and label typography are reconstructed, not a traced production PCB revision. Exact reverse regulatory artwork and NAND/DRAM package dimensions need matching '+('2 TB' if ID=='ssd_990pro' else '1 TB')+' photographs.']
    publish_candidate(ID,changes,refs,unresolved)
