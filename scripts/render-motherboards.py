"""Render actual r002 GLBs, not the authoring scene, for front/angle/rear QA."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'test-artifacts/motherboards-r002';OUT.mkdir(exist_ok=True)
layouts=json.loads((ROOT/'assets-src/references/motherboards/layouts.json').read_text(encoding='utf-8'))
selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(layouts)
for id in selected:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'assets-src/exports'/f'{id}_web_r002.glb'))
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
    scene.world=bpy.data.worlds.new('neutral_product_studio');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.6,.6,.6,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35
    scene.view_settings.view_transform='AgX';scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.resolution_percentage=100
    for loc,power,size in [((.5,-.35,.8),8,.6),((.4,.4,.1),5,.5),((-.2,-.4,.3),3,.4)]:
        bpy.ops.object.light_add(type='AREA',location=loc);light=bpy.context.object;light.data.energy=power;light.data.shape='DISK';light.data.size=size;light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add();camera=bpy.context.object;camera.data.type='ORTHO';scene.camera=camera
    h=layouts[id]['sizeMm'][1]/1000
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for o in scene.objects if o.type=='MESH' for c in o.bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)]);target=(lo+hi)/2
    def configure(offset,res,margin=1.12):
        camera.location=target+Vector(offset);camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        mat=camera.rotation_euler.to_matrix();right=mat@Vector((1,0,0));up=mat@Vector((0,1,0))
        xs=[right.dot(p-target) for p in pts];ys=[up.dot(p-target) for p in pts]
        camera.data.ortho_scale=max(max(xs)-min(xs),(max(ys)-min(ys))*res[0]/res[1])*margin
        scene.render.resolution_x,scene.render.resolution_y=res
    for view,offset,scale,res in [('front',(.75,0,0),h*1.15,(1100,1300)),('angle',(.53,-.35,.4),h*1.2,(1300,1100)),('io',(.08,-.65,.04),h*1.12,(1300,950)),('back',(-.6,.2,.3),h*1.15,(1100,1100))]:
        configure(offset,res)
        if view=='io':
            s=layouts[id];w,h=s['sizeMm'];face={'mb_asus_b650a':-16.5,'mb_msi_z790p':-6,'mb_gigabyte_b550m':-10.5,'mb_b550i_aorus':-4.5}[id]
            io_target=Vector((.022,(face-w/2)/1000,(h/2-s['ioStartMm']-158.75/2)/1000))
            camera.location=io_target+Vector((0,-.65,0));camera.rotation_euler=Matrix(((0,0,-1),(1,0,0),(0,-1,0))).transposed().to_euler()
            camera.data.ortho_scale=.15875*1.13;scene.render.resolution_x=1600;scene.render.resolution_y=620
        scene.render.filepath=str(OUT/(id+'-'+view+'.png'))
        bpy.ops.render.render(write_still=True);print('RENDER_OK',id,view,flush=True)
    configure((.53,-.35,.4),(480,360),1.13)
    scene.render.filepath=str(ROOT/'public/assets/thumbnails'/(id+'.png'));bpy.ops.render.render(write_still=True)
