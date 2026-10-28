"""Case candidates: physical perforated sheets, panel returns and cable hardware.

Uses original NR200P and LANCOOL 216 manufacturer references; does not substitute
NR200P V2/MAX or LANCOOL 217. Fine perforation pitch is explicitly estimated.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def punched(name,center,size,axis='Z',pitch=4.5,r=1.5,thickness=.65):
    """Real through apertures with inner walls and complete outer sheet edges.

    All cells share welded boundaries. No alpha cutout or parallel-bar substitute.
    The editable pitch is an estimate pending a measured material sample.
    """
    nx=max(1,int(size[0]/pitch));ny=max(1,int(size[1]/pitch));dx=size[0]/nx;dy=size[1]/ny
    vs=[];fs=[]
    def p(u,v,h):
        co={'X':(h,u,v),'Y':(u,h,v),'Z':(u,v,h)}[axis]
        return (Vector(center)+Vector(co))*MM
    for x in range(nx):
        for y in range(ny):
            cu=-size[0]/2+(x+.5)*dx;cv=-size[1]/2+(y+.5)*dy;k=len(vs)
            for h in [-thickness/2,thickness/2]:
                for inner in [False,True]:
                    for i in range(8):
                        a=i*math.tau/8;cs,sn=math.cos(a),math.sin(a)
                        # Exact rectangle corners weld between non-square cells.
                        outer=[(dx/2,0),(dx/2,dy/2),(0,dy/2),(-dx/2,dy/2),(-dx/2,0),(-dx/2,-dy/2),(0,-dy/2),(dx/2,-dy/2)]
                        u,v=(r*cs,r*sn) if inner else outer[i]
                        vs.append(p(cu+u,cv+v,h))
            for i in range(8):
                j=(i+1)%8
                fs.extend([(k+i,k+j,k+8+j,k+8+i),(k+16+i,k+24+i,k+24+j,k+16+j),(k+8+i,k+8+j,k+24+j,k+24+i)])
                boundary=(x==0 and i in [3,4]) or (x==nx-1 and i in [0,7]) or (y==0 and i in [5,6]) or (y==ny-1 and i in [1,2])
                if boundary:fs.append((k+i,k+16+i,k+16+j,k+j))
    ob=mesh(name,vs,fs,STEEL)
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-7);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free()
    ob['apertures']=nx*ny;ob['pitch_mm_estimated']=pitch;ob['sheet_thickness_mm_estimated']=thickness
    return ob

def returns(name,axis,coord,u0,u1,v0,v1,parent_obj=None):
    for u in [u0,u1]:
        c={'X':(coord,u,(v0+v1)/2),'Y':(u,coord,(v0+v1)/2),'Z':(u,(v0+v1)/2,coord)}[axis]
        s={'X':(5,1,v1-v0),'Y':(1,5,v1-v0),'Z':(1,v1-v0,5)}[axis]
        ob=box(name+'_folded_edge',c,s,STEEL,.15)
        if parent_obj:parent(ob,parent_obj)

def lancool():
    for prefix in ['top_mesh_vent_bridge','front_mesh_vent_bridge']:remove(prefix)
    top=punched('case_top_panel_punched_steel',(0,0,490.7),(207,448),pitch=4.4,r=1.45)
    front=punched('case_front_mesh_punched_steel',(0,239.4,257.8),(207,446.7),'Y',4.4,1.45)
    top_root=bpy.data.objects.get('case_top_panel');front_root=bpy.data.objects.get('case_front_panel')
    if top_root:parent(top,top_root)
    if front_root:parent(front,front_root)
    # Named groups stay independently removable by the existing workbench.
    returns('case_top_panel','Z',487.5,-104,104,-224,224,top_root)
    returns('case_front_panel','Y',236.8,-104,104,34,481,front_root)
    glass=bpy.data.objects.get('case_side_panel_glass')
    if glass:
        # Official LANCOOL 216 specification is 4 mm tempered glass.
        bpy.context.view_layer.update();inv=glass.matrix_world.inverted()
        xmax=max((glass.matrix_world@v.co).x for v in glass.data.vertices)
        for vertex in glass.data.vertices:
            world=glass.matrix_world@vertex.co;world.x=xmax-2*(xmax-world.x);vertex.co=inv@world
    # Secondary-chamber fan hub, visible on manufacturer's cable-management view.
    box('LAN216_secondary_chamber_fan_hub',(-84,-120,310),(5,45,55),PCB,.4)
    for z in [292,306,320,334]:
        box('LAN216_PWM_hub_socket',(-88,-111,z),(4,9,5),PLASTIC,.2)
        for j in range(4):box('LAN216_PWM_hub_contact',(-90,-114+j*2,z),(.6,.5,.5),TIN)
    for z in [210,320,420]:
        box('LAN216_cable_velcro_strap',(-86,6,z),(2,18,33),RUBBER,.8)
        box('LAN216_cable_loop_fixing',(-82,6,z),(3,25,8),STEEL,.2)
    # Threaded captive fasteners and panel ball/socket returns avoid floating trim.
    for x in [-109,109]:
        for z in [36,478]:cylinder('LAN216_panel_captive_fastener',(x,-230,z),2.4,4,TIN,'Y',n=20)
    # Side of the PSU shroud is perforated, not the optional front dust filter.
    side=punched('LAN216_shroud_side_punched_steel',(111,0,70),(410,72),'X',4.4,1.45)
    return ['Replaced top/front parallel grille bars with closed, welded perforated steel sheets and folded returns.','Added manufacturer-described secondary chamber PWM hub, cable straps and panel fasteners.','Corrected tempered-glass thickness to the documented 4 mm; added vented PSU-shroud side.']

def nr200():
    remove('web_front_panel_perforation')
    remove('top_mesh_vent_bridge');remove('bottom_filter_vent_bridge')
    top=punched('case_top_panel_punched_steel',(0,0,291),(157,344),'Z',4.2,1.35)
    bottom=punched('NR200_bottom_punched_steel',(0,0,13),(151,334),'Z',4.2,1.35)
    for ob,node in [(top,'case_top_panel'),(bottom,'case_bottom_filter')]:
        root=bpy.data.objects.get(node)
        if root:parent(ob,root)
    # Original NR200P's right side is vented. Baseline had a solid blank side wall.
    old_panel=bpy.data.objects.get('case_right_side_panel')
    panel_parent=old_panel.parent if old_panel else None
    remove('case_right_side_panel')
    panel=punched('case_right_side_panel',(-91.5,0,155),(336,236),'X',4.2,1.35)
    if panel_parent:parent(panel,panel_parent)
    returns('case_right_side_panel','X',-89,-171,171,34,277,panel_parent)
    returns('case_front_panel','Y',184,-83,83,25,285,bpy.data.objects.get('case_front_panel'))
    # Smooth original front panel has no tall vertical silver stripes.
    # Top USB mouths get recessed openings rather than metallic filled rectangles.
    remove('front_USB_shell')
    for x in [-38,-13]:
        base=box('NR200_front_USB_housing',(x,165,282.8),(16,12,7),PLASTIC,.4)
        cut(base,box('temporary_USB_mouth',(x,165,286),(13.5,5.5,5),None))
        box('NR200_USB_blue_tongue',(x,165,284),(11,1.5,1.4),BLUE,.15)
        for j in range(9):box('NR200_USB_contact',(x-4+j,165,284.8),(.45,1.5,.2),TIN)
    # PSU cage folds from the motherboard side; retain original SFX bracket frame.
    for y in [50,150]:box('NR200_SFX_bracket_side_fold',(79,y,186),(1.2,4,82),STEEL,.3)
    box('NR200_front_PSU_cable_access',(20,151,185),(123,1.2,76),STEEL,.3)
    # Chassis rivets and captive panel pins, visible from front/reverse/bottom.
    for x in [-86,86]:
        for y in [-175,175]:
            for z in [24,279]:cylinder('NR200_frame_rivet',(x,y,z),2.2,1.1,STEEL,n=20)
    for y in [-160,160]:
        for x in [-86,86]:cylinder('NR200_panel_ball_pin',(x,y,268),2.4,5,TIN,n=20)
    return ['Removed unsupported vertical stripes from smooth NR200P front panel.','Rebuilt top, bottom and right-side ventilation as perforated sheets with real hole walls and panel thickness.','Added return flanges, SFX cage folds, frame rivets, captive pins and recessed front USB receptacles.']

for ID in ['case_lancool_216','case_nr200p','case_lancool_216_aio']:
    a=open_baseline(ID)
    STEEL=material('fidelity_powder_coated_SGCC',(.035,.041,.047),.25,.58)
    PLASTIC=material('fidelity_black_PBT',(.009,.011,.013),0,.55)
    PCB=material('fidelity_fan_hub_PCB',(.016,.023,.02),0,.72)
    RUBBER=material('fidelity_velcro',(.018,.019,.021),0,.9)
    TIN=material('fidelity_tinned_fastener',(.42,.45,.48),.7,.3)
    BLUE=material('fidelity_USB3_blue',(.015,.1,.32),0,.5)
    changes=nr200() if ID=='case_nr200p' else lancool()
    refs=['https://www.coolermaster.com/en-global/products/masterbox-nr200p.html'] if ID=='case_nr200p' else ['https://lian-li.com/product/lancool-216/']
    publish_candidate(ID,changes,refs,['Perforation diameter/pitch and internal sheet folds are visual estimates; a full manufacturer chassis CAD model was not available.','Existing frame, I/O placement, drive-cage and fan details still need physical measurement to certify all-angle exactness.'])
