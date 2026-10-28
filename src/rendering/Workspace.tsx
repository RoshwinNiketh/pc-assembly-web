import {Suspense,useEffect,useMemo,useRef,useState} from 'react';
import {Canvas,useFrame,useThree,type ThreeEvent} from '@react-three/fiber';
import {Grid} from '@react-three/drei';
import {Box3,Box3Helper,Color,Vector3,Plane,CatmullRomCurve3,TubeGeometry,Quaternion,type Group} from 'three';
import {useLab} from '../state/lab';
import {getAsset,type Vec3} from '../assets/catalogue';
import {product} from '../domain/products';
import {categoryOf,availableTargets,requiredCables} from '../domain/assembly';
import {anchorPosition,itemPose,targetPose,caseAssetId,componentAnchor,boardPose} from '../domain/transforms';
import type {Instance,Session} from '../domain/types';
import {useAssetObject} from './assets';
import WorkbenchCamera from './WorkbenchCamera';
import {createRig,presentationPose,dragState} from './mechanisms';
import {sampleAction,duration,cableBindings,quarterTurnLatch} from '../domain/motion';
const reducedMotion=()=>window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const floor=new Plane(new Vector3(0,1,0),-.065);
function Part({item,dragging,onDrag,onInspect}:{item:Instance;dragging:boolean;onDrag:(v:boolean)=>void;onInspect:(id:string)=>void}){
 const lab=useLab(),session=lab.session;const assetId=categoryOf(item)==='case'?caseAssetId(session):item.productId;
 const board=session.items.find(i=>categoryOf(i)==='motherboard');const socket=board?product(board.productId)?.socket:'AM4';
 const object=useAssetObject(getAsset(assetId).url,socket);const pose=itemPose(session,item);
 const applyRig=useMemo(()=>createRig(object,assetId,item.id),[object,assetId]);
 const mechanical=useRef<{y:number;direction:number;progress:number;hold?:boolean}|null>(null);
 const ref=useRef<Group>(null);const active=useRef(false);const origin=useRef<Vec3>(item.position);
 const grabOffset=useRef(new Vector3());
 const selection=useMemo(()=>new Box3Helper(new Box3(),new Color('#75dbc0')),[]);
 const down=(e:ThreeEvent<PointerEvent>)=>{e.stopPropagation();e.nativeEvent.stopImmediatePropagation();lab.select(item.id);if(e.button!==0)return;
  let node:import('three').Object3D|null=e.object;let mechanism='';let fastener:number|undefined,fastenerOwner=item.id;while(node&&node!==object.parent){const binding=getAsset(assetId).motionBindings?.find(b=>b.node===node!.name);if(binding){fastener=binding.index;break;}const m2=getAsset(assetId).m2Latches?.find(b=>b.node===node!.name),drive=m2&&session.items.find(i=>i.installed&&i.target===m2.target);if(drive){fastener=0;fastenerOwner=drive.id;lab.select(drive.id);break;}if(/cpu_retention_lever_pivot|cpu_load_plate_pivot|^dimm_.*latch|^case_side_panel/.test(node.name)){mechanism=node.name;break;}node=node.parent;}
  if(session.detail==='detailed'&&(mechanism||fastener!==undefined)){
   const slot=mechanism.match(/^dimm_([AB][12])/);const intent=fastener!==undefined?{kind:'tighten' as const,id:fastenerOwner,index:fastener}:slot?{kind:'latch' as const,target:'ram_'+slot[1]}:mechanism.startsWith('case_')?{kind:'case' as const}:{kind:'socket' as const};
   const current=useLab.getState().action;if(current&&JSON.stringify(current.intent)!==JSON.stringify(intent))return;
   if(!current)lab.request(intent,true);const a=useLab.getState().action;if(a){lab.pause();mechanical.current={y:e.nativeEvent.clientY,direction:slot?(session.latches.includes('ram_'+slot[1])?-1:1):session.socketOpen?-1:1,progress:a.elapsed/duration(a),hold:fastener!==undefined};if(fastener!==undefined)lab.resume();onDrag(true);(e.target as any).setPointerCapture(e.pointerId);}return;}
  if(lab.action)return;
  if(item.installed)return;active.current=true;origin.current=[...item.position];const point=e.ray.intersectPlane(floor,new Vector3());grabOffset.current.copy(new Vector3(...origin.current));if(point)grabOffset.current.sub(point);else grabOffset.current.set(0,0,0);onDrag(true);(e.target as unknown as {setPointerCapture:(id:number)=>void}).setPointerCapture(e.pointerId);};
 const move=(e:ThreeEvent<PointerEvent>)=>{if(mechanical.current){e.stopPropagation();if(!mechanical.current.hold)lab.seek(Math.max(0,Math.min(1,mechanical.current.progress+(mechanical.current.y-e.nativeEvent.clientY)*mechanical.current.direction/160)));return;}if(!active.current)return;e.stopPropagation();const v=new Vector3();if(e.ray.intersectPlane(floor,v)&&ref.current){v.add(grabOffset.current);ref.current.position.set(Math.max(-1.08,Math.min(1.08,v.x)),.065,Math.max(-.68,Math.min(.68,v.z)));dragState.current={id:item.id,position:ref.current.position.toArray() as Vec3};}};
 const up=(e:ThreeEvent<PointerEvent>)=>{if(mechanical.current){mechanical.current=null;lab.pause();onDrag(false);(e.target as any).releasePointerCapture(e.pointerId);return;}if(!active.current)return;active.current=false;dragState.current=null;onDrag(false);e.stopPropagation();(e.target as unknown as {releasePointerCapture:(id:number)=>void}).releasePointerCapture(e.pointerId);
  const target=availableTargets(session).filter(t=>t.category===categoryOf(item)&&!session.items.some(i=>i.installed&&i.target===t.id)).map(t=>({t,d:e.ray.distanceToPoint(new Vector3(...targetPose(session,t.id).position))})).sort((a,b)=>a.d-b.d)[0];
  if(target&&target.d<.055){lab.install(item.id,target.t.id);if(ref.current)ref.current.position.set(...origin.current);}else if(ref.current){const p=ref.current.position;const intersectsCase=session.items.some(i=>categoryOf(i)==='case'&&Math.abs(i.position[0]-p.x)<.17&&Math.abs(i.position[2]-p.z)<.28);if(intersectsCase){ref.current.position.set(...origin.current);}else lab.move(item.id,p.toArray() as Vec3);}
 };
 useEffect(()=>{const cancel=()=>{active.current=false;mechanical.current=null;dragState.current=null;onDrag(false);if(ref.current){const p=itemPose(useLab.getState().session,item);ref.current.position.set(...p.position);}lab.pause();};window.addEventListener('blur',cancel);window.addEventListener('pc-labz-release-pointer',cancel);return()=>{window.removeEventListener('blur',cancel);window.removeEventListener('pc-labz-release-pointer',cancel);};},[item.id]);
 useFrame(()=>{const state=useLab.getState();const current=state.session.items.find(i=>i.id===item.id)||item;if(ref.current&&!active.current){const p=presentationPose(state.session,current,state.action);ref.current.position.set(...p.position);ref.current.quaternion.copy(p.rotation);}applyRig(state.session,state.action);
 if(ref.current&&state.selected===item.id){selection.box.setFromObject(ref.current);selection.updateMatrixWorld(true);}
 });
 return <><group name={"instance:"+item.id} ref={ref} position={pose.position} quaternion={pose.rotation} onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={()=>{active.current=false;mechanical.current=null;dragState.current=null;onDrag(false);lab.pause();}} onContextMenu={e=>{e.stopPropagation();lab.select(item.id);onInspect(item.id)}} onPointerOver={e=>{e.stopPropagation();document.body.style.cursor=item.installed?'pointer':'grab'}} onPointerOut={()=>{document.body.style.cursor='auto'}}><primitive object={object}/></group>{lab.selected===item.id&&<primitive object={selection}/>}</>;
}
function Marker({position,onClick,color='#75dbc0',size=.009}:{position:Vec3;onClick:()=>void;color?:string;size?:number}){const ref=useRef<Group>(null);useFrame(({clock})=>{if(ref.current)ref.current.scale.setScalar(window.matchMedia('(prefers-reduced-motion: reduce)').matches?1:1+Math.sin(clock.elapsedTime*3)*.12)});return <group position={position} ref={ref} onPointerDown={e=>{e.stopPropagation();e.nativeEvent.stopImmediatePropagation();onClick()}}><mesh><sphereGeometry args={[size,14,10]}/><meshStandardMaterial color={color} emissive={color} emissiveIntensity={.65} transparent opacity={.8}/></mesh></group>}
function portPosition(s:Session,c:string):Vec3{
 const i=s.items.find(i=>categoryOf(i)===(c.startsWith('gpu')?'gpu':'motherboard'))!;
 let pos=componentAnchor(s,i,cableBindings[c].anchor);if(c==='gpu1')pos=[pos[0],pos[1],pos[2]+.012];return pos;
}
function Plug({kind,position,rotation=new Quaternion()}:{kind:string;position:Vec3;rotation?:Quaternion}){const o=useAssetObject(getAsset(kind).url);return <group position={position} quaternion={rotation}><primitive object={o}/></group>}
const plugType=(s:Session,c:string)=>c==='atx24'?'plug_atx24':c==='eps8'?'plug_eps8':c==='front_power'?'plug_front2':['cpu_fan','pump'].includes(c)?'plug_fan4':s.items.some(i=>i.productId==='gpu_rx7800xt')?'plug_pcie8':'plug_gpu16';
function Cable({session,cable,progress=1}:{session:Session;cable:string;progress?:number}){
 const binding=cableBindings[cable],source=session.items.find(i=>categoryOf(i)===binding.source)!;const start=componentAnchor(session,source,binding.sourceAnchor);const rotation=boardPose(session).rotation.clone();if(binding.category==='gpu')rotation.multiply(new Quaternion().setFromUnitVectors(new Vector3(1,0,0),new Vector3(0,1,0)));
 const outward=new Vector3(1,0,0).applyQuaternion(rotation);const end=new Vector3(...portPosition(session,cable)).addScaledVector(outward,(1-progress)*.045).toArray() as Vec3;const n=requiredCables(session).indexOf(cable);const behind=itemPose(session,source).position[0]+(binding.source==='psu'?-.17:.06)-n*.006;
 const geometry=useMemo(()=>new TubeGeometry(new CatmullRomCurve3([new Vector3(...start),new Vector3(behind,start[1]+.05,start[2]-.04),new Vector3(...end).addScaledVector(outward,.035),new Vector3(...end)]),28,.0025,6,false),[...start,...end,behind]);
 useEffect(()=>()=>geometry.dispose(),[geometry]);
 return <><mesh geometry={geometry}><meshStandardMaterial color="#30383d" roughness={.55}/></mesh><Plug kind={plugType(session,cable)} position={end} rotation={rotation}/></>;
}
function LoosePlug({cable,onDrag}:{cable:string;onDrag:(v:boolean)=>void}){
 const lab=useLab();const ref=useRef<Group>(null);const active=useRef(false);const start:Vec3=[-.93,.1,.52];
 const release=()=>{active.current=false;onDrag(false);ref.current?.position.set(...start);};
 useEffect(()=>{window.addEventListener('blur',release);window.addEventListener('pc-labz-release-pointer',release);return()=>{window.removeEventListener('blur',release);window.removeEventListener('pc-labz-release-pointer',release);};},[]);
 return <group ref={ref} position={start} onPointerCancel={release} onPointerDown={e=>{e.stopPropagation();e.nativeEvent.stopImmediatePropagation();if(lab.action)return;active.current=true;onDrag(true);(e.target as unknown as {setPointerCapture:(n:number)=>void}).setPointerCapture(e.pointerId)}} onPointerMove={e=>{if(!active.current)return;e.stopPropagation();const p=new Vector3();if(e.ray.intersectPlane(floor,p))ref.current?.position.copy(p);}} onPointerUp={e=>{if(!active.current)return;active.current=false;onDrag(false);(e.target as unknown as {releasePointerCapture:(n:number)=>void}).releasePointerCapture(e.pointerId);const target=requiredCables(lab.session).map(c=>({c,d:e.ray.distanceToPoint(new Vector3(...portPosition(lab.session,c)))})).sort((a,b)=>a.d-b.d)[0];if(target?.d<.06)lab.connect(cable,target.c);release();}}><Plug kind={plugType(lab.session,cable)} position={[0,0,0]}/><mesh><sphereGeometry args={[.022,16,10]}/><meshBasicMaterial color="#f3c65c" transparent opacity={.18}/></mesh></group>;
}
function visualAnchor(s:Session,i:Instance,name:string):Vec3{const p=presentationPose(s,i,useLab.getState().action);const local=getAsset(i.productId).anchors.find(a=>a.name===name);return new Vector3(...(local?.position_m||[0,0,0]) as Vec3).applyQuaternion(p.rotation).add(new Vector3(...p.position)).toArray() as Vec3;}
function AioHoses({session}:{session:Session}){
 const pump=session.items.find(i=>i.productId==='cooler_le520'),rad=session.items.find(i=>i.productId==='cooler_le520_radiator');
 if(!pump||!rad)return null;
 return <>{[0,1].map(n=><Hose key={n} start={visualAnchor(session,pump,'tube_'+n)} end={visualAnchor(session,rad,'tube_'+n)} index={n}/>)}</>;
}
function Hose({start,end,index}:{start:Vec3;end:Vec3;index:number}){
 const geometry=useMemo(()=>new TubeGeometry(new CatmullRomCurve3([new Vector3(...start),new Vector3(start[0]+.06+index*.014,start[1]+.06,start[2]-.02),new Vector3(end[0]+.035+index*.014,end[1]-.06,end[2]-.03),new Vector3(...end)]),48,.0045,8,false),[...start,...end,index]);
 useEffect(()=>()=>geometry.dispose(),[geometry]);
 return <mesh geometry={geometry}><meshStandardMaterial color="#22272b" roughness={.9}/></mesh>;
}
function Paste({session}:{session:Session}){
 const cpu=session.items.find(i=>categoryOf(i)==='cpu'&&i.installed);if(!cpu||session.paste<=0)return null;const p=visualAnchor(session,cpu,'cooler_contact');
 return <group position={p} quaternion={itemPose(session,cpu).rotation}><mesh rotation={[0,0,Math.PI/2]}><cylinderGeometry args={[.012*Math.sqrt(session.paste),.012*Math.sqrt(session.paste),.00025,24]}/><meshStandardMaterial color="#b9bfc0" roughness={.65}/></mesh></group>;
}
function Fastener({position,rotation,turns,id,index,onDrag}:{position:Vec3;rotation:Quaternion;turns:number;id:string;index:number;onDrag:(v:boolean)=>void}){
 const o=useAssetObject(getAsset('screw_m3').url);const a=useLab(s=>s.action);const held=useRef(false);const amount=a?.itemId===id?(sampleAction(a,reducedMotion()).values['fastener.'+index]??turns):turns;
 const release=()=>{if(held.current){held.current=false;useLab.getState().pause();onDrag(false);}};
 useEffect(()=>{window.addEventListener('blur',release);window.addEventListener('pc-labz-release-pointer',release);return()=>{window.removeEventListener('blur',release);window.removeEventListener('pc-labz-release-pointer',release);};},[]);
 return <group position={position} quaternion={rotation} onPointerCancel={release} onPointerUp={e=>{release();(e.target as any).releasePointerCapture(e.pointerId);}} onPointerDown={e=>{e.stopPropagation();e.nativeEvent.stopImmediatePropagation();const lab=useLab.getState();lab.select(id);if(lab.action&&(lab.action.intent.kind!=='tighten'||lab.action.itemId!==id||lab.action.intent.index!==index))return;if(!lab.action)lab.tighten(id,index);if(useLab.getState().action){held.current=true;onDrag(true);lab.resume();(e.target as any).setPointerCapture(e.pointerId);}}}><group position={[(1-amount/3)*.0015,0,0]} rotation={[amount*Math.PI*2,0,0]}><primitive object={o}/></group></group>;
}
function MountingScrews({item,onDrag}:{item:Instance;onDrag:(v:boolean)=>void}){
 const lab=useLab(),a=lab.action;const values=a?sampleAction(a,reducedMotion()).values:{};
 const installing=a?.itemId===item.id&&a.intent.kind==='install'&&(values.seat||0)>=.999;
 const effective=installing?a!.after.items.find(i=>i.id===item.id)!:item;
 if(!effective.installed||getAsset(item.productId).motionBindings?.length||quarterTurnLatch(lab.session,item.id,effective.target))return null;
 const pose=presentationPose(lab.session,item,a),cat=categoryOf(item);
 return <>{effective.screws.map((turns,index)=>{
  const name=cat==='motherboard'?'board_screw_'+index:cat==='psu'?'mount_screw_'+index:cat==='gpu'?'bracket_screw':cat==='ssd'?'m2_screw':'';
  const anchor=getAsset(item.productId).anchors.find(p=>p.name===name);if(!anchor)return null;
  const position=new Vector3(...anchor.position_m as Vec3).applyQuaternion(pose.rotation).add(new Vector3(...pose.position)).toArray() as Vec3;
  const rotation=pose.rotation.clone();if(cat==='psu')rotation.multiply(new Quaternion().setFromUnitVectors(new Vector3(1,0,0),new Vector3(0,0,1)));
  return <Fastener key={index} position={position} rotation={rotation} turns={turns} id={item.id} index={index} onDrag={onDrag}/>;
 })}</>;
}
function Scene({onInspect,cable}:{onInspect:(id:string)=>void;cable:string}){
 const lab=useLab();const [dragging,setDragging]=useState(false);
 useFrame((_,dt)=>useLab.getState().advance(dt));
 useEffect(()=>{const release=()=>{setDragging(false);useLab.getState().pause();};window.addEventListener('blur',release);window.addEventListener('pc-labz-release-pointer',release);return()=>{window.removeEventListener('blur',release);window.removeEventListener('pc-labz-release-pointer',release);};},[]);const selected=lab.session.items.find(i=>i.id===lab.selected);const box=lab.session.items.find(i=>categoryOf(i)==='case');
 const fasteners=selected?.installed?selected.screws:[];
 const activeCable=lab.action&&['connect','disconnect'].includes(lab.action.intent.kind)?(lab.action.intent as {cable:string}).cable:'';const cableProgress=lab.action?sampleAction(lab.action,reducedMotion()).values['cable.'+activeCable]??0:1;
 return <><color attach="background" args={['#111b23']}/><ambientLight intensity={1.9}/><directionalLight position={[2,4,3]} intensity={3}/><directionalLight position={[-3,2,-2]} intensity={1.7}/><mesh position={[0,.012,0]}><boxGeometry args={[2.4,.04,1.65]}/><meshStandardMaterial color="#263e42" roughness={.88}/></mesh><Grid position={[0,.033,0]} args={[2.38,1.63]} cellSize={.1} sectionSize={.5} cellColor="#365255" sectionColor="#4a6565" fadeDistance={5}/><group name="assembly-content"><Suspense fallback={null}>{lab.session.items.map(item=><Part key={item.id} item={item} dragging={dragging} onDrag={setDragging} onInspect={onInspect}/>)}
 {selected&&!selected.installed&&availableTargets(lab.session).filter(t=>t.category===categoryOf(selected)&&!lab.session.items.some(i=>i.installed&&i.target===t.id)).map(t=><Marker key={t.id} position={targetPose(lab.session,t.id).position} onClick={()=>lab.install(selected.id,t.id)}/>)}
 {lab.session.items.map(item=><MountingScrews key={'mount:'+item.id} item={item} onDrag={setDragging}/>)}
 <AioHoses session={lab.session}/><Paste session={lab.session}/>{[...new Set([...lab.session.connections,...(activeCable?[activeCable]:[])])].map(c=><Cable key={c} session={lab.session} cable={c} progress={c===activeCable?cableProgress:1}/>)}{cable&&!activeCable&&!lab.session.connections.includes(cable)&&<><LoosePlug cable={cable} onDrag={setDragging}/>{requiredCables(lab.session).filter(c=>!lab.session.connections.includes(c)).map(c=><Marker key={c} position={portPosition(lab.session,c)} color={c===cable?'#75dbc0':'#bd8d62'} onClick={()=>lab.connect(cable,c)}/>)}</>}</Suspense></group><WorkbenchCamera blocked={dragging}/></>;
}
export default function Workspace({onInspect,cable}:{onInspect:(id:string)=>void;cable:string}){return <Canvas camera={{position:[1.5,1.55,1.95],fov:42,near:.001,far:30}} dpr={[1,1.5]} onCreated={({gl})=>gl.domElement.addEventListener('contextmenu',e=>e.preventDefault())}><Scene onInspect={onInspect} cable={cable}/></Canvas>;}


