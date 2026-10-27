import {Suspense,useEffect,useMemo,useRef,useState} from 'react';
import {Canvas,useFrame,useThree,type ThreeEvent} from '@react-three/fiber';
import {OrbitControls,Grid} from '@react-three/drei';
import {Box3,Box3Helper,Color,Vector3,Plane,CatmullRomCurve3,TubeGeometry,Quaternion,type Group} from 'three';
import {useLab} from '../state/lab';
import {getAsset,type Vec3} from '../assets/catalogue';
import {product} from '../domain/products';
import {categoryOf,availableTargets,requiredCables} from '../domain/assembly';
import {anchorPosition,itemPose,targetPose,caseAssetId,componentAnchor,boardPose} from '../domain/transforms';
import type {Instance,Session} from '../domain/types';
import {useAssetObject} from './assets';
const floor=new Plane(new Vector3(0,1,0),-.065);
function Part({item,dragging,onDrag,onInspect}:{item:Instance;dragging:boolean;onDrag:(v:boolean)=>void;onInspect:(id:string)=>void}){
 const lab=useLab(),session=lab.session;const assetId=categoryOf(item)==='case'?caseAssetId(session):item.productId;
 const board=session.items.find(i=>categoryOf(i)==='motherboard');const socket=board?product(board.productId)?.socket:'AM4';
 const object=useAssetObject(getAsset(assetId).url,socket);const pose=itemPose(session,item);
 useEffect(()=>{if(categoryOf(item)==='case')object.traverse(n=>{if(/case_side_panel|case_right_side_panel|case_side_steel_panel|case_top_panel|case_front_panel/.test(n.name.toLowerCase()))n.visible=!session.caseOpen;});},[object,session.caseOpen,item.productId]);
 useEffect(()=>{const cap=object.getObjectByName('cpu_transport_cover');if(cap)cap.visible=!session.socketOpen&&!session.items.some(i=>categoryOf(i)==='cpu'&&i.installed);},[object,session.socketOpen,session.items]);
 const ref=useRef<Group>(null);const active=useRef(false);const origin=useRef<Vec3>(item.position);
 const selection=useMemo(()=>new Box3Helper(new Box3(),new Color('#75dbc0')),[]);
 const down=(e:ThreeEvent<PointerEvent>)=>{e.stopPropagation();lab.select(item.id);if(e.button!==0||item.installed)return;active.current=true;origin.current=[...item.position];onDrag(true);(e.target as unknown as {setPointerCapture:(id:number)=>void}).setPointerCapture(e.pointerId);};
 const move=(e:ThreeEvent<PointerEvent>)=>{if(!active.current)return;e.stopPropagation();const v=new Vector3();if(e.ray.intersectPlane(floor,v)&&ref.current){ref.current.position.set(Math.max(-1.08,Math.min(1.08,v.x)),.065,Math.max(-.68,Math.min(.68,v.z)));if(categoryOf(item)==='motherboard')lab.move(item.id,ref.current.position.toArray() as Vec3);}};
 const up=(e:ThreeEvent<PointerEvent>)=>{if(!active.current)return;active.current=false;onDrag(false);e.stopPropagation();(e.target as unknown as {releasePointerCapture:(id:number)=>void}).releasePointerCapture(e.pointerId);
  const target=availableTargets(session).filter(t=>t.category===categoryOf(item)&&!session.items.some(i=>i.installed&&i.target===t.id)).map(t=>({t,d:e.ray.distanceToPoint(new Vector3(...targetPose(session,t.id).position))})).sort((a,b)=>a.d-b.d)[0];
  if(target&&target.d<.055){if(categoryOf(item)==='motherboard')lab.move(item.id,origin.current);lab.install(item.id,target.t.id);if(ref.current)ref.current.position.set(...origin.current);}else if(ref.current){const p=ref.current.position;const intersectsCase=session.items.some(i=>categoryOf(i)==='case'&&Math.abs(i.position[0]-p.x)<.17&&Math.abs(i.position[2]-p.z)<.28);if(intersectsCase){ref.current.position.set(...origin.current);if(categoryOf(item)==='motherboard')lab.move(item.id,origin.current);}else lab.move(item.id,p.toArray() as Vec3);}
 };
 useFrame(()=>{if(ref.current&&lab.selected===item.id){selection.box.setFromObject(ref.current);selection.updateMatrixWorld(true);}
  // Operate actual named retention/latch nodes using delivery pivot metadata.
  for(const part of getAsset(assetId).movingParts){const node=object.getObjectByName(part.node);if(!node)continue;const axis=(part.axis_gltf||'X').toLowerCase() as 'x'|'y'|'z';const open=/cpu_load_plate|cpu_retention_lever/.test(part.node)&&session.socketOpen; if(/cpu_load_plate|cpu_retention_lever/.test(part.node))node.rotation[axis]=open?((part.range_degrees?.[1]||0)*Math.PI/180):0;
   if(/dimm_/.test(part.node)){const slot=['A1','A2','B1','B2'].find(s=>part.node.includes(s));if(slot)node.rotation[axis]=session.latches.includes('ram_'+slot)?(part.range_degrees?.[1]||30)*Math.PI/180:0;}
  }
 });
 return <><group ref={ref} position={pose.position} quaternion={pose.rotation} onPointerDown={down} onPointerMove={move} onPointerUp={up} onContextMenu={e=>{e.stopPropagation();lab.select(item.id);onInspect(item.id)}} onPointerOver={e=>{e.stopPropagation();document.body.style.cursor=item.installed?'pointer':'grab'}} onPointerOut={()=>{document.body.style.cursor='auto'}}><primitive object={object}/></group>{lab.selected===item.id&&<primitive object={selection}/>}</>;
}
function Marker({position,onClick,color='#75dbc0',size=.009}:{position:Vec3;onClick:()=>void;color?:string;size?:number}){const ref=useRef<Group>(null);useFrame(({clock})=>{if(ref.current)ref.current.scale.setScalar(window.matchMedia('(prefers-reduced-motion: reduce)').matches?1:1+Math.sin(clock.elapsedTime*3)*.12)});return <group position={position} ref={ref} onPointerDown={e=>{e.stopPropagation();onClick()}}><mesh><sphereGeometry args={[size,14,10]}/><meshStandardMaterial color={color} emissive={color} emissiveIntensity={.65} transparent opacity={.8}/></mesh></group>}
const cablePortAnchor:Record<string,string>={atx24:'atx_power',eps8:'eps_power',cpu_fan:'fan_header_0',pump:'fan_header_1',front_power:'front_panel',gpu0:'gpu_power',gpu1:'gpu_power'};
export function portPosition(s:Session,c:string):Vec3{
 const i=s.items.find(i=>categoryOf(i)===(c.startsWith('gpu')?'gpu':'motherboard'))!;
 let pos=componentAnchor(s,i,cablePortAnchor[c]);if(c==='gpu1')pos=[pos[0],pos[1],pos[2]+.012];return pos;
}
function Plug({kind,position,rotation=new Quaternion()}:{kind:string;position:Vec3;rotation?:Quaternion}){const o=useAssetObject(getAsset(kind).url);return <group position={position} quaternion={rotation}><primitive object={o}/></group>}
const plugType=(s:Session,c:string)=>c==='atx24'?'plug_atx24':c==='eps8'?'plug_eps8':c==='front_power'?'plug_front2':['cpu_fan','pump'].includes(c)?'plug_fan4':s.items.some(i=>i.productId==='gpu_rx7800xt')?'plug_pcie8':'plug_gpu16';
function Cable({session,cable}:{session:Session;cable:string}){
 const psu=session.items.find(i=>categoryOf(i)==='psu')!;const start=componentAnchor(session,psu,'modular_connector_0');const end=portPosition(session,cable);const n=requiredCables(session).indexOf(cable);const behind=itemPose(session,psu).position[0]-.17-n*.006;
 const geometry=useMemo(()=>new TubeGeometry(new CatmullRomCurve3([new Vector3(...start),new Vector3(behind,start[1]+.05,start[2]-.04),new Vector3(behind,end[1],end[2]),new Vector3(...end)]),28,.0025,6,false),[...start,...end,behind]);
 return <><mesh geometry={geometry}><meshStandardMaterial color="#30383d" roughness={.55}/></mesh><Plug kind={plugType(session,cable)} position={end} rotation={boardPose(session).rotation}/></>;
}
function LoosePlug({cable,onDrag}:{cable:string;onDrag:(v:boolean)=>void}){
 const lab=useLab();const ref=useRef<Group>(null);const active=useRef(false);const start:Vec3=[-.93,.1,.52];
 return <group ref={ref} position={start} onPointerDown={e=>{e.stopPropagation();active.current=true;onDrag(true);(e.target as unknown as {setPointerCapture:(n:number)=>void}).setPointerCapture(e.pointerId)}} onPointerMove={e=>{if(!active.current)return;e.stopPropagation();const p=new Vector3();if(e.ray.intersectPlane(floor,p))ref.current?.position.copy(p);}} onPointerUp={e=>{if(!active.current)return;active.current=false;onDrag(false);(e.target as unknown as {releasePointerCapture:(n:number)=>void}).releasePointerCapture(e.pointerId);const target=requiredCables(lab.session).map(c=>({c,d:e.ray.distanceToPoint(new Vector3(...portPosition(lab.session,c)))})).sort((a,b)=>a.d-b.d)[0];if(target?.d<.06)lab.connect(cable,target.c);if(ref.current)ref.current.position.set(...start);}}><Plug kind={plugType(lab.session,cable)} position={[0,0,0]}/><mesh><sphereGeometry args={[.022,16,10]}/><meshBasicMaterial color="#f3c65c" transparent opacity={.18}/></mesh></group>;
}
function AioHoses({session}:{session:Session}){
 const pump=session.items.find(i=>i.productId==='cooler_le520'),rad=session.items.find(i=>i.productId==='cooler_le520_radiator');
 if(!pump||!rad)return null;
 return <>{[0,1].map(n=><Hose key={n} start={componentAnchor(session,pump,'tube_'+n)} end={componentAnchor(session,rad,'tube_'+n)} index={n}/>)}</>;
}
function Hose({start,end,index}:{start:Vec3;end:Vec3;index:number}){
 const geometry=useMemo(()=>new TubeGeometry(new CatmullRomCurve3([new Vector3(...start),new Vector3(start[0]+.06+index*.014,start[1]+.06,start[2]-.02),new Vector3(end[0]+.035+index*.014,end[1]-.06,end[2]-.03),new Vector3(...end)]),48,.0045,8,false),[...start,...end,index]);
 return <mesh geometry={geometry}><meshStandardMaterial color="#22272b" roughness={.9}/></mesh>;
}
function Paste({session}:{session:Session}){
 const cpu=session.items.find(i=>categoryOf(i)==='cpu'&&i.installed);if(!cpu||session.paste<=0)return null;const p=componentAnchor(session,cpu,'cooler_contact');
 return <group position={p} quaternion={itemPose(session,cpu).rotation}><mesh rotation={[0,0,Math.PI/2]}><cylinderGeometry args={[.012*Math.sqrt(session.paste),.012*Math.sqrt(session.paste),.00025,24]}/><meshStandardMaterial color="#b9bfc0" roughness={.65}/></mesh></group>;
}
function Fastener({position,rotation,turns,onClick}:{position:Vec3;rotation:Quaternion;turns:number;onClick:()=>void}){
 const o=useAssetObject(getAsset('screw_m3').url);return <group position={position} quaternion={rotation} onPointerDown={e=>{e.stopPropagation();onClick()}}><group rotation={[turns*Math.PI*2/3,0,0]}><primitive object={o}/></group></group>;
}
function FocusCamera(){const camera=useThree(s=>s.camera);const controls=useThree(s=>s.controls) as unknown as {target:Vector3;update:()=>void};useEffect(()=>{const focus=()=>{const lab=useLab.getState();const i=lab.session.items.find(i=>i.id===lab.selected);if(!i||!controls)return;const center=new Vector3(...itemPose(lab.session,i).position);const extent=Math.max(...(getAsset(i.productId).dimensionsMm||[200]))/1000;const direction=camera.position.clone().sub(controls.target).normalize();controls.target.copy(center);camera.position.copy(center).add(direction.multiplyScalar(Math.max(.22,extent*3)));controls.update();};window.addEventListener('pc-labz-focus',focus);return()=>window.removeEventListener('pc-labz-focus',focus)},[camera,controls]);return null;}
function Scene({onInspect,cable}:{onInspect:(id:string)=>void;cable:string}){
 const lab=useLab();const [dragging,setDragging]=useState(false);const selected=lab.session.items.find(i=>i.id===lab.selected);const box=lab.session.items.find(i=>categoryOf(i)==='case');
 const fasteners=selected?.installed?selected.screws:[];
 return <><color attach="background" args={['#111b23']}/><ambientLight intensity={1.9}/><directionalLight position={[2,4,3]} intensity={3}/><directionalLight position={[-3,2,-2]} intensity={1.7}/><mesh position={[0,.012,0]}><boxGeometry args={[2.4,.04,1.65]}/><meshStandardMaterial color="#263e42" roughness={.88}/></mesh><Grid position={[0,.033,0]} args={[2.38,1.63]} cellSize={.1} sectionSize={.5} cellColor="#365255" sectionColor="#4a6565" fadeDistance={5}/><Suspense fallback={null}>{lab.session.items.map(item=><Part key={item.id} item={item} dragging={dragging} onDrag={setDragging} onInspect={onInspect}/>)}
 {selected&&!selected.installed&&availableTargets(lab.session).filter(t=>t.category===categoryOf(selected)&&!lab.session.items.some(i=>i.installed&&i.target===t.id)).map(t=><Marker key={t.id} position={targetPose(lab.session,t.id).position} onClick={()=>lab.install(selected.id,t.id)}/>)}
 {selected&&fasteners.map((v,index)=>{if(v===3)return null;const pose=itemPose(lab.session,selected);const anchorName=categoryOf(selected)==='motherboard'?'board_screw_'+index:categoryOf(selected)==='psu'?'mount_screw_'+index:categoryOf(selected)==='cooler'?'mount_screw_'+(index%2===0?'-39':'39'):'bracket_screw';let p=componentAnchor(lab.session,selected,anchorName);if(p.every((n,i)=>Math.abs(n-pose.position[i])<.00001))p=[pose.position[0]+.015,pose.position[1]+.01,pose.position[2]+index*.012];return <group key={index}><Fastener position={p} rotation={pose.rotation} turns={v} onClick={()=>lab.tighten(selected.id,index)}/><Marker position={p} color="#f3c65c" size={.0045} onClick={()=>lab.tighten(selected.id,index)}/></group>;})}
 <AioHoses session={lab.session}/><Paste session={lab.session}/>{lab.session.connections.map(c=><Cable key={c} session={lab.session} cable={c}/>)}{cable&&!lab.session.connections.includes(cable)&&<><LoosePlug cable={cable} onDrag={setDragging}/>{requiredCables(lab.session).filter(c=>!lab.session.connections.includes(c)).map(c=><Marker key={c} position={portPosition(lab.session,c)} color={c===cable?'#75dbc0':'#bd8d62'} onClick={()=>lab.connect(cable,c)}/>)}</>}</Suspense><FocusCamera/><OrbitControls makeDefault enabled={!dragging} target={[0,.14,0]} maxPolarAngle={Math.PI*.49} minDistance={.15} maxDistance={5}/></>;
}
export default function Workspace({onInspect,cable}:{onInspect:(id:string)=>void;cable:string}){return <Canvas camera={{position:[1.5,1.55,1.95],fov:42,near:.001,far:30}} dpr={[1,1.5]} onCreated={({gl})=>gl.domElement.addEventListener('contextmenu',e=>e.preventDefault())}><Scene onInspect={onInspect} cable={cable}/></Canvas>;}


