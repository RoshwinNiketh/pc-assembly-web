"""Training tools/connectors: correct cavity counts and mechanical construction.

Interface family and pitch are documented; exact keying/moulding dimensions are
still candidates. These are not electrically interchangeable cable pinout models.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def cell(name,y,z,pitch,chamfer=False,front=9,back=-7,contact=.65):
    half=pitch*.47;c=half*.4 if chamfer else 0
    poly=[(-half,-half),(half,-half),(half,half-c),(half-c,half),(-half+c,half),(-half,half-c)] if c else [(-half,-half),(half,-half),(half,half),(-half,half)]
    outer=prism(name+'_keyed_cell',[(y+a,z+b) for a,b in poly],back,front,BLACK)
    inner=[(y+a*.68,z+b*.68) for a,b in poly]
    cut(outer,prism('temporary_terminal_bore',inner,back-1,front+1,None))
    cylinder(name+'_female_contact_sleeve',(4.2,y,z),contact,3,TIN,'X',inner=contact*.63,n=16)
    # Tinned terminal crimp behind the recessed sleeve; nothing protrudes from the mating face.
    cylinder(name+'_rear_crimp',(-3,y,z),contact*.75,3,TIN,'X',inner=contact*.5,n=12)
    tube(name+'_short_cable_tail',[(-7,y,z),(-12,y,z),(-17,y*.94,z*.92)],min(.85,pitch*.23),WIRE)
    return outer

def connector(id):
    for prefix in ['keyed_plug','locking_tab','contact_']:remove(prefix)
    if id=='plug_gpu16':
        cols,rows,pitch=6,2,3
        for r in range(rows):
            for c in range(cols):cell('GPU16_power_'+str(r*cols+c),(c-2.5)*pitch,(r-.5)*pitch,pitch,((c+r)%3==0))
        for c in range(4):cell('GPU16_sense_'+str(c),(c-1.5)*2,4.2,1.8,False,front=8.2,back=-3,contact=.3)
        box('GPU16_signal_bridge',(0,0,3.1),(11,9,.65),BLACK,.15)
        description='Rebuilt as twelve 3 mm-pitch power cavities plus four separate smaller sense cavities; removed the incorrect 2 × 8 contact grid.'
    else:
        cols,rows,pitch={'plug_atx24':(12,2,4.2),'plug_eps8':(4,2,4.2),'plug_pcie8':(4,2,4.2),'plug_fan4':(4,1,2.54),'plug_front2':(2,1,2.54)}[id]
        for r in range(rows):
            for c in range(cols):
                # Key profiles are visibly distinct training candidates, not an
                # assertion of an independently certified moulded terminal map.
                keyed=rows==2 and ((r+c)%2==0 if id=='plug_eps8' else (r*cols+c)%3!=0)
                cell(id+'_terminal_'+str(r*cols+c),(c-(cols-1)/2)*pitch,(r-(rows-1)/2)*pitch,pitch,keyed,contact=.65 if rows==2 else .4)
        description=f'Rebuilt {rows} × {cols} open female cavities at documented {pitch} mm family pitch, with recessed tinned contacts and short cable exits.'
        split=10 if id=='plug_atx24' else 2 if id=='plug_eps8' else 3 if id=='plug_pcie8' else None
        if split:
            y=(split-cols/2)*pitch
            for x in [-4,1]:box('split_housing_coupling_rail',(x,y,0),(2,.45,rows*pitch-.5),BLACK,.1)
        if id=='plug_fan4':
            for y in [-2.54,2.54]:box('PWM_polarisation_guide',(0,y,2.2),(13,.8,1.4),BLACK,.15)
    width=(cols-1)*pitch+pitch*.94;height=rows*pitch*.94
    if rows==2:
        # Positive latch has a lifted release end and distinct flexible stem.
        tube(id+'_locking_latch_flexure',[(-5,0,height/2),(0,0,height/2+2),(6,0,height/2+2.2)],.65,BLACK)
        box(id+'_locking_latch_paddle',(5,0,height/2+2),(4,6,1.1),BLACK,.3)
    else:
        box(id+'_closed_rear_shoulder',(-6,0,0),(1.2,width+.5,height+.5),BLACK,.1)
    return [description,'Added full-depth plastic walls, recessed metal sleeves, cable-exit strain relief and separate latch/guide structure.']

def screw():
    for prefix in ['threaded_shaft','cross_head','driver_slot']:remove(prefix)
    cylinder('M3_minor_diameter_shaft',(-.1,0,0),1.18,5.8,STEEL,n=32)
    # M3 coarse pitch 0.5 mm, continuous helical crest with tapered start.
    verts=[];faces=[];steps=360
    for j in range(steps+1):
        angle=j*math.tau/30;x=-2.8+j/30*.5
        for dx,r in [(-.19,1.17),(0,1.5),(.19,1.17)]:verts.append(((x+dx)*MM,r*math.cos(angle)*MM,r*math.sin(angle)*MM))
    for j in range(steps):
        for k in range(3):l=(k+1)%3;faces.append((3*j+k,3*(j+1)+k,3*(j+1)+l,3*j+l))
    faces.extend([(0,1,2),(3*steps+2,3*steps+1,3*steps)])
    mesh('M3_0p5_continuous_helical_thread',verts,faces,STEEL)
    head=cylinder('M3_pan_head',(3.5,0,0),3,1.5,STEEL,n=48);bevel(head,.32,3)
    for sz in [(1.5,3.5,.65),(1.5,.65,3.5)]:cut(head,box('temporary_Phillips_recess',(4.0,0,0),sz,None,.12))
    return ['Replaced smooth shaft with a continuous M3 × 0.5 helical thread and tapered thread start.','Cut a real cruciform driver recess into the rounded pan head.']

def paste():
    for prefix in ['paste_syringe','plunger','nozzle']:remove(prefix)
    barrel=cylinder('thermal_compound_syringe_barrel',(0,0,0),6,60,PLASTIC,'X',inner=4.8,n=48)
    cylinder('thermal_compound_visible_fill',(0,0,0),4.75,54,PASTE,'X',n=48)
    cylinder('syringe_rear_finger_flange',(-30,0,0),8,2,PLASTIC,'X',inner=4,n=48)
    cylinder('syringe_front_shoulder',(29,0,0),6,2,PLASTIC,'X',inner=1.8,n=48)
    cylinder('syringe_hollow_Luer_nozzle',(35,0,0),2.2,12,PLASTIC,'X',inner=.65,n=32)
    cylinder('syringe_plunger_rod',(-35,0,0),2.2,20,PLASTIC,'X',n=32)
    cylinder('syringe_plunger_thumb_pad',(-45,0,0),8,2,BLACK,'X',n=48)
    for x in [-25,-20,-15,-10,-5,0,5,10,15,20]:box('syringe_volume_tick',(x,-6.05,0),(.3,.08,3 if x%10 else 5),BLACK)
    face_text('syringe_label','THERMAL COMPOUND',(0,6.1,0),(1,0,0),(0,0,-1),2.5,BLACK)
    return ['Rebuilt a generic thermal-compound syringe with hollow barrel/nozzle, finger flange, plunger rod, thumb pad and volume markings.','This is an unbranded training tool, not a claim of a specific manufacturer’s syringe.']

for ID in ['plug_atx24','plug_eps8','plug_pcie8','plug_gpu16','plug_fan4','plug_front2','screw_m3','paste_tool']:
    a=open_baseline(ID)
    BLACK=material('fidelity_connector_black_nylon',(.009,.012,.015),0,.58)
    WIRE=material('fidelity_cable_insulation',(.02,.025,.03),0,.75)
    TIN=material('fidelity_tinned_crimp',(.45,.47,.49),.65,.35)
    STEEL=material('fidelity_zinc_plated_screw',(.45,.48,.51),.7,.34)
    PLASTIC=material('fidelity_syringe_polypropylene',(.68,.69,.67),0,.42)
    PASTE=material('fidelity_thermal_compound',(.23,.25,.26),.1,.68)
    changes=connector(ID) if ID.startswith('plug_') else screw() if ID=='screw_m3' else paste()
    refs=['https://www.molex.com/en-us/products/part-detail/0039012240'] if ID in ['plug_atx24','plug_eps8','plug_pcie8'] else ['https://www.amphenol-cs.com/product-series/minitek-pwr-cem-5-pcie.html'] if ID=='plug_gpu16' else ['https://www.molex.com/en-us/products/series-chart/47054'] if ID=='plug_fan4' else []
    publish_candidate(ID,changes,refs,['Generic training geometry. Exact cable housing key maps, moulding profiles, crimp variants and product-specific dimensions require physical/interface drawing review. No electrical pinout certification is implied.'] if ID.startswith('plug_') else ['Training-tool geometry; no exact screw-head standard or branded paste-syringe replica is claimed.'])
