import {Euler,Quaternion,Vector3,Matrix4} from 'three';
import {getAsset,type Vec3} from '../assets/catalogue';
import {categoryOf} from './assembly';
import {targets,type Session,type Instance} from './types';
export interface Pose {position:Vec3;rotation:Quaternion;}
export function anchorPosition(assetId:string,name:string):Vec3{
 const p=getAsset(assetId)?.anchors.find(a=>a.name===name)?.position_m;return p?[p[0],p[1],p[2]]:[0,0,0];
}
export const caseAssetId=(s:Session)=>s.items.find(i=>categoryOf(i)==='case')?.productId==='case_lancool_216'&&s.items.some(i=>i.productId==='cooler_le520')?'case_lancool_216_aio':s.items.find(i=>categoryOf(i)==='case')?.productId||'case_lancool_216';
const Q=(x=0,y=0,z=0)=>new Quaternion().setFromEuler(new Euler(x,y,z));
const compose=(base:Pose,local:Vec3,rotation=new Quaternion()):Pose=>({position:new Vector3(...local).applyQuaternion(base.rotation).add(new Vector3(...base.position)).toArray() as Vec3,rotation:base.rotation.clone().multiply(rotation)});
export function boardPose(s:Session):Pose{
 const board=s.items.find(i=>categoryOf(i)==='motherboard');if(!board)return{position:[0,0,0],rotation:new Quaternion()};
 if(!board.installed)return{position:board.position,rotation:Q(0,0,Math.PI/2).multiply(Q(board.turns*Math.PI/2))};
 const box=s.items.find(i=>categoryOf(i)==='case')!;return compose({position:box.position,rotation:new Quaternion()},anchorPosition(caseAssetId(s),'motherboard_mount'));
}
export function targetPose(s:Session,id:string):Pose{
 const t=targets.find(t=>t.id===id)!;const box=s.items.find(i=>categoryOf(i)==='case')!;const board=s.items.find(i=>categoryOf(i)==='motherboard')!;
 if(t.parent==='board'){
  const local=anchorPosition(board.productId,t.anchor);let rotation=new Quaternion();
  if(t.category==='ssd'){
   // The connector and standoff define direction; drive geometry extends along local -Z.
   const end=anchorPosition(board.productId,'m2_screw_'+id.slice(-1));const x=new Vector3(id==='ssd1'&&board.productId==='mb_b550i_aorus'?-1:1,0,0);
   const z=new Vector3(...local).sub(new Vector3(...end));z.x=0;z.normalize();const y=new Vector3().crossVectors(z,x).normalize();rotation.setFromRotationMatrix(new Matrix4().makeBasis(x,y,z));
  }
  return compose(boardPose(s),local,rotation);
 }
 const p=id==='radiator'?([0,.438,-.005] as Vec3):anchorPosition(caseAssetId(s),t.anchor);
 return compose({position:box.position,rotation:new Quaternion()},p);
}
export function itemPose(s:Session,i:Instance):Pose{
 const cat=categoryOf(i);
 if(cat==='case')return{position:i.position,rotation:new Quaternion()};
 if(!i.installed)return{position:i.position,rotation:Q(0,0,Math.PI/2).multiply(Q(i.turns*Math.PI/2))};
 if(cat==='motherboard')return boardPose(s);
 const target=targetPose(s,i.target!);let rotation=target.rotation;
 if(cat==='psu'&&caseAssetId(s)==='case_nr200p')rotation=rotation.clone().multiply(Q(-Math.PI/2,0,0));
 const mate=cat==='gpu'?'pcie_mating':cat==='psu'?'mount_rear':cat==='cooler'?'cold_plate':cat==='radiator'?'mount_origin':cat==='ssd'?'connector_pivot':'mating_surface';
 const offset=new Vector3(...anchorPosition(i.productId,mate)).applyQuaternion(rotation);
 return{position:new Vector3(...target.position).sub(offset).toArray() as Vec3,rotation};
}
export function componentAnchor(s:Session,i:Instance,name:string):Vec3{return compose(itemPose(s,i),anchorPosition(i.productId,name)).position;}
