import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {useLab,validateSave} from '../state/lab';
import {planAction,sampleAction,duration,completedSession,migrateSession,quarterTurnLatch} from './motion';
import {getAsset,catalogue} from '../assets/catalogue';
import {categoryOf} from './assembly';
import {targetPose,componentAnchor,boardPose} from './transforms';
import {Vector3} from 'three';
import {presentationPose} from '../rendering/mechanisms';
const lab=()=>useLab.getState();
function begin(name='Intel essentials',detail:'standard'|'detailed'='standard'){lab().preset(name);lab().setModes(detail,'guided');lab().start();return lab().session;}
function action(){const a=lab().action;assert.ok(a,lab().message);return a;}
function finish(){while(lab().action)lab().advance(.1);}
test('CPU commits only after the full visible sequence; repeated input cannot replace it',()=>{
 const s=begin(),cpu=s.items.find(i=>categoryOf(i)==='cpu')!;lab().install(cpu.id,'cpu');const a=action();assert.equal(lab().session.items.find(i=>i.id===cpu.id)!.installed,false);
 assert.ok(a.steps.findIndex(s=>s.label.includes('load plate'))<a.steps.findIndex(s=>s.label==='Seat component'));
 lab().advance(duration(a)/2);assert.equal(lab().session.cpuLocked,false);const elapsed=action().elapsed;lab().socket();assert.equal(action().elapsed,elapsed);
 lab().post();assert.equal(lab().stage,'workspace');finish();assert.equal(lab().session.cpuLocked,true);assert.equal(lab().session.retention,'locked');assert.equal(lab().session.items.find(i=>i.id===cpu.id)!.installed,true);
});
test('AM4 never invents a load plate; socket profiles exist for all four boards',()=>{
 for(const board of ['mb_b550i_aorus','mb_gigabyte_b550m','mb_asus_b650a','mb_msi_z790p']){
  const s=begin(board.includes('b550')?'Compact AMD':board.includes('asus')?'AMD tower':'Intel essentials');s.items.find(i=>categoryOf(i)==='motherboard')!.productId=board;
  const a=planAction(s,{kind:'socket'});assert.notEqual(typeof a,'string');if(typeof a==='string')continue;
  assert.equal(a.steps.some(s=>'socket.plate' in s.to),!board.includes('b550'));assert.equal(completedSession(a).socketOpen,true);
 }
});
test('clock completion and poses agree at 30, 60 and 144 FPS',()=>{
 const s=begin(),cpu=s.items.find(i=>categoryOf(i)==='cpu')!;const a=planAction(s,{kind:'install',id:cpu.id,target:'cpu'});assert.notEqual(typeof a,'string');if(typeof a==='string')return;
 for(const fps of [30,60,144]){begin();lab().install(cpu.id,'cpu');let frames=0;while(lab().action&&frames++<2000)lab().advance(1/fps);assert.equal(lab().action,null);assert.deepEqual(lab().session,completedSession(a));}
 let previous=0;for(const step of a.steps){const left=presentationPose(s,cpu,{...a,elapsed:Math.max(0,previous-1e-7)}),right=presentationPose(s,cpu,{...a,elapsed:previous+1e-7});assert.ok(Math.hypot(...left.position.map((x,n)=>x-right.position[n]))<.0001);previous+=step.seconds;}
 assert.equal(sampleAction({...a,elapsed:.25},true).values['socket.release'],0);
});
test('pause, manual scrub, cancellation and export cannot install a half-seated CPU',()=>{
 const s=begin(),cpu=s.items.find(i=>categoryOf(i)==='cpu')!;lab().install(cpu.id,'cpu');lab().advance(1);lab().pause();const t=action().elapsed;lab().advance(2);assert.equal(action().elapsed,t);
 lab().seek(.55);lab().exportSession();assert.equal(lab().action,null);assert.equal(lab().session.items.find(i=>i.id===cpu.id)!.installed,false);
});
test('partial retention blocks insertion and survives valid save/import',()=>{
 begin('Intel essentials','detailed');lab().request({kind:'socket'},true);lab().seek(.4);lab().cancel();assert.equal(lab().session.retention,'released');const cpu=lab().session.items.find(i=>categoryOf(i)==='cpu')!;lab().install(cpu.id,'cpu');assert.equal(lab().action,null);
 const data={format:'pc-labz',version:2,cart:lab().cart,session:lab().exportSession(),notes:{},coolingAcknowledged:false};assert.equal(validateSave(data),undefined);assert.equal(lab().replace(data),undefined);assert.equal(lab().session.socketOpen,false);
});
test('partial RAM latch does not unlock a previously secured CPU',()=>{
 begin();const cpu=lab().session.items.find(i=>categoryOf(i)==='cpu')!;lab().install(cpu.id,'cpu');finish();lab().request({kind:'latch',target:'ram_A2'},true);lab().seek(.5);lab().cancel();assert.equal(lab().session.cpuLocked,true);assert.equal(lab().session.latches.includes('ram_A2'),false);
});
test('missing mechanism and anchor bindings fail clearly',()=>{
 const s=begin(),b=s.items.find(i=>categoryOf(i)==='motherboard')!,asset=getAsset(b.productId),nodes=asset.nodes;try{asset.nodes=nodes.filter(n=>n.name!=='cpu_load_plate_pivot');assert.match(planAction(s,{kind:'socket'}) as string,/missing asset bindings/);}finally{asset.nodes=nodes;}
 const cpu=s.items.find(i=>categoryOf(i)==='cpu')!,anchors=asset.anchors;try{asset.anchors=anchors.filter(a=>a.name!=='cpu_install');assert.match(planAction(s,{kind:'install',id:cpu.id,target:'cpu'}) as string,/not present/);}finally{asset.anchors=anchors;}
});
test('v1 completed projects migrate and malformed v2 mechanism values are refused',()=>{
 const old=JSON.parse(fs.readFileSync('test-artifacts/completed-project.json','utf8'));const session=migrateSession(old.session);assert.equal(session.retention,'locked');assert.deepEqual(session.mechanisms,{});assert.equal(session.items.find(i=>categoryOf(i)==='motherboard')!.screws.length,9);assert.ok(session.items.find(i=>categoryOf(i)==='motherboard')!.screws.every(v=>v===3));assert.match(validateSave({...old,version:2,session:{...session,mechanisms:{'socket.plate':NaN}}})!,/mechanism/);
});
test('all motherboard RAM latch variants and M.2 directions have usable bindings',()=>{
 for(const id of ['mb_b550i_aorus','mb_gigabyte_b550m','mb_asus_b650a','mb_msi_z790p']){
  const s=begin(id.includes('b550')?'Compact AMD':id.includes('asus')?'AMD tower':'Intel essentials'),board=s.items.find(i=>categoryOf(i)==='motherboard')!;board.productId=id;const asset=getAsset(id);
  for(const anchor of asset.anchors.filter(a=>/^ram_/.test(a.name))){assert.notEqual(typeof planAction(s,{kind:'latch',target:anchor.name}),'string');assert.ok(asset.nodes.some(n=>n.name==='dimm_'+anchor.name.slice(4)+'_latch_lower'));}
  const ssd=s.items.find(i=>categoryOf(i)==='ssd')!;ssd.installed=true;ssd.target='ssd0';const pivot=componentAnchor(s,ssd,'connector_pivot'),screw=componentAnchor(s,ssd,'m2_screw');const start=targetPose(s,'ssd0').position;const end=new Vector3(...asset.anchors.find(a=>a.name==='m2_screw_0')!.position_m as [number,number,number]).sub(new Vector3(...asset.anchors.find(a=>a.name==='m2_install_0')!.position_m as [number,number,number]));
  assert.ok(new Vector3(...pivot).distanceTo(new Vector3(...start))<1e-8);assert.ok(new Vector3(...screw).sub(new Vector3(...pivot)).length()>.07);assert.ok(end.length()>.07);
  assert.ok(new Vector3(...screw).sub(new Vector3(...pivot)).normalize().dot(end.normalize().applyQuaternion(boardPose(s).rotation))>.999);
 }
});
test('every runtime GLB contains its declared anchors and moving nodes',()=>{
 for(const a of catalogue){const raw=fs.readFileSync('public'+a.url.split('?')[0]);assert.equal(createHash('sha256').update(raw).digest('hex'),a.sha256);const g=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString());const nodes=new Set(g.nodes.map((n:any)=>n.name));for(const b of [...a.anchors,...a.movingParts,...a.motionBindings||[],...a.m2Latches||[]])assert.ok(nodes.has(b.node),a.id+': '+b.node);}
 assert.ok(getAsset('mb_asus_b650a').nodes.some(n=>n.name==='cpu_transport_cover'));
});
test('v2 browser export is valid; missing fasteners and mismatched targets are refused',()=>{
 const data=JSON.parse(fs.readFileSync('test-artifacts/workshop-motion/detailed-project-v2.json','utf8'));assert.equal(validateSave(data),undefined);const bad=structuredClone(data);bad.session.items.find((i:any)=>i.productId.startsWith('mb_')).screws=[];assert.match(validateSave(bad)!,/fastener count/);const wrong=structuredClone(data);wrong.session.items.find((i:any)=>i.productId.startsWith('cpu_')).target='psu';assert.match(validateSave(wrong)!,/invalid target/);
});
test('ASUS M.2 fastening is a quarter-turn Q-Latch rather than screw turns',()=>{
 const s=begin('AMD tower','detailed'),ssd=s.items.find(i=>categoryOf(i)==='ssd')!;lab().install(ssd.id,'ssd0');finish();assert.equal(quarterTurnLatch(lab().session,ssd.id),true);lab().tighten(ssd.id,0);assert.equal(action().steps[0].label,'Rotate M.2 Q-Latch closed');assert.equal(action().steps[0].to['fastener.0'],3);finish();assert.deepEqual(lab().session.items.find(i=>i.id===ssd.id)!.screws,[3]);assert.equal(getAsset('mb_asus_b650a').m2Latches![0].rangeDegrees,-90);
});
test('functional GLB rig copies retain declared moving nodes and file integrity',()=>{
 for(const id of ['cooler_laminar','cooler_ax120','cooler_le520','cooler_u12s_redux','cooler_le520_radiator']){
  const a=getAsset(id),raw=fs.readFileSync('public'+a.url.split('?')[0]);assert.equal(createHash('sha256').update(raw).digest('hex'),a.sha256);const g=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)).toString());
  for(const b of a.motionBindings!){assert.ok(g.nodes.some((n:any)=>n.name===b.node));assert.ok(g.nodes.find((n:any)=>n.name===b.node).children?.length);}
  if(a.serviceFanNode)assert.ok(g.nodes.find((n:any)=>n.name===a.serviceFanNode)?.children?.length>=2);assert.ok(g.images?.every((x:any)=>!x.uri)??true);
 }
});
