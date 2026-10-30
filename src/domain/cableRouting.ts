import {CurvePath,LineCurve3,QuadraticBezierCurve3,Quaternion,Vector3} from 'three';
import {type Vec3} from '../assets/catalogue';
import {categoryOf} from './assembly';
import {cableBindings} from './motion';
import {anchorPosition,componentAnchor,itemPose,caseAssetId} from './transforms';
import type {Session} from './types';

export const plugType=(s:Session,c:string)=>c==='atx24'?'plug_atx24':c==='eps8'?'plug_eps8':c==='front_power'?'plug_front2':['cpu_fan','pump'].includes(c)?'plug_fan4':s.items.some(i=>i.productId==='gpu_rx7800xt')?'plug_pcie8':'plug_gpu16';
export function portPosition(s:Session,c:string):Vec3{
 const binding=cableBindings[c],item=s.items.find(i=>categoryOf(i)===binding.category)!;
 return componentAnchor(s,item,binding.anchor);
}
// Rounded corners stay inside the waypoint corridor (unlike an interpolating spline).
export function routedCurve(points:Vector3[],radius=.009){
 const curve=new CurvePath<Vector3>();let last=points[0];
 for(let i=1;i<points.length-1;i++){
  const p=points[i],before=points[i-1],after=points[i+1];
  const r=Math.min(radius,p.distanceTo(before)*.3,p.distanceTo(after)*.3);
  const a=p.clone().add(before.clone().sub(p).normalize().multiplyScalar(r));
  const b=p.clone().add(after.clone().sub(p).normalize().multiplyScalar(r));
  if(last.distanceTo(a)>1e-7)curve.add(new LineCurve3(last,a));
  if(r>1e-7)curve.add(new QuadraticBezierCurve3(a,p,b));last=b;
 }
 curve.add(new LineCurve3(last,points.at(-1)!));return curve;
}
export function cableRoute(s:Session,c:string,progress=1){
 const binding=cableBindings[c],radiator=c==='cpu_fan'?s.items.find(i=>i.productId==='cooler_le520_radiator'):undefined;
 const source=radiator||s.items.find(i=>categoryOf(i)===binding.source)!;
 const dest=s.items.find(i=>categoryOf(i)===binding.category)!;
 const sourcePose=itemPose(s,source),destPose=itemPose(s,dest);
 const start=new Vector3(...componentAnchor(s,source,binding.sourceAnchor));
 const outward=new Vector3(1,0,0).applyQuaternion(destPose.rotation);
 // Plug +X is its mating face: point it INTO the socket and subtract its mating offset.
 const rotation=destPose.rotation.clone().multiply(new Quaternion().setFromAxisAngle(new Vector3(0,1,0),Math.PI));
 if(c==='atx24')rotation.multiply(new Quaternion().setFromAxisAngle(new Vector3(1,0,0),Math.PI/2));
 const tip=new Vector3(...portPosition(s,c)).addScaledVector(outward,(1-progress)*.028);
 const plugPosition=tip.clone().sub(new Vector3(...anchorPosition(plugType(s,c),'mating')).applyQuaternion(rotation));
 const end=plugPosition.clone().addScaledVector(outward,.009);
 const box=s.items.find(i=>categoryOf(i)==='case')!;const origin=new Vector3(...box.position);
 const local=(x:number,y:number,z:number)=>new Vector3(x,y,z).add(origin);
 const d=tip.clone().sub(origin),compact=caseAssetId(s)==='case_nr200p';
 const points=[start];
 if(binding.source==='psu'){
  // Exit the modular face first; never take a shortcut through the PSU housing.
  const exit=start.clone().add(new Vector3(0,0,-.025).applyQuaternion(sourcePose.rotation));points.push(exit);
  if(compact){
   // Front-mounted SFX supply: downward modular face, then behind the tray.
   points.push(local(-.083,.055,-.10),local(-.083,.055,-.020));
   if(c.startsWith('gpu'))points.push(local(-.083,.060,.04),local(.065,.060,.04),local(.065,d.y,.04));
   else if(c==='eps8')points.push(local(-.083,.276,-.020),local(-.083,.276,d.z-.018),local(d.x+.022,.276,d.z-.018),local(d.x+.022,.276,d.z));
   else points.push(local(-.083,d.y,-.020),local(d.x+.025,d.y,-.020));
  }else{
   // Cable chamber: 18 mm from steel side, behind tray and drive brackets.
   const lane=-.098+(c==='gpu1'?.006:0);points.push(local(lane,exit.y-origin.y,exit.z-origin.z),local(lane,.10,-.065));
   if(c==='eps8')points.push(local(lane,.470,-.065),local(lane,.470,d.z),local(d.x+.025,.470,d.z));
   else if(c==='atx24')points.push(local(lane,d.y,-.065),local(d.x+.035,d.y,-.065));
   else points.push(local(lane,.145,-.065),local(.095,.145,-.065),local(.095,d.y,-.065),local(.095,d.y,d.z));
  }
 }else if(binding.source==='case'){
  const lane=compact?-.075:-.098,front=compact?-.12:-.065;
  points.push(local(lane,start.y-origin.y-.02,start.z-origin.z),local(lane,start.y-origin.y-.02,front),local(lane,d.y,front),local(d.x+.024,d.y,front));
 }else{
  // Short fan/control lead follows the cooler's fan edge, then the board's top edge.
  const top=compact?.260:.467;
  points.push(new Vector3(start.x,start.y,start.z-.018),new Vector3(start.x,origin.y+top,start.z-.018),local(d.x+.022,top,d.z));
 }
 points.push(end.clone().addScaledVector(outward,.018),end);
 const sourceRotation=new Quaternion().setFromUnitVectors(new Vector3(1,0,0),new Vector3(0,0,1).applyQuaternion(sourcePose.rotation));
 const sourcePlug=start.clone().sub(new Vector3(.009,0,0).applyQuaternion(sourceRotation));
 return {points,curve:routedCurve(points),plugPosition:plugPosition.toArray() as Vec3,rotation,sourcePlug:sourcePlug.toArray() as Vec3,sourceRotation,sourceIsPsu:binding.source==='psu'};
}
