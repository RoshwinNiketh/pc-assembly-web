"""Cooling candidates; NF-P12 fan uses vendor public STEP, not a guessed fan."""
import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def noctua():
    cad=json.loads((ROOT/'assets-src/fidelity/references/vendor-noctua/NF-P12_redux_mesh.json').read_text(encoding='utf-8'))
    for prefix in ['fan_square_frame','NF_P12_redux_1700_housing','NF_P12_redux_1700_motor_hub','NF_P12_redux_1700_swept_blades','fan_corner_pad']:remove(prefix)
    pivot=bpy.data.objects['NF_P12_redux_1700_fan_blades_0']
    for part in cad['parts']:
        verts=[((96+y)*MM,(22.5-z)*MM,x*MM) for x,y,z in part['verticesMm']]
        impeller='impeller' in part['name'].lower()
        ob=mesh('Noctua_public_CAD_'+part['name'],verts,part['triangles'],ROTOR if impeller else FAN_LABEL if 'Label' in part['name'] else FRAME)
        for poly in ob.data.polygons:poly.use_smooth=True
        if impeller:parent(ob,pivot)
        ob['manufacturerCAD']='NF-P12_redux_Public-CAD.stp';ob['source_sha256']=cad['stepSha256'];ob['vendor_limitations']=cad['limitations']
    return ['Replaced generic fan housing, impeller, hub and pads with tessellated official NF-P12 redux public CAD.','Kept the official fan impeller as a child of the original animated pivot; retained spring clips and cooler installation frames.']

def supported_fan(prefix,center,axis,radius,depth):
    # Stationary spokes connect the rear bearing housing to the fan frame. They
    # must not rotate with the blades or float in the intake opening.
    x,y,z=center
    for j in range(4):
        a=math.pi/4+j*math.pi/2
        if axis=='Y':pts=[(x+radius*.24*math.cos(a),y-depth/2,z+radius*.24*math.sin(a)),(x+radius*.68*math.cos(a+.17),y-depth/2,z+radius*.68*math.sin(a+.17)),(x+radius*.97*math.cos(a+.1),y-depth/2,z+radius*.97*math.sin(a+.1))]
        elif axis=='Z':pts=[(x+radius*.24*math.cos(a),y+radius*.24*math.sin(a),z+depth/2),(x+radius*.70*math.cos(a+.17),y+radius*.70*math.sin(a+.17),z+depth/2),(x+radius*.97*math.cos(a+.1),y+radius*.97*math.sin(a+.1),z+depth/2)]
        else:pts=[(x-depth/2,y+radius*.24*math.cos(a),z+radius*.24*math.sin(a)),(x-depth/2,y+radius*.7*math.cos(a+.17),z+radius*.7*math.sin(a+.17)),(x-depth/2,y+radius*.97*math.cos(a+.1),z+radius*.97*math.sin(a+.1))]
        tube(prefix+'_stationary_stator_spoke',pts,1,BLACK)
    cylinder(prefix+'_rear_bearing_motor',center,radius*.26,depth*.7,BLACK,axis,n=32)

def ax120():
    supported_fan('TL_C12C',(86,35.5,0),'Y',55,23)
    # Documented direct-touch four-heatpipe base, rather than an all-silver square.
    for z in [-9,-3,3,9]:box('AX120_exposed_direct_touch_heatpipe',(-.015,0,z),(.035,36,5.4),COPPER,.12)
    for sign in [-1,1]:
        tube('AX120_fan_wire_clip_return',[(39,20,sign*58.5),(39,23,sign*60),(51,25,sign*60)],.55,STEEL)
    return ['Added stationary fan bearing supports and connected spring-clip returns.','Added four copper direct-contact heatpipe strips at the coldplate surface, matching the product’s direct-touch construction.']

def rm1():
    # The Laminar RM1 uses four push pins, not the generic two-screw cooler bridge.
    for prefix in ['cooler_mounting_bridge','cooler_mount_screw','web_RM1_pushpin_arm']:remove(prefix)
    for y in [-39,39]:
        for z in [-39,39]:
            sy,sz=(1 if y>0 else -1),(1 if z>0 else -1)
            ob=prism('RM1_integrated_diagonal_pushpin_arm',[(sy*24,sz*24),(sy*30,sz*20),(sy*44,sz*34),(sy*44,sz*44),(sy*34,sz*44),(sy*20,sz*30)],7,11,BLACK);bevel(ob,.6)
            for offset in [-1,1]:box('RM1_split_pushpin_leg',(0,y+offset*.8,z),(5,.85,1.4),WHITE,.15)
            cylinder('RM1_pushpin_retaining_collar',(7,y,z),3.5,2,BLACK,inner=1.5,n=24)
    return ['Removed the unsupported two-screw mounting bridge from the push-pin RM1.','Rebuilt connected diagonal push-pin arms, retaining collars and split locating legs.']

def pump():
    # Coldplate screw ring and actual swivel collars remain individually editable.
    for y,z in [(-22,-22),(-22,22),(22,-22),(22,22),(-22,0),(22,0),(0,-22),(0,22)]:
        cylinder('LE520_coldplate_countersunk_fastener',(.02,y,z),1.45,.28,STEEL,n=24)
        box('LE520_coldplate_fastener_recess',(-.14,y,z),(.025,1.4,.25),BLACK)
    for z in [-14,14]:
        cylinder('LE520_swivel_hose_barb',(40,44,z),5.3,7,BLACK,'Y',inner=2.6,n=32)
        for y in [42,44,46]:cylinder('LE520_hose_barb_retention_ridge',(40,y,z),5.6,.6,BLACK,'Y',inner=4.9,n=32)
    return ['Added recessed coldplate fastening ring and hollow, ridged swivel hose collars.']

def radiator():
    remove('radiator_fin');remove('radiator_louvered_fin')
    # Wavy foil between flat coolant tubes is visible from both radiator faces.
    for gap in range(23):
        left=-55+gap*4.8;right=left+2.7;points=[]
        for j in range(241):points.append((left if j%2==0 else right,-119+j*238/240))
        vs=[]
        for z in [26,51]:
            for side in [-1,1]:vs.extend(((x+side*.045)*MM,y*MM,z*MM) for x,y in points)
        n=len(points);fs=[]
        for i in range(n-1):
            j=i+1;fs.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
        fs.extend([(0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)])
        mesh('LE520_folded_heat_exchange_foil_'+str(gap),vs,fs,ALUMINIUM)
    for center in [(0,60,12.5),(0,-60,12.5)]:supported_fan('LE520_radiator_fan',center,'Z',50,23)
    # Tank anti-leak valve and manufacturer-shaped drain/seal plugs.
    cylinder('LE520_radiator_anti_leak_valve',(60,130,38.5),4,2,BLACK,'X',inner=1.5,n=32)
    return ['Replaced flat radiator fin bars with continuous folded foil strips between coolant channels.','Added stationary fan supports and a distinct radiator anti-leak valve.']

for ID in ['cooler_ax120','cooler_laminar','cooler_le520','cooler_u12s_redux','cooler_le520_radiator']:
    a=open_baseline(ID)
    BLACK=material('fidelity_cooler_moulded_black',(.018,.021,.024),0,.58)
    WHITE=material('fidelity_retention_nylon',(.57,.59,.58),0,.6)
    STEEL=material('fidelity_cooler_fastener',(.43,.46,.48),.7,.3)
    COPPER=material('fidelity_cooler_copper',(.48,.23,.09),.8,.3)
    ALUMINIUM=material('fidelity_radiator_foil',(.045,.05,.055),.55,.45)
    FRAME=material('Noctua_redux_light_grey_frame',(.65,.68,.7),0,.48)
    ROTOR=material('Noctua_redux_dark_grey_rotor',(.11,.14,.16),0,.48)
    FAN_LABEL=material('Noctua_redux_rear_hub_label',(.34,.37,.39),0,.65)
    if ID=='cooler_u12s_redux':changes=noctua();refs=['https://www.noctua.at/en/products/nh-u12s-redux/specifications','https://www.noctua.at/en/3d-cad-models','https://www.noctua.at/en/products/nf-p12-redux-1700-pwm/downloads']
    elif ID=='cooler_ax120':changes=ax120();refs=['https://www.thermalright.com/product/assassin-x-120-refined-se/']
    elif ID=='cooler_laminar':changes=rm1();refs=['https://www.intel.com/content/www/us/en/support/articles/000089190/processors/intel-core-processors.html']
    else:changes=radiator() if ID.endswith('radiator') else pump();refs=['https://www.deepcool.com/products/Cooling/cpuliquidcoolers/LE520-240mm-Liquid-CPU-Cooler-1851-1700-AM5/2024/16608.shtml']
    unresolved=['Cooler mounting kits, fins, screws and hidden coldplate details remain reconstructed estimates, pending exact revision/physical measurement.']
    if ID=='cooler_u12s_redux':unresolved.append('Noctua public CAD deliberately modifies impeller/internal frame details while retaining external/mount dimensions. See the unmodified vendor README; visualization/integration only, not manufacturing or airflow simulation.')
    publish_candidate(ID,changes,refs,unresolved)
