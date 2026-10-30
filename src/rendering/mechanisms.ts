import {Box3,Group,Object3D,Quaternion,Vector3} from 'three';
import {getAsset} from '../assets/catalogue';
import {mechanismValues,sampleAction,type AssemblyAction} from '../domain/motion';
import {itemPose,type Pose} from '../domain/transforms';
import type {Instance,Session} from '../domain/types';

export function createRig(object:Group,assetId:string,itemId:string){
 const asset=getAsset(assetId);object.updateMatrixWorld(true);
 const rests=new Map<string,{node:Object3D;p:Vector3;q:Quaternion}>();
 object.traverse(node=>rests.set(node.name,{node,p:node.position.clone(),q:node.quaternion.clone()}));
 const missing=[...asset.movingParts,...asset.motionBindings||[],...asset.m2Latches||[]].filter(b=>!rests.has(b.node));if(missing.length)throw new Error('Model actions unavailable: missing nodes '+missing.map(b=>b.node).join(', '));
 const offset=(name:string,amount:number,delta:Vector3)=>{const r=rests.get(name);if(!r)return;const parentQ=r.node.parent?.getWorldQuaternion(new Quaternion())||new Quaternion();r.node.position.copy(r.p).addScaledVector(delta.clone().applyQuaternion(object.getWorldQuaternion(new Quaternion())).applyQuaternion(parentQ.invert()),amount);};
 return (s:Session,action:AssemblyAction|null)=>{
  const v=action?sampleAction(action,typeof window!=='undefined'&&window.matchMedia('(prefers-reduced-motion: reduce)').matches).values:mechanismValues(s);
  for(const p of asset.movingParts){const r=rests.get(p.node);if(!r)continue;let value=0;
   if(p.node==='cpu_retention_lever_pivot')value=v['socket.lever']||0;
   if(p.node==='cpu_load_plate_pivot')value=v['socket.plate']||0;
   const slot=p.node.match(/^dimm_([AB][12])_latch_(upper|lower)/);
   if(slot)value=assetId==='mb_asus_b650a'&&slot[2]==='lower'?0:v['latch.ram_'+slot[1]]||0;
   if(p.node==='pcie_0_retention_latch')value=v.gpuLatch||0;
   const axis=new Vector3(p.axis_gltf==='X'?1:0,p.axis_gltf==='Y'?1:0,p.axis_gltf==='Z'?1:0);
   const parentQ=r.node.parent?.getWorldQuaternion(new Quaternion())||new Quaternion();axis.applyQuaternion(object.getWorldQuaternion(new Quaternion())).applyQuaternion(parentQ.invert());
   r.node.quaternion.copy(r.q).premultiply(new Quaternion().setFromAxisAngle(axis,(p.range_degrees?.[1]||0)*Math.PI/180*value));
   if(p.node==='cpu_retention_lever_pivot')offset(p.node,v['socket.release']||0,new Vector3(0,0,.0015));
   if(/^case_(side_panel|side_steel_panel)$/.test(p.node)){
    const d=p.translation_gltf_m||[.12,0,0];const delta=new Vector3(...d as [number,number,number]);if(delta.length()<.01)delta.set(p.node.includes('top')?0:.16,p.node.includes('top')?.16:0,0);
    offset(p.node,v.case||0,delta);r.node.visible=(v.case||0)<.995;
   }
   if(p.node==='case_side_bracket'){const amount=v.sideBracket||0;offset(p.node,amount,new Vector3(.16,0,0));r.node.visible=amount<.995;}
   if(p.node.startsWith('pcie_slot_cover_')){const gpu=s.items.find(i=>i.productId.startsWith('gpu_'));const slots=gpu?.productId==='gpu_rtx4070s'?2:3;const amount=Number(p.node.split('_').at(-1))<slots?v.slotCovers||0:0;offset(p.node,amount,new Vector3(0,0,.08));r.node.visible=amount<.995;}
  }
  const item=s.items.find(i=>i.id===itemId);const live=action?.itemId===itemId?sampleAction(action,typeof window!=='undefined'&&window.matchMedia('(prefers-reduced-motion: reduce)').matches).values:{};
  for(const b of asset.m2Latches||[]){const r=rests.get(b.node);if(!r)continue;const ssd=s.items.find(i=>i.productId.startsWith('ssd_')&&(i.target===b.target||action?.itemId===i.id&&action.target===b.target));const amount=ssd?(action?.itemId===ssd.id?(v['fastener.0']??ssd.screws[0]??0):ssd.screws[0]||0):0;const axis=new Vector3(1,0,0).applyQuaternion(object.getWorldQuaternion(new Quaternion())).applyQuaternion((r.node.parent?.getWorldQuaternion(new Quaternion())||new Quaternion()).invert());r.node.quaternion.copy(r.q).premultiply(new Quaternion().setFromAxisAngle(axis,b.rangeDegrees*Math.PI/180*amount/3));}
  for(const b of asset.motionBindings||[]){const r=rests.get(b.node);if(!r)continue;const value=live['fastener.'+b.index]??item?.screws[b.index]??0;const axis=new Vector3(1,0,0);const parentQ=r.node.parent?.getWorldQuaternion(new Quaternion())||new Quaternion();axis.applyQuaternion(object.getWorldQuaternion(new Quaternion())).applyQuaternion(parentQ.invert());r.node.quaternion.copy(r.q);const angle=b.kind==='pushpin'?(live['pushpinRelease.'+b.index]||0)*Math.PI/2:value*Math.PI*2;r.node.quaternion.premultiply(new Quaternion().setFromAxisAngle(axis,angle));offset(b.node,1-value/3,new Vector3(b.travelM,0,0));}
  for(const [name,r]of rests){
   if(name===asset.serviceFanNode)offset(name,v.fanAccess||0,new Vector3(0,0,-.09));
   if(/^m2_cover_\d+$/.test(name)){const n=Number(name.split('_').at(-1));offset(name,v['m2.ssd'+n]||0,new Vector3(.055,0,0));}
   if(name==='cpu_transport_cover'){const amount=v['socket.cover']||0;offset(name,amount,new Vector3(.05,.025,0));r.node.visible=amount<.99;}
  }
 };
}
export const dragState:{current:{id:string;position:[number,number,number]}|null}={current:null};
export function presentationPose(s:Session,item:Instance,action:AssemblyAction|null,drag=dragState.current):Pose{
 let original=itemPose(s,item);
 if(drag?.id===item.id&&!item.installed)original=itemPose(s,{...item,position:drag.position});
 const board=s.items.find(i=>i.productId.startsWith('mb_'));
 if(board&&item.id!==board.id&&item.installed&&['cpu','cooler','ram','ssd'].includes(item.productId.split('_')[0])&&(action?.itemId===board.id||drag?.id===board.id)){
  const old=itemPose(s,board),next=presentationPose(s,board,action,drag),inverse=old.rotation.clone().invert();
  return {position:new Vector3(...original.position).sub(new Vector3(...old.position)).applyQuaternion(inverse).applyQuaternion(next.rotation).add(new Vector3(...next.position)).toArray() as [number,number,number],rotation:next.rotation.clone().multiply(inverse).multiply(original.rotation)};
 }
 if(!action||action.itemId!==item.id||!['install','remove'].includes(action.intent.kind))return original;
 const v=sampleAction(action,typeof window!=='undefined'&&window.matchMedia('(prefers-reduced-motion: reduce)').matches).values;const final=itemPose(action.after,action.after.items.find(i=>i.id===item.id)!);
 const removal=action.intent.kind==='remove';const seated=removal?original:final;const tray=removal?final:original;
 const category=item.productId.startsWith('mb_')?'motherboard':item.productId.split('_')[0];const normal=new Vector3(1,0,0).applyQuaternion(seated.rotation);
 if(category==='psu')normal.set(0,0,1).applyQuaternion(seated.rotation);
 if(category==='cooler'&&item.productId.includes('radiator'))normal.set(0,-1,0);
 const box=s.items.find(i=>i.productId.startsWith('case_'));
 if(category==='psu'&&box?.productId==='case_nr200p')normal.set(1,0,0);
 // Clear the side aperture before rotating a board/GPU; PSU enters from the rear.
 const clearance=category==='motherboard'?.26:category==='gpu'?.24:category==='psu'?.20:category==='cpu'?.025:.06;
 const near=new Vector3(...seated.position).addScaledVector(normal,clearance);
 // Keep rear fittings clear of the rear wall until their aperture is aligned.
 if(category==='motherboard')near.z-=.015;
 if(category==='gpu')near.z+=.003;
 const preseat=new Vector3(...seated.position);
 if(category==='motherboard'){preseat.x+=.008;preseat.z-=.015;}
 if(category==='gpu'){preseat.x+=.012;preseat.z+=.003;}
 const high=new Vector3(...tray.position).add(new Vector3(0,.12,0));
 if(box&&['motherboard','gpu','psu'].includes(category)){
  high.y=Math.max(high.y,box.position[1]+(box.productId==='case_nr200p'?.48:.68));
 }

 const position=new Vector3(...tray.position);let rotation=tray.rotation.clone();
 if(removal){position.copy(new Vector3(...seated.position).lerp(near,v.withdraw||0)).lerp(new Vector3(...tray.position),v.return||0);rotation.copy(seated.rotation).slerp(tray.rotation,v.return||0);}
 else {position.lerp(high,v.lift||0);if(box&&['motherboard','gpu','psu'].includes(category)){const outside=near.clone();outside.y=high.y;position.lerp(outside,v.transit||0);}position.lerp(near,v.approach||0).lerp(preseat,v.insert||0).lerp(new Vector3(...seated.position),v.seat||0);rotation.slerp(seated.rotation,box&&['motherboard','gpu','psu'].includes(category)?v.transit||0:v.approach||0);}
 if(category==='ssd'){
  const angle=(removal?(v.withdraw||0)*(1-(v.return||0)):(v.approach||0)*(1-(v.lower||0)))*-25*Math.PI/180;
  const tilt=new Quaternion().setFromAxisAngle(new Vector3(0,1,0),angle);const local=getAsset(item.productId).anchors.find(a=>a.name==='connector_pivot');
  if(local){const pivot=new Vector3(...local.position_m as [number,number,number]);const before=pivot.clone().applyQuaternion(rotation);rotation.multiply(tilt);position.add(before.sub(pivot.applyQuaternion(rotation)));}
 }
 return {position:position.toArray() as [number,number,number],rotation};
}
export function objectBounds(object:Object3D){object.updateWorldMatrix(true,true);return new Box3().setFromObject(object);}
