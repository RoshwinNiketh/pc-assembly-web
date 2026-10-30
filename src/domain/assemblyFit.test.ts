import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {Group,Object3D,Vector3} from 'three';
import {getAsset} from '../assets/catalogue';
import {useLab} from '../state/lab';
import {createRig,presentationPose} from '../rendering/mechanisms';
import {duration} from './motion';
import {itemPose,anchorPosition} from './transforms';
import {cableRoute,portPosition,plugType} from './cableRouting';
import {requiredCables} from './assembly';
const lab=()=>useLab.getState();
function begin(){lab().preset('AMD tower');lab().setModes('standard','free');lab().start();}
function install(prefix:string,target:string){const i=lab().session.items.find(i=>i.productId.startsWith(prefix)&&!i.installed)!;lab().install(i.id,target);assert.ok(lab().action,lab().message);lab().advance(100);}
function assembled(){begin();for(const [p,t]of [['cpu_','cpu'],['ram_','ram_A2'],['ram_','ram_B2'],['ssd_','ssd0'],['cooler_','cooler'],['mb_','motherboard'],['gpu_','gpu'],['psu_','psu']])install(p,t);return lab().session;}
test('released motherboard, GPU and PSU start at release and remain continuous through every stage',()=>{
 for(const [prefix,target]of [['mb_','motherboard'],['gpu_','gpu'],['psu_','psu']]){
  begin();if(prefix==='gpu_')install('mb_','motherboard');const item=lab().session.items.find(i=>i.productId.startsWith(prefix))!;
  const released:[number,number,number]=[.98,.065,.05];lab().move(item.id,released);lab().install(item.id,target);const a=lab().action!;assert.ok(a,lab().message);lab().pause();const s=lab().session,current=s.items.find(i=>i.id===item.id)!;
  assert.deepEqual(presentationPose(s,current,a).position,released);
  assert.ok(a.steps.some(step=>'transit' in step.to),'case components must align outside the case');
  let time=0;for(const step of a.steps){time+=step.seconds;const before=presentationPose(s,current,{...a,elapsed:time-1e-7}),after=presentationPose(s,current,{...a,elapsed:time+1e-7});assert.ok(new Vector3(...before.position).distanceTo(new Vector3(...after.position))<1e-5);assert.ok(before.rotation.angleTo(after.rotation)<1e-5);}
  const end=presentationPose(s,current,{...a,elapsed:duration(a)}),seated=itemPose(a.after,a.after.items.find(i=>i.id===item.id)!);assert.ok(new Vector3(...end.position).distanceTo(new Vector3(...seated.position))<1e-8);
  const transitEnd=a.steps.slice(0,a.steps.findIndex(step=>'transit' in step.to)+1).reduce((n,x)=>n+x.seconds,0),outside=presentationPose(s,current,{...a,elapsed:transitEnd});assert.ok(outside.position[1]>.65);
 }
});
test('case opening moves only the two access-panel subtrees and is reversible',()=>{
 for(const id of ['case_lancool_216','case_lancool_216_aio','case_nr200p']){
  const asset=getAsset(id),raw=fs.readFileSync('public'+asset.url.split('?')[0]),g=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString());
  const nodes=g.nodes.map((n:any)=>{const o=new Object3D();o.name=n.name;if(n.matrix){o.matrix.fromArray(n.matrix);o.matrix.decompose(o.position,o.quaternion,o.scale);}else{if(n.translation)o.position.fromArray(n.translation);if(n.rotation)o.quaternion.fromArray(n.rotation);if(n.scale)o.scale.fromArray(n.scale);}return o;});g.nodes.forEach((n:any,i:number)=>n.children?.forEach((j:number)=>nodes[i].add(nodes[j])));const root=new Group();g.scenes[g.scene||0].nodes.forEach((n:number)=>root.add(nodes[n]));root.updateMatrixWorld(true);
  const before=nodes.map((o:Object3D)=>o.matrixWorld.clone());begin();const box=lab().session.items.find(i=>i.productId.startsWith('case_'))!;box.productId=id;const rig=createRig(root,id,box.id);rig({...lab().session,caseOpen:true},null);root.updateMatrixWorld(true);
  for(const [i,o]of nodes.entries()){
   let p:Object3D|null=o,access=false;while(p){if(['case_side_panel','case_side_steel_panel'].includes(p.name))access=true;p=p.parent;}
   if(!access){assert.deepEqual(o.matrixWorld.elements,before[i].elements,id+': '+o.name);assert.equal(o.visible,true);}
  }
  assert.equal(root.getObjectByName('case_side_panel')!.visible,false);assert.equal(root.getObjectByName('case_side_steel_panel')!.visible,false);
  rig({...lab().session,caseOpen:false},null);root.updateMatrixWorld(true);nodes.forEach((o:Object3D,i:number)=>assert.deepEqual(o.matrixWorld.elements,before[i].elements));
 }
});
test('cables use distinct PSU sockets, seat at their mating faces, and remain finite during insertion',()=>{
 const s=assembled(),starts=[];
 for(const c of requiredCables(s))for(const progress of [0,.25,.5,.75,1]){
  const r=cableRoute(s,c,progress),tip=new Vector3(...anchorPosition(plugType(s,c),'mating')).applyQuaternion(r.rotation).add(new Vector3(...r.plugPosition)),dest=s.items.find(i=>i.productId.startsWith(c.startsWith('gpu')?'gpu_':'mb_'))!,normal=new Vector3(1,0,0).applyQuaternion(itemPose(s,dest).rotation);
  assert.ok(tip.distanceTo(new Vector3(...portPosition(s,c)).addScaledVector(normal,(1-progress)*.028))<1e-8);
  assert.ok(new Vector3(1,0,0).applyQuaternion(r.rotation).dot(normal)<-.999);
  assert.ok(r.curve.getPoints(200).every(p=>p.toArray().every(Number.isFinite)));
  if(progress===1&&['atx24','eps8','gpu0'].includes(c))starts.push(r.points[0]);
 }
 for(let i=0;i<starts.length;i++)for(let j=i+1;j<starts.length;j++)assert.ok(starts[i].distanceTo(starts[j])>.015);
});
