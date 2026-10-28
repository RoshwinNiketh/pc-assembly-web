"""Graphics candidates: remove solid obstructions and duplicate power blocks.

This is a structural improvement pass, not certification of product likeness.
An exact-product third-party 4090 model is logged separately; its official
download requires user login and was not extracted from the embedded viewer.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def bounds(ob):
    bpy.context.view_layer.update();pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)])*1000,Vector([max(p[i] for p in pts) for i in range(3)])*1000

def fe():
    frame=bpy.data.objects['FE_frame'];lo,hi=bounds(frame)
    # Open side faces to expose the heat-exchanger, retaining end/edge returns.
    cut(frame,box('temporary_frame_interior',((lo.x+hi.x)/2,(lo.y+hi.y)/2,(lo.z+hi.z)/2),(hi.x-lo.x-10,hi.y-lo.y-10,hi.z-lo.z+4),None))
    cut(frame,box('temporary_exposed_fin_side',((lo.x+hi.x)/2,(lo.y+hi.y)/2,(lo.z+hi.z)/2),(hi.x-lo.x+4,hi.y-lo.y-38,hi.z-lo.z-7),None))
    remove('GPU_heatsink_fin')
    small='4070' in ID;front=-19 if small else -10;rear=115 if small else 166;r=46 if small else 55
    for j in range(int((hi.y-lo.y-14)/1.7)):
        y=lo.y+7+j*1.7;zl=lo.z+3.5;zh=hi.z-3.5
        if abs(y-front)<r:zh=min(zh,7.0)
        if abs(y-rear)<r:zl=max(zl,lo.z+12.5)
        if zh<=zl:continue
        box('FE_exposed_aluminium_fin',( (lo.x+hi.x)/2,y,(zl+zh)/2),(hi.x-lo.x-14,.27,zh-zl),FINS)
    for sign,cy,cz in [(-1,rear,lo.z+7),(1,front,hi.z-7)]:
        # Stator spokes remain stationary behind the fan, distinct from its rotor.
        for j in range(3):
            a=j*math.tau/3+.25;cx=(lo.x+hi.x)/2
            tube('FE_stationary_fan_stator',[(cx+r*.22*math.cos(a),cy+r*.22*math.sin(a),cz-sign*5),(cx+r*.75*math.cos(a+.12),cy+r*.75*math.sin(a+.12),cz-sign*5),(cx+r*.98*math.cos(a),cy+r*.98*math.sin(a),cz-sign*5)],1,BLACK)
    return ['Opened the solid side enclosure to reveal separate heat-exchanger fins and retained end/edge returns.','Rebuilt denser fin stacks with clear fan intake volumes and stationary fan supports.']

def amd():
    back=bpy.data.objects['AMD_backplate'];lo,hi=bounds(back)
    for x in [lo.x+5,hi.x-5]:
        for y in [lo.y+7,lo.y+62,hi.y-52,hi.y-7]:
            cylinder('RX7800XT_backplate_fastener',(x,y,hi.z+.08),1.6,.22,STEEL,'Z',n=24)
            box('RX7800XT_Torx_recess',(x,y,hi.z+.21),(1.3,.28,.025),BLACK)
    # Returns make the backplate a supported metal cover, rather than a floating plane.
    for y in [lo.y+3,hi.y-3]:box('RX7800XT_backplate_return',((lo.x+hi.x)/2,y,hi.z-1.5),(hi.x-lo.x-7,1.2,4),DARK,.2)
    for cy in [-10,127]:
        for j in range(3):
            a=j*math.tau/3+.2
            tube('RX7800XT_stationary_fan_support',[(55+12*math.cos(a),cy+12*math.sin(a),-20),(55+42*math.cos(a+.15),cy+42*math.sin(a+.15),-20)],.85,BLACK)
    return ['Added supported backplate return folds and separate reverse fasteners.','Added stationary fan supports behind the two reference-card fans.']

def port_shells():
    # Existing bracket holes and mounting frame remain in place; metal shell
    # tunnels give the display interfaces actual depth and keyed profiles.
    tongues=[o for o in bpy.context.scene.objects if o.name.startswith('display_output_tongue')]
    for i,ob in enumerate(tongues):
        lo,hi=bounds(ob);cx=(lo.x+hi.x)/2;cz=(lo.z+hi.z)/2;cy=lo.y
        w,h=(14,4.5) if i==3 else (16,4.8)
        if i==3:poly=[(-w/2,-h/2+1),(-w/2+1,-h/2),(w/2-1,-h/2),(w/2,-h/2+1),(w/2,h/2),(-w/2,h/2)]
        else:poly=[(-w/2,-h/2),(w/2-1,-h/2),(w/2,-h/2+1),(w/2,h/2),(-w/2,h/2)]
        n=len(poly);vs=[]
        for y,scale in [(cy-.3,1),(cy-.3,.91),(cy+7,1),(cy+7,.91)]:vs.extend(((cx+x*scale)*MM,y*MM,(cz+z*scale)*MM) for x,z in poly)
        fs=[]
        for k in range(n):
            j=(k+1)%n;fs.extend([(k,j,2*n+j,2*n+k),(n+k,3*n+k,3*n+j,n+j),(k,n+k,n+j,j),(2*n+k,2*n+j,3*n+j,3*n+k)])
        mesh(('HDMI' if i==3 else 'DisplayPort')+'_stamped_tunnel_'+str(i),vs,fs,STEEL)

for ID in ['gpu_rtx4070s','gpu_rtx4090','gpu_rx7800xt']:
    a=open_baseline(ID)
    BLACK=material('fidelity_GPU_black_polymer',(.012,.015,.018),0,.6)
    FINS=material('fidelity_GPU_black_anodised_fins',(.035,.04,.045),.6,.4)
    STEEL=material('fidelity_GPU_port_and_fastener',(.42,.45,.47),.7,.3)
    DARK=material('fidelity_GPU_backplate_return',(.035,.04,.045),.55,.4)
    remove('web_GPU_power_socket');remove('web_power_contact')
    changes=['Removed duplicate protruding solid power block and exposed gold cubes; retained the product-specific recessed socket and sleeves.']
    changes+=amd() if ID=='gpu_rx7800xt' else fe();port_shells()
    changes.append('Added separate keyed HDMI/DisplayPort metal tunnels behind the bracket apertures.')
    refs=['https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7800-xt.html','https://www.digitalcitizen.life/amd-radeon-rx-7800-xt-review/'] if 'rx' in ID else ['https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4090/'] if ID=='gpu_rtx4090' else ['https://www.nvidia.com/content/geforce-gtx/GEFORCE_RTX_4070_SUPER_User_Guide_Rev1.pdf','https://www.thefpsreview.com/2024/01/16/nvidia-geforce-rtx-4070-super-founders-edition-video-card-review/']
    publish_candidate(ID,changes,refs,['Frame contours, fan blade profiles, fin spacing and hidden PCB routing still need exact-product geometry/reference correction. These candidates are not all-angle replicas.','Display-port shell dimensions are interface estimates; bracket apertures and power-interface mating frames need physical alignment review.'])
