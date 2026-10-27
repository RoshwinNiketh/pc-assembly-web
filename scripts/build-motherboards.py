"""PC Labz motherboard r002: calibrated product-specific visual reconstructions.

Run with Blender --background --factory-startup --python scripts/build-motherboards.py.
Only writes this web project's assets-src. Photography is projected onto real
separate surfaces. Undocumented component heights are estimates, not CAD data.
Authoring: +X board normal, +Y picture-right, +Z picture-up; metres. glTF export
therefore keeps the simulator's +X normal, +Y up, -Z picture-right convention.
"""
import bpy, math, json, hashlib, os, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
LAYOUTS=json.loads((ROOT/'assets-src/references/motherboards/layouts.json').read_text(encoding='utf-8'))
TEXTURES=ROOT/'assets-src/textures/motherboards'
MANIFEST=json.loads((ROOT/'assets-src/web-delivery.json').read_text(encoding='utf-8'))
REPORT=[]
MM=.001

def material(name,color,metal=0,rough=.45,image=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if image:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(image),check_existing=True)
        t.interpolation='Linear';m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
    return m

def materials(id):
    global BLACK,GRAY,SILVER,GOLD,FR4,WHITE,BLUE,RED,TEX,PCB,METAL_TEX,IO_TEX,RUBBER,CONTACT
    BLACK=material('black_PBT_moulded_plastic',(.008,.01,.013),0,.6)
    GRAY=material('dark_graphite_heatsink_sides',(.065,.071,.078),.45,.36)
    RUBBER=material('recesses_and_contact_shadows',(.004,.005,.006),0,.9)
    SILVER=material('nickel_tin_stainless_steel',(.49,.52,.55),.55,.32)
    GOLD=material('plated_contact_and_brass',(.52,.32,.09),.55,.3)
    CONTACT=material('subtle_LGA_contact_alloy',(.16,.145,.115),.5,.42)
    FR4=material('FR4_matte_laminate_and_underside',(.022,.027,.025),0,.65)
    WHITE=material('pale_gray_connector_PBT',(.43,.46,.48),0,.48)
    BLUE=material('USB_3_blue_insert',(.012,.075,.23),0,.4)
    RED=material('USB_10G_red_insert',(.3,.013,.025),0,.5)
    TEX=material('photo_calibrated_component_markings',(.5,.5,.5),.05,.58,TEXTURES/(id+'_surface.jpg'))
    METAL_TEX=material('photo_calibrated_brushed_heatsink_faces',(.5,.5,.5),.28,.42,TEXTURES/(id+'_surface.jpg'))
    PCB=material('photo_calibrated_PCB_silkscreen',(.5,.5,.5),.02,.72,TEXTURES/(id+'_pcb.jpg'))
    IO_TEX=material('manufacturer_rear_IO_markings',(.5,.5,.5),.2,.5,TEXTURES/(id+'_io.jpg'))
    for m in [PCB,TEX,IO_TEX]:m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12

def pos(u,v,h):return ((h)*MM,(u-W/2)*MM,(H/2-v)*MM)
def uv(co):
    h,u,v=co[0]/MM,co[1]/MM+W/2,H/2-co[2]/MM
    l,t,r,b=S['pcbPixels'];return ((l+u/W*(r-l))/IMW,1-(t+v/H*(b-t))/IMH)
def pixel(p):
    l,t,r,b=S['pcbPixels'];return ((p[0]-l)/(r-l)*W,(p[1]-t)/(b-t)*H)
def mesh(name,verts,faces,mats,indices=None,uvfunc=uv):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for m in mats:me.materials.append(m)
    if indices:
        for f,i in zip(me.polygons,indices):f.material_index=i
    if uvfunc:
        layer=me.uv_layers.new(name='calibrated_reference_projection')
        for loop in me.loops:layer.data[loop.index].uv=uvfunc(me.vertices[loop.vertex_index].co)
    return o
def bevel(o,amount=.25,segments=2):
    mod=o.modifiers.new('machined_edge_radius','BEVEL');mod.width=amount*MM;mod.segments=segments
    mod.affect='EDGES';mod.limit_method='ANGLE'
    return o
def prism(name,poly,h0,h1,top=None,side=None,edge=0):
    n=len(poly);verts=[pos(u,v,(h0[i] if isinstance(h0,list) else h0)) for i,(u,v) in enumerate(poly)]+[pos(u,v,(h1[i] if isinstance(h1,list) else h1)) for i,(u,v) in enumerate(poly)]
    faces=[tuple(range(n)),tuple(reversed(range(n,n*2)))];indices=[1,0]
    for i in range(n):j=(i+1)%n;faces.append((i,i+n,j+n,j));indices.append(1)
    o=mesh(name,verts,faces,[top or BLACK,side or BLACK],indices)
    if edge:bevel(o,edge)
    return o
def box(name,u,v,w,d,h0,h1,top=None,side=None,edge=0):return prism(name,[(u-w/2,v-d/2),(u+w/2,v-d/2),(u+w/2,v+d/2),(u-w/2,v+d/2)],h0,h1,top,side,edge)
def photo_rect(name,rect,h0,h1,metal=False,edge=.15):
    a,b=pixel(rect[:2]),pixel(rect[2:]);return box(name,(a[0]+b[0])/2,(a[1]+b[1])/2,b[0]-a[0],b[1]-a[1],h0,h1,METAL_TEX if metal else TEX,GRAY if metal else BLACK,edge)

def cylinder(name,u,v,r,h0,h1,top=None,side=None,n=24,inner=0):
    verts=[];faces=[];ind=[]
    for z in [h0,h1]:
        for radius in ([r,inner] if inner else [r]):
            verts += [pos(u+radius*math.cos(i*math.tau/n),v+radius*math.sin(i*math.tau/n),z) for i in range(n)]
    if inner:
        for i in range(n):
            j=(i+1)%n
            faces.extend([(i,j,j+2*n,i+2*n),(n+i,n+i+2*n,n+j+2*n,n+j),(2*n+i,2*n+j,3*n+j,3*n+i),(i,n+i,n+j,j)])
            ind.extend([1,1,0,1])
    else:
        faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))];ind=[1,0]
        for i in range(n):j=(i+1)%n;faces.append((i,i+n,j+n,j));ind.append(1)
    return mesh(name,verts,faces,[top or SILVER,side or SILVER],ind)

def tube(name,points,r,mat):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r*MM;c.bevel_resolution=2;c.resolution_u=2
    sp=c.splines.new('POLY');sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*pos(*co),1)
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o

def parent(o,p):
    bpy.context.view_layer.update();world=o.matrix_world.copy();o.parent=p;o.matrix_world=world
def empty(name,u,v,h):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=pos(u,v,h);o.empty_display_size=.003;return o
def anchor(name,u,v,h,confidence='photo_calibrated_layout_height_estimated'):
    o=empty('anchor__'+name,u,v,h);o['confidence']=confidence
    ANCHORS.append({'name':name,'node':o.name,'position_m':[h*MM,(H/2-v)*MM,(W/2-u)*MM],'confidence':confidence,'coordinate_frame':'asset_local_gltf_Y_up','units':'metres'})
def pivot(name,u,v,h,axis,angle):
    o=empty(name,u,v,h);MOVING.append({'node':name,'axis_gltf':axis,'range_degrees':[0,angle],'pivot_gltf_m':[h*MM,(H/2-v)*MM,(W/2-u)*MM],'motion_type':'rotation','confidence':'hinge_axis_from_reference; travel_estimated'})
    return o

# Repeated small contacts use a single editable mesh per material, rather than thousands of draw calls.
BATCH={}
def smallbox(group,u,v,w,d,h0,h1,mat):
    verts,faces=BATCH.setdefault((group,mat.name),([],[]));i=len(verts)
    verts.extend([pos(u+du*w/2,v+dv*d/2,h) for h in [h0,h1] for du,dv in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    faces.extend([tuple(i+j for j in f) for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]])
def flush():
    for (name,m),(vs,fs) in BATCH.items():mesh(name,vs,fs,[bpy.data.materials[m]])
    BATCH.clear()

def screw(u,v,h,r=1.8,name='captive_Phillips_screw'):
    cylinder(name,u,v,r,h,h+.7,SILVER,GRAY,n=16)
    smallbox('screw_cross_recesses',u,v,r*1.2,.28,h+.7,h+.72,RUBBER)
    smallbox('screw_cross_recesses',u,v,.28,r*1.2,h+.7,h+.72,RUBBER)

def pcb():
    # Actual FR4 thickness; mounting holes cut through the textured laminate.
    outline=[(2,0),(W-2,0),(W,2),(W,H-2),(W-2,H),(2,H),(0,H-2),(0,2)]
    if ID=='mb_msi_z790p':outline=[(2,0),(W-2,0),(W,2),(W,H*.77),(W-6,H*.79),(W-6,H*.91),(W,H*.94),(W,H-2),(W-2,H),(2,H),(0,H-2),(0,2)]
    board=prism('PCB_'+ID,outline,-.8,.8,PCB,FR4)
    for i,p in enumerate(S['mounts']):
        u,v=pixel(p);cut=cylinder('temporary_mount_hole',u,v,1.65,-3,3,n=16)
        mod=board.modifiers.new('through_hole_'+str(i),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=board;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
        cylinder('plated_mount_land_'+str(i),u,v,3.4,.82,.91,TEX,SILVER,n=24,inner=1.65)
        anchor('board_screw_'+str(i),u,v,1)
    anchor('motherboard_mount',W/2,H/2,0,'documented_PCB_envelope_center')
    # Edge solder/laminate layer breaks make the board read as a thin PCB from the side.
    for v in [1.3,H-1.3]:smallbox('FR4_edge_copper_layers',W/2,v,W-4,.12,-.35,-.23,GOLD)
    for u in [1.3,W-1.3]:smallbox('FR4_edge_copper_layers',u,H/2,.12,H-4,-.35,-.23,GOLD)

def heatsinks():
    for h in S['heatsinks']:
        poly=[pixel(p) for p in h['poly']]
        levels=h['height']
        if h['name']=='VRM_IO_sculpted_shroud':levels=[42,42,23,23,27,42]
        if h['name']=='AORUS_VRM_IO_extended_heatsink':levels=[39,38,27,25,28,39]
        if ID=='mb_b550i_aorus' and h['name']=='m2_cover_0':levels=12
        # The I/O cover is a thin folded shell, not a solid cuboid blocking every rear port.
        is_shroud=h['name'] in ['VRM_IO_sculpted_shroud','AORUS_VRM_IO_extended_heatsink','VRM_left_MSI_extended']
        bottom=([x-1.5 for x in levels] if isinstance(levels,list) else levels-1.5) if is_shroud else 1
        o=prism(h['name'],poly,bottom,levels,METAL_TEX,GRAY,.35)
        if is_shroud:
            us=[p[0] for p in poly];vs=[p[1] for p in poly]
            inner=max(us)-4
            box('VRM_extrusion_core_below_IO_cover',inner,(min(vs)+max(vs))/2,8,(max(vs)-min(vs))*.70,1,21,GRAY,GRAY,.35)
            cap_min=min(levels) if isinstance(levels,list) else levels
            for q in [.06,.94]:box('IO_cover_connected_support',max(17,min(us)+28),min(vs)+(max(vs)-min(vs))*q,3,3,1,cap_min-2,GRAY,GRAY,.2)
        o['reference_geometry']='outline traced from manufacturer front view; height estimated from angled views'
        if h['name'].startswith('m2_cover'):
            # Independent removable cover with real underside thermal pad and screw heads.
            us=[p[0] for p in poly];vs=[p[1] for p in poly];a,b=min(us),max(us);c,d=min(vs),max(vs)
            pad=box(h['name']+'_thermal_pad',(a+b)/2,(c+d)/2,(b-a)*.72,(d-c)*.55,1.1,1.8,BLACK,BLACK);parent(pad,o)
            for u in [a+5,b-5]:
                before=set(bpy.data.objects);screw(u,(c+d)/2,h['height'],1.65)
                for child in set(bpy.data.objects)-before:parent(child,o)
        # Exposed fin core along the inner edge of each VRM extrusion.
        if 'VRM' in h['name']:
            us=[p[0] for p in poly];vs=[p[1] for p in poly]
            if max(vs)-min(vs)>max(us)-min(us):
                x=max(us)-1
                c,d=min(vs),max(vs)
                if ID=='mb_asus_b650a':c,d=pixel((1110,429))[1],pixel((1110,907))[1]
                for u in range(int(x),int(x+7),2):box('VRM_separate_cooling_fin',u,(c+d)/2,.65,(d-c)*.88,1,h['height']-2,GRAY,GRAY,.1)
            else:
                y=max(vs)-4
                for v in range(int(y-5),int(y+4),2):box('top_VRM_extruded_fin',(max(us)+min(us))/2,v,(max(us)-min(us))*.84,.7,1,h['height']-3,GRAY,GRAY,.1)
    if ID=='mb_msi_z790p':
        photo_rect('MSI_top_VRM_raised_diagonal_cap',[423,57,599,131],27,33,True,.45)
        for px in range(371,406,6):photo_rect('MSI_VRM_inner_vertical_fin',[px,153,px+2,365],1,29,True,.06)
        # Machined diagonal grooves are cut into the extrusion, not printed stripes alone.
        ob=bpy.data.objects.get('VRM_left_MSI_extended')
        for j in range(5):groove(ob,(254,124+j*20),(364,201+j*20),.85,32)
    if ID=='mb_asus_b650a':
        # A height-varying folded shell must retain its continuous top surface.
        # The diagonal marks on this thin cover are in its calibrated surface map;
        # boolean grooves are restricted to the solid, planar top VRM extrusion.
        ob=bpy.data.objects.get('top_VRM_aluminium')
        for a,b in [((1025,216),(1168,367)),((1295,208),(1458,368))]:groove(ob,a,b,1,27)
    if ID=='mb_b550i_aorus':
        ob=bpy.data.objects.get('m2_cover_0')
        facet=prism('AORUS_M2_brushed_aluminium_raised_facet',[pixel(p) for p in [(289,668),(645,668),(687,697),(323,804),(264,777)]],12,16,METAL_TEX,GRAY,.25);parent(facet,ob)
        # Product-specific heatpipe linking VRM and M.2/chipset cooling stack.
        points=[(*pixel(p),5) for p in [(250,206),(218,214),(206,245),(206,608),(214,645),(245,669),(301,675)]]
        tube('AORUS_VRM_to_chipset_heatpipe',points,2,GRAY)
        for p,h in [([275,814],16),([628,814],16)]:u,v=pixel(p);screw(u,v,h,1.5)
    if ID=='mb_gigabyte_b550m':
        for py in [616,627,639,690,704,718]:
            a,b=pixel((610,py)),pixel((712,py+3));box('B550_passive_heatsink_rib',(a[0]+b[0])/2,(a[1]+b[1])/2,b[0]-a[0],b[1]-a[1],15,16,METAL_TEX,GRAY,.12)

def groove(ob,a,b,width,h):
    u,v=pixel(a);x,y=pixel(b);du,dv=x-u,y-v;length=math.hypot(du,dv);nx,ny=-dv/length*width/2,du/length*width/2
    cutter=prism('temporary_milled_groove',[(u+nx,v+ny),(x+nx,y+ny),(x-nx,y-ny),(u-nx,v-ny)],h-1.6,h+1,GRAY,GRAY)
    mod=ob.modifiers.new('milled_diagonal_channel','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)

def rectangular_ring(name,u,v,w,d,rim,h0,h1,mat,side=None):
    outer=[(u-w/2,v-d/2),(u+w/2,v-d/2),(u+w/2,v+d/2),(u-w/2,v+d/2)]
    ru,rv=rim if isinstance(rim,tuple) else (rim,rim)
    inner=[(u-w/2+ru,v-d/2+rv),(u+w/2-ru,v-d/2+rv),(u+w/2-ru,v+d/2-rv),(u-w/2+ru,v+d/2-rv)]
    vs=[pos(*p,h) for h in [h0,h1] for ring in [outer,inner] for p in ring];fs=[];ix=[]
    for i in range(4):
        j=(i+1)%4;fs.extend([(8+i,12+i,12+j,8+j),(i,j,4+j,4+i),(i,8+i,8+j,j),(4+i,4+j,12+j,12+i)]);ix.extend([0,1,1,1])
    return mesh(name,vs,fs,[mat,side or mat],ix)

def socket():
    a,b=pixel(S['socket'][:2]),pixel(S['socket'][2:]);cu,cv=pixel(S['cpuCenter']);w,d=b[0]-a[0],b[1]-a[1]
    typ=S['socketType'];base=photo_rect(typ+'_socket_PBT_base',S['socket'],.8,2.4,False,.2)
    rectangular_ring(typ+'_socket_PBT_rim',cu,cv,w,d,3.1,2.4,4.6,TEX,BLACK)
    if typ=='AM4':
        # Hole-field texture belongs to recessed socket geometry, never to the PCB.
        box('AM4_recessed_PGA_perforation_field',cu,cv,41.5,41.5,3.1,4.35,TEX,BLACK)
        lever_u=a[0]-1.5
        pv=pivot('cpu_retention_lever_pivot',lever_u,b[1],4.7,'Z',-70)
        rod=tube('AM4_cam_locking_lever',[(lever_u,b[1],4.7),(lever_u,a[1]+3,4.7),(lever_u-2,a[1]-1,5.4),(lever_u-4,a[1]-1,5.4)],.65,SILVER);parent(rod,pv)
        for i,rect in enumerate(S['brackets']):
            u0,v0=pixel(rect[:2]);u1,v1=pixel(rect[2:]);x=(u0+u1)/2;y=(v0+v1)/2
            # AM4 hooked retention bracket moulding with elevated central lug.
            photo_rect('AM4_cooler_retention_bracket_'+str(i),rect,.8,6.2,False,.8)
            box('AM4_cooler_hook_'+str(i),x,y,8.5,(v1-v0)*.58,6.1,10,TEX,BLACK,.35)
            for j,u in enumerate([u0+4.5,u1-4.5]):screw(u,y,6.2,2.8);anchor('cooler_mount_'+str(i*2+j),u,y,6.2)
    else:
        # Real open ring of the independent ILM load plate, and visible LGA field below it.
        fieldw,fieldd=(40,40) if typ=='AM5' else (35,43)
        box(typ+'_LGA_contact_recess',cu,cv,fieldw,fieldd,3.2,3.5,RUBBER,RUBBER)
        for y in range(40):
            for x in range(40):
                u=cu-fieldw*.46+x*fieldw*.92/39;v=cv-fieldd*.46+y*fieldd*.92/39
                if abs(u-cu)<3 and abs(v-cv)<4:continue
                smallbox('LGA_spring_contact_tips',u,v,.14,.28,3.5,3.72,CONTACT)
        pv=pivot('cpu_load_plate_pivot',cu,a[1],4.8,'Z',100)
        ring=rectangular_ring(typ+'_independent_open_load_plate',cu,cv,w-1,d-1,((w-fieldw-2)/2,(d-fieldd-2)/2),4.5,5.8,METAL_TEX,SILVER);bevel(ring,.25);parent(ring,pv)
        for u,v in [(a[0]+2.4,a[1]+2.6),(b[0]-2.4,a[1]+2.6),(a[0]+2.4,b[1]-2.6),(b[0]-2.4,b[1]-2.6)]:screw(u,v,4.8,2.1)
        lp=pivot('cpu_retention_lever_pivot',b[0]+1,b[1],4.8,'Z',-80)
        rod=tube(typ+'_formed_steel_locking_lever',[(b[0]+1,b[1],4.8),(b[0]+1,a[1]+7,4.8),(b[0]+4,a[1]+3,6),(b[0]+6,a[1]+6,6)],.8,SILVER);parent(rod,lp)
        if S.get('socketCover'):
            cap=box('cpu_transport_cover',cu,cv,fieldw+2,fieldd+5,5.8,7.2,TEX,BLACK,.5);parent(cap,pv)
        pitch=54 if typ=='AM5' else 78
        for i,(du,dv) in enumerate([(-pitch/2,-(45 if typ=='AM5' else 39)),(pitch/2,-(45 if typ=='AM5' else 39)),(-pitch/2,(45 if typ=='AM5' else 39)),(pitch/2,(45 if typ=='AM5' else 39))]):
            anchor('cooler_mount_'+str(i),cu+du,cv+dv,1)
        if typ=='AM5':
            for i,rect in enumerate(S.get('brackets',[])):
                photo_rect('AM5_retention_bracket_'+str(i),rect,.8,6.2,False,.55)
                u0,v0=pixel(rect[:2]);u1,v1=pixel(rect[2:])
                for u in [u0+4.5,u1-4.5]:screw(u,(v0+v1)/2,6.2,2.3)
    anchor('cpu_install',cu,cv,4.7)
    anchor('cooler_contact',cu,cv,8)
    # Real structural socket support visible on the reverse, never a mirrored front photo.
    back=rectangular_ring('socket_underside_support_backplate',cu,cv,w+13,d+13,5,-3,-1.1,GRAY,GRAY)
    for du in [-w/2,w/2]:
        for dv in [-d/2,d/2]:cylinder('backplate_screw_boss',cu+du,cv+dv,2,-3.4,-.8,GRAY,GRAY,n=16)

def dimms():
    v0=pixel((S['dimms'][0],S['dimmEnds'][0]))[1];v1=pixel((S['dimms'][0],S['dimmEnds'][1]))[1]
    key=pixel((S['dimms'][0],S['dimmKey']))[1]
    names=['A1','B1'] if len(S['dimms'])==2 else ['A1','A2','B1','B2']
    for px,label in zip(S['dimms'],names):
        u=pixel((px,0))[0]
        box('DDR_socket_'+label+'_floor',u,(v0+v1)/2,5.7,v1-v0,1,2.1,RUBBER,RUBBER)
        for side in [-1,1]:
            box('DDR_socket_'+label+'_long_rail',u+side*2.2,(v0+v1)/2,1.2,v1-v0,1,7.4,TEX,BLACK,.12)
            for i in range(144):
                v=v0+4+(v1-v0-8)*i/143
                if abs(v-key)<.9:continue
                smallbox('DDR_gold_spring_contacts',u+side*1.2,v,.12,.28,3.1,5.3,GOLD)
        box('DDR_'+label+'_off_centre_key',u,key,3,1.15,2,7.6,BLACK,BLACK)
        for i,v in enumerate([v0,v1]):
            latchMat=WHITE if ID=='mb_gigabyte_b550m' else BLACK
            name='dimm_'+label+'_latch_'+('upper' if i==0 else 'lower')
            pv=pivot(name,u,v,3.8,'Z',-28 if i==0 else 28)
            handle=box(name+'_moulded_grip',u,v,7,5,3,10.4,latchMat,latchMat,.6);parent(handle,pv)
            jaw=box(name+'_hook',u,v+(1.9 if i==0 else -1.9),3,2,7,10.8,latchMat,latchMat,.2);parent(jaw,pv)
        anchor('ram_'+label,u,(v0+v1)/2,6.8)
        # Solder joints align to these connector contacts on the actual reverse face.
        for side in [-1,1]:
            for i in range(48):smallbox('DIMM_underside_solder',u+side*1.5,v0+3+i*(v1-v0-6)/47,.55,.65,-1.15,-.81,SILVER)

def pci_slot(start,y,end,steel,index,short=False):
    u0,v=pixel((start,y));u1,_=pixel((end,y));w=u1-u0;mid=(u0+u1)/2
    box('PCIe_'+str(index)+'_open_cavity',mid,v,w,7.4,1,2.2,RUBBER,RUBBER)
    for sign in [-1,1]:
        box('PCIe_'+str(index)+'_housing_wall',mid,v+sign*2.8,w,1.3,1,9.3,BLACK,BLACK,.1)
        if steel:box('PCIe_'+str(index)+'_stainless_armour',mid,v+sign*3.7,w,.45,1,9.7,SILVER,SILVER,.1)
        for j in range(18 if short else 82):
            u=u0+1.8+(w-3.6)*j/(17 if short else 81)
            smallbox('PCIe_gold_contact_fingers',u,v+sign*1.8,.22,.18,3,5.5,GOLD)
    box('PCIe_'+str(index)+'_key_bridge',u0+13,v,1.2,5,2,9.5,BLACK,BLACK)
    for u in [u0,u1]:box('PCIe_'+str(index)+'_end_wall',u,v,1.1,6,1,9.6,SILVER if steel else BLACK,BLACK,.1)
    if not short:
        pv=pivot('pcie_'+str(index)+'_retention_latch',u1+3,v,4,'Y',30)
        latch=box('PCIe_'+str(index)+'_release_paddle',u1+5,v,9,10,2,9.6,BLACK,BLACK,.7);parent(latch,pv)
    if index==0:anchor('gpu_install',u0+14,v,7)
    for i in range(40 if not short else 10):smallbox('PCIe_underside_solder',u0+(i+.5)*w/(40 if not short else 10),v,.7,.8,-1.2,-.81,SILVER)
def pcie():
    for i,(x,y,e,armour) in enumerate(S['pcie']):pci_slot(x,y,e,armour,i)
    for i,(x,y,e) in enumerate(S['pcieX1']):pci_slot(x,y,e,False,i+3,True)

def socket_power(name,u,v,columns,rows=2,axis='v',pitch=4.2):
    w=(rows if axis=='v' else columns)*pitch+1.5;d=(columns if axis=='v' else rows)*pitch+1.5
    # Socket has individual square cavities, no filled block or floating pins.
    box(name+'_base',u,v,w,d,1,2,BLACK,BLACK,.2)
    for col in range(columns):
        for row in range(rows):
            du=(row-(rows-1)/2)*pitch if axis=='v' else (col-(columns-1)/2)*pitch
            dv=(col-(columns-1)/2)*pitch if axis=='v' else (row-(rows-1)/2)*pitch
            o=rectangular_ring(name+'_keyed_cavity',u+du,v+dv,pitch,pitch,.7,2,11,BLACK,BLACK)
            smallbox('power_socket_contacts',u+du,v+dv,.65,.65,2,6,GOLD)
    box(name+'_locking_tab',u-w/2-.8,v,1.6,min(9,d*.4),6,12,BLACK,BLACK,.2)

def connectors():
    u,v=pixel(S['atx']);socket_power('ATX_24_pin',u,v,12);anchor('atx_power',u,v,11)
    for i,(x,y,pins) in enumerate(S['eps']):
        u,v=pixel((x,y));socket_power('EPS_'+str(pins)+'_pin_'+str(i),u,v,pins//2,axis='u');anchor('eps_power' if i==0 else 'eps_power_'+str(i),u,v,11)
    for i,(x,y,cols,rows) in enumerate(S['headers']):
        u,v=pixel((x,y));w=cols*2.54+1;d=rows*2.54+1
        box('header_'+str(i)+'_moulded_base',u,v,w,d,1,2.3,BLACK,BLACK,.12)
        if cols==10:
            rectangular_ring('USB19_header_shroud',u,v,w+1,d+1,.8,2.3,8,BLACK,BLACK)
        for col in range(cols):
            for row in range(rows):
                if col==cols-1 and row==rows-1 and rows==2:continue
                smallbox('header_square_gold_pins',u+(col-(cols-1)/2)*2.54,v+(row-(rows-1)/2)*2.54,.55,.55,2.3,7.8,GOLD)
        if i<3:anchor('fan_header_'+str(i),u,v,7.8)
    u,v=pixel(S['frontPanel']);anchor('front_panel',u,v,7.8)
    for i,(x,y) in enumerate(S['sata']):
        u,v=pixel((x,y));box('SATA6G_'+str(i)+'_base',u,v,9,14,1,3,BLACK,BLACK,.25)
        rectangular_ring('SATA6G_'+str(i)+'_receptacle',u,v,9,14,1,3,10,BLACK,BLACK)
        box('SATA6G_'+str(i)+'_L_key',u-2,v+3,3,1.6,3,8.5,BLACK,BLACK)
        for j in range(7):smallbox('SATA_7_contacts',u-1+j*.75,v-3,.3,1,3,5,GOLD)

def m2():
    for i,(x,y,sx,sy) in enumerate(S['m2']):
        u,v=pixel((x,y));su,sv=pixel((sx,sy));back=ID=='mb_b550i_aorus' and i==1
        h0,h1=(-4,-1) if back else (1,4)
        box('M2_'+str(i)+'_Key_M_socket',u,v,4.5,22,h0,h1,BLACK,BLACK,.15)
        for j in range(35):smallbox('M2_'+str(i)+'_contact_array',u-1,v-9.7+j*.55,2,.19,h0,h1,GOLD)
        cylinder('M2_'+str(i)+'_2280_standoff',su,sv,2,h0,h1,SILVER,SILVER,n=20,inner=.9)
        anchor('m2_install_'+str(i),u,v,(-3 if back else 3))
        anchor('m2_screw_'+str(i),su,sv,(-3 if back else 3))
        if not back:
            for t in [.5,.75]:cylinder('M2_additional_length_standoff',u+(su-u)*t,v,1.9,1,2,SILVER,SILVER,n=16,inner=.8)

def components():
    for x,y,w,d,dy,dx,n in S['vrmChokes']:
        for i in range(n):
            px,py=x+dx*i,y+dy*i
            photo_rect('VRM_inductor_'+str(i),[px-w/2,py-d/2,px+w/2,py+d/2],.8,5.5,False,.25)
    for x,y,r,h,dy,dx,n in S['caps']:
        for i in range(n):
            u,v=pixel((x+dx*i,y+dy*i));radius=r/(S['pcbPixels'][2]-S['pcbPixels'][0])*W
            cylinder('solid_polymer_capacitor',u,v,radius,1,h,TEX,GRAY,n=20)
    for x,y,r in S['audioCaps']:
        u,v=pixel((x,y));radius=r/(S['pcbPixels'][2]-S['pcbPixels'][0])*W
        cylinder('audio_electrolytic_gold_can',u,v,radius,1,10,TEX,GOLD,n=20)
    for i,(x,y,w,d) in enumerate(S['chips']):photo_rect('controller_IC_'+str(i),[x-w/2,y-d/2,x+w/2,y+d/2],.9,2,False,.08)
    if S.get('battery'):
        x,y,r=S['battery'];u,v=pixel((x,y));radius=r/(S['pcbPixels'][2]-S['pcbPixels'][0])*W
        cylinder('CR2032_battery_holder',u,v,radius+1,1,3,BLACK,BLACK,n=40)
        cylinder('CR2032_lithium_coin_cell',u,v,radius,3,5.5,TEX,SILVER,n=40)
        box('CR2032_retaining_spring',u+radius-.5,v,2,4,3.8,6,SILVER,SILVER,.15)

# I/O face coordinates, calibrated in a common 1000 x 300 image space.
IO_PORTS={
 'mb_asus_b650a':[(82,133,185,166,'DP'),(88,226,179,262,'HDMI'),(241,172,322,208,'USB_RED'),(241,224,322,261,'USB_RED'),(445,67,528,105,'USB'),(445,120,528,157,'USB'),(445,173,528,210,'USB'),(445,225,528,262,'USB'),(579,87,667,150,'LAN'),(585,171,664,209,'USB_RED'),(594,230,652,260,'USB_C'),(795,230,853,260,'USB_C'),(733,70,733,70,'WIFI'),(733,210,733,210,'WIFI'),(825,85,825,85,'AUDIO'),(898,85,898,85,'AUDIO'),(825,155,825,155,'AUDIO'),(898,155,898,155,'AUDIO'),(898,225,898,225,'AUDIO')],
 'mb_msi_z790p':[(146,104,146,104,'PS2'),(102,172,180,211,'USB'),(102,235,180,280,'USB'),(239,144,355,184,'DP'),(248,248,347,280,'HDMI'),(413,36,496,74,'USB'),(413,107,496,145,'USB'),(413,181,496,214,'USB_BLUE'),(413,250,496,279,'USB_BLUE'),(556,59,652,144,'LAN'),(558,170,644,214,'USB_RED'),(565,246,638,278,'USB_C'),(735,88,735,88,'WIFI'),(735,226,735,226,'WIFI'),(854,58,854,58,'AUDIO'),(939,58,939,58,'AUDIO'),(854,146,854,146,'AUDIO'),(939,146,939,146,'AUDIO'),(854,239,854,239,'AUDIO'),(939,239,939,239,'AUDIO')],
 'mb_gigabyte_b550m':[(0,49,94,89,'USB'),(0,118,94,153,'USB'),(49,223,49,223,'PS2'),(163,214,362,260,'DVI'),(423,61,507,102,'USB_BLUE'),(423,128,507,170,'USB_BLUE'),(418,238,507,267,'HDMI'),(650,55,745,136,'LAN'),(653,171,743,209,'USB'),(653,235,743,275,'USB'),(799,166,881,206,'USB_BLUE'),(799,239,881,278,'USB_BLUE'),(962,52,962,52,'AUDIO'),(962,145,962,145,'AUDIO'),(962,237,962,237,'AUDIO')],
 'mb_b550i_aorus':[(195,154,294,187,'DP'),(197,228,289,258,'HDMI'),(339,91,416,121,'USB_BLUE'),(339,144,416,174,'USB_BLUE'),(339,227,416,258,'HDMI'),(485,177,558,207,'USB_BLUE'),(485,226,558,257,'USB_BLUE'),(703,166,773,199,'USB_RED'),(711,234,762,255,'USB_C'),(699,80,770,146,'LAN'),(841,88,841,88,'WIFI'),(841,155,841,155,'WIFI'),(933,82,933,82,'AUDIO'),(933,151,933,151,'AUDIO'),(933,223,933,223,'AUDIO')]
}
def io_uv(co):
    h=co[0]/MM;v=H/2-co[2]/MM
    return ((v-S['ioStartMm'])/158.75,(h-.8)/44.45)
def io_mesh_rect(name,a,b,c,d,depth,mat):
    vs=[pos(depth,S['ioStartMm']+x/1000*158.75,.8+(300-y)/300*44.45) for x,y in [(a,b),(a,d),(c,d),(c,b)]]
    return mesh(name,vs,[(0,1,2,3)],[mat],uvfunc=io_uv)
def shaped_port_shell(name,va,vc,hd,hb,front,kind):
    v,h=(va+vc)/2,(hd+hb)/2;w,d=vc-va,hb-hd
    if kind=='USB_C':
        radius=d/2;pts=[]
        for center,start in [(vc-radius,-math.pi/2),(va+radius,math.pi/2)]:
            pts.extend([(center+radius*math.cos(start+j*math.pi/8),h+radius*math.sin(start+j*math.pi/8)) for j in range(9)])
    elif kind in ['HDMI','DVI']:
        cut=min(1.7,d*.27);pts=[(va,hd+cut),(va+cut,hd),(vc-cut,hd),(vc,hd+cut),(vc,hb),(va,hb)]
    else:
        cut=min(2,d*.35);pts=[(va,hd),(vc-cut,hd),(vc,hd+cut),(vc,hb),(va,hb)]
    n=len(pts);vs=[]
    for u,factor in [(front,1),(front,.87),(11,1),(11,.87)]:
        vs.extend([pos(u,v+(x-v)*factor,h+(y-h)*factor) for x,y in pts])
    fs=[];ix=[]
    for i in range(n):
        j=(i+1)%n;fs.extend([(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),(i,n+i,n+j,j)]);ix.extend([0,0,1])
    return mesh(name+'_keyed_stamped_shell',vs,fs,[SILVER,IO_TEX],ix,uvfunc=io_uv)
def rear_io():
    ports=IO_PORTS[ID];holes=[]
    face={'mb_asus_b650a':-16.5,'mb_msi_z790p':-6,'mb_gigabyte_b550m':-10.5,'mb_b550i_aorus':-4.5}[ID]
    for a,b,c,d,kind in ports:
        holes.append((a-17,b-17,a+17,b+17) if kind in ['AUDIO','WIFI','PS2'] else (a,b,c,d))
    if S['integratedShield']:
        # Partition shield around the real port apertures, so the black holes are not painted on a solid wall.
        xs=sorted(set([0,1000]+[max(0,min(1000,x)) for p in holes for x in [p[0],p[2]]]))
        ys=sorted(set([0,300]+[max(0,min(300,y)) for p in holes for y in [p[1],p[3]]]))
        vs=[];fs=[]
        for x0,x1 in zip(xs,xs[1:]):
            for y0,y1 in zip(ys,ys[1:]):
                if any(a<=(x0+x1)/2<=c and b<=(y0+y1)/2<=d for a,b,c,d in holes):continue
                i=len(vs);vs.extend([pos(face,S['ioStartMm']+x/1000*158.75,.8+(300-y)/300*44.45) for x,y in [(x0,y0),(x0,y1),(x1,y1),(x1,y0)]]);fs.append((i,i+1,i+2,i+3))
        shield=mesh('integrated_IO_shield_with_real_apertures',vs,fs,[IO_TEX],uvfunc=io_uv)
        sol=shield.modifiers.new('stamped_shield_thickness','SOLIDIFY');sol.thickness=.00045
    for index,(a,b,c,d,kind) in enumerate(ports):
        name='rear_IO_'+str(index)+'_'+kind
        va=S['ioStartMm']+a/1000*158.75;vc=S['ioStartMm']+c/1000*158.75
        hb=.8+(300-b)/300*44.45;hd=.8+(300-d)/300*44.45
        if kind in ['AUDIO','WIFI','PS2']:
            v=va;h=hb;r=2.5 if kind=='AUDIO' else 3 if kind=='WIFI' else 5
            # Tubes normal to the rear I/O plane: +u is into the PCB, -u faces the cable.
            n=24;vs=[];fs=[]
            for u,radius in [(face-.4,r),(face-.4,r*.63),(10,r),(10,r*.63)]:
                vs.extend([pos(u,v+radius*math.cos(i*math.tau/n),h+radius*math.sin(i*math.tau/n)) for i in range(n)])
            ix=[]
            for i in range(n):
                j=(i+1)%n;fs.extend([(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),(i,n+i,n+j,j)]);ix.extend([0,0,1])
            mesh(name+'_hollow_barrel',vs,fs,[GOLD if kind=='WIFI' else SILVER,IO_TEX],ix,uvfunc=io_uv)
            if S['integratedShield']:
                # Fill the square partition corners right up to the round jack aperture.
                ring=[];faces=[];rx=17*158.75/1000;ry=17*44.45/300
                for i in range(n):
                    co,si=math.cos(i*math.tau/n),math.sin(i*math.tau/n);k=1/max(abs(co)/rx,abs(si)/ry)
                    ring.extend([pos(face-.05,v+co*k,h+si*k),pos(face-.05,v+co*r,h+si*r)])
                for i in range(n):j=(i+1)%n;faces.append((2*i,2*j,2*j+1,2*i+1))
                mesh(name+'_shield_round_aperture_surround',ring,faces,[IO_TEX],uvfunc=io_uv)
            # Thin solder legs support the elevated jack without filling the ports stacked below it.
            for vv in [v-r-1,v+r+1]:box(name+'_PCB_solder_leg',9,vv,2,.7,.8,max(2,h-1),SILVER,SILVER,.08)
            if kind=='WIFI':
                for q in range(4):
                    # Thread collars on the external SMA barrels.
                    u=face-1-q*.65;mesh(name+'_SMA_thread', [pos(u,v+3.1*math.cos(i*math.tau/n),h+3.1*math.sin(i*math.tau/n)) for i in range(n)]+[pos(u-.23,v+3.1*math.cos(i*math.tau/n),h+3.1*math.sin(i*math.tau/n)) for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],[GOLD])
            continue
        v=(va+vc)/2;h=(hb+hd)/2;vw=vc-va;hh=hb-hd
        # Stamped metal shell walls, deeply recessed insert and a connected PCB back/support.
        box(name+'_back',11,v,1,vw+1,hd-.45,hb+.45,SILVER,SILVER)
        if kind in ['HDMI','DP','DVI','USB_C']:shaped_port_shell(name,va,vc,hd,hb,face-.2,kind)
        else:
            for hv in [hd-.25,hb+.25]:box(name+'_horizontal_shell',(11+face)/2,v,11-face,vw+1,hv-.25,hv+.25,SILVER,SILVER)
            for vv in [va-.25,vc+.25]:box(name+'_vertical_shell',(11+face)/2,vv,11-face,.5,hd,hb,SILVER,SILVER)
        box(name+'_PCB_support',9,v,10,vw+1,.8,max(1,hd),BLACK,BLACK)
        # Photograph on just the thin stamped rim: the aperture remains open in depth.
        for x0,y0,x1,y1 in [(a-3,b-3,c+3,b),(a-3,d,c+3,d+3),(a-3,b,a,d),(c,b,c+3,d)]:io_mesh_rect(name+'_front_rim',x0,y0,x1,y1,face-.2,IO_TEX)
        if 'USB' in kind:
            ins=BLUE if 'BLUE' in kind else RED if 'RED' in kind else BLACK
            box(name+'_USB_tongue',.5,v,9,vw*.8,hd+hh*.32,hd+hh*.47,ins,ins,.15)
            for j in range(9 if 'BLUE' in kind else 4):smallbox('rear_USB_contacts',-.5,va+1.4+j*(max(1,vw-2.8))/(8 if 'BLUE' in kind else 3),4,.22,hd+hh*.48,hd+hh*.52,GOLD)
        elif kind=='LAN':
            for j in range(8):smallbox('RJ45_8_spring_contacts',5,va+1+j*(vw-2)/7,5,.28,hd+.8,hd+1.15,GOLD)
        else:
            # Keyed inner tongue for video connectors, and two pin rows for DVI.
            box(name+'_insulating_tongue',3,v,9,vw*.83,h-.65,h+.65,WHITE if kind=='DVI' else BLACK,BLACK,.2)
            for j in range(12 if kind=='DVI' else 10):smallbox('display_connector_contacts',1,va+1.5+j*(vw-3)/(11 if kind=='DVI' else 9),4,.22,h+.65,h+.85,GOLD)

def underside():
    # No manufacturer underside photo available: structural detail is explicitly approximate.
    if ID=='mb_b550i_aorus':
        plate=prism('AORUS_aluminium_thermal_baseplate_estimated',[(6,11),(55,11),(55,122),(129,122),(129,156),(6,156)],-4.2,-2.5,GRAY,GRAY,.6)
    for p in S['mounts']:
        u,v=pixel(p);cylinder('underside_ground_land',u,v,3.5,-.92,-.81,SILVER,SILVER,n=24,inner=1.65)

def finish():
    flush()
    for o in list(bpy.context.scene.objects):
        if o.type=='CURVE':
            bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
    for image in bpy.data.images:
        if image.source=='FILE':image.pack()
    bpy.context.scene['asset_id']=ID;bpy.context.scene['revision']='web_r002'
    bpy.context.scene['accuracy']='Photograph-calibrated visual reconstruction; PCB envelope documented; component heights and unseen reverse detail estimated. Not manufacturer CAD.'
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    blend=ROOT/'assets-src/blender'/f'{ID}_web_r002.blend';glb=ROOT/'assets-src/exports'/f'{ID}_web_r002.glb'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),check_existing=False)
    # Export batches static surfaces by material. Keep each moving subtree and M.2 cover independently addressable.
    buckets={};protected={p['node'] for p in MOVING}
    for ob in list(bpy.context.scene.objects):
        if ob.type!='MESH':continue
        chain=[ob];p=ob.parent
        while p:chain.append(p);p=p.parent
        if any(n.name in protected or n.name.startswith('m2_cover') or n.name=='cpu_transport_cover' for n in chain):continue
        key=tuple(m.name if m else '' for m in ob.data.materials)
        # Apply bevels before joining; otherwise only the active object's modifier survives join.
        bpy.context.view_layer.objects.active=ob
        for mod in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
        buckets.setdefault(key,[]).append(ob)
    for key,group in buckets.items():
        if len(group)<2:continue
        bpy.ops.object.select_all(action='DESELECT')
        for ob in group:ob.select_set(True)
        bpy.context.view_layer.objects.active=group[0];bpy.ops.object.join();bpy.context.object.name='static_'+key[0]
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_extras=True,export_image_format='JPEG',export_jpeg_quality=96)
    # Bounds are computed after evaluated modifiers, before glTF Y-up conversion.
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    pts=[o.matrix_world@Vector(c) for ob in bpy.context.scene.objects if ob.type=='MESH' for o in [ob.evaluated_get(dg)] for c in o.bound_box]
    lo=[min(v[i] for v in pts) for i in range(3)];hi=[max(v[i] for v in pts) for i in range(3)]
    dims=[(hi[0]-lo[0])*1000,(hi[2]-lo[2])*1000,(hi[1]-lo[1])*1000]
    old=next(a for a in MANIFEST['assets'] if a['id']==ID);data=glb.read_bytes()
    import struct
    gltf=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]].decode())
    entry={**old,'name':S['name'],'url':f'/assets/models/web/{ID}_web_r002.glb','source':str(glb),'blend':str(blend),'sha256':hashlib.sha256(data).hexdigest(),'blendSha256':hashlib.sha256(blend.read_bytes()).hexdigest(),'bytes':len(data),'dimensionsMm':dims,'pcbDimensionsMm':[1.6,H,W],'anchors':ANCHORS.copy(),'movingParts':MOVING.copy(),'nodes':[{'index':i,'name':n.get('name',str(i)),'children':n.get('children',[])} for i,n in enumerate(gltf.get('nodes',[]))],'animations':[],'textures':len(gltf.get('images',[])),'revision':'web_r002','frame':'glTF metres; +X component-facing normal, +Y PCB top, +Z rear I/O edge; origin at PCB centre.','status':'PHOTO_CALIBRATED_VISUAL_REPLICA_REVIEW_REQUIRED','warnings':['PCB outline uses documented dimensions. Visible feature positions traced from official photographs; undocumented heights, fine connector internals and unseen underside remain estimates.','Photographic markings retain manufacturer ownership. Public redistribution rights have not been established.'],'corrections':['Rebuilt distinct PCB/component layouts from official front and oblique photographs.','Embedded calibrated PCB, component and rear I/O surface maps.','Separate sculpted heatsinks/M.2 covers, socket mechanism, keyed open DIMM/PCIe/power connectors, contacts, latches, mounting holes and supported rear ports.','Retained installation anchor names with revised local positions; hinge pivots are separate nodes.'],'fidelity':{'classification':'photo_calibrated_visual_reconstruction','manufacturerCAD':False,'envelopeSource':'official specification/manual','layoutSource':'assets-src/references/motherboards/layouts.json','componentHeights':'estimated_from_angled_views','underside':'structural_estimate_without_orthographic_reference','referenceProvenance':'assets-src/references/motherboards/reference-provenance.json'}}
    REPORT.append(entry);print('MOTHERBOARD_OK',ID,len(data),dims,'anchors',len(ANCHORS),'moving',len(MOVING),flush=True)

selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(LAYOUTS)
for ID in selected:
    S=LAYOUTS[ID];W,H=S['sizeMm'];ANCHORS=[];MOVING=[];BATCH.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True);materials(ID)
    im=bpy.data.images.load(str(TEXTURES/(ID+'_surface.jpg')),check_existing=True);IMW,IMH=im.size
    pcb();heatsinks();socket();dimms();pcie();connectors();m2();components();rear_io();underside();finish()
report_path=ROOT/'assets-src/reports/motherboard-r002-build.json'
if len(selected)!=len(LAYOUTS) and report_path.exists():
    previous=json.loads(report_path.read_text(encoding='utf-8'));replacements={a['id']:a for a in REPORT}
    REPORT=[replacements.get(a['id'],a) for a in previous]
report_path.write_text(json.dumps(REPORT,indent=2)+'\n',encoding='utf-8')
