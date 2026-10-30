import {getAsset} from '../assets/catalogue';
import {categoryOf,installError,cableError,installed,requiredCables} from './assembly';
import {caseAssetId} from './transforms';
import {product} from './products';
import {targets,type Session} from './types';

export type Intent={kind:'install';id:string;target:string}|{kind:'remove';id:string}|{kind:'socket'}|{kind:'latch';target:string}|{kind:'case'}|{kind:'tighten';id:string;index:number}|{kind:'connect'|'disconnect';cable:string;port:string};
export interface MotionStep {label:string;seconds:number;to:Record<string,number>;}
export interface AssemblyAction {intent:Intent;label:string;steps:MotionStep[];initial:Record<string,number>;after:Session;elapsed:number;playing:boolean;itemId?:string;target?:string;}
export const duration=(a:AssemblyAction)=>a.steps.reduce((n,s)=>n+s.seconds,0);
export const smooth=(t:number)=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t);};
export function sampleAction(a:AssemblyAction,reduced=false){
 let remaining=a.elapsed,values={...a.initial};let stage=a.steps[0]?.label||'';
 for(const step of a.steps){stage=step.label;const f=reduced?(remaining>=step.seconds?1:0):smooth(remaining/step.seconds);for(const [key,end]of Object.entries(step.to))values[key]=(values[key]||0)+(end-(values[key]||0))*f;if(remaining<step.seconds)break;remaining-=step.seconds;}
 return {values,stage,progress:Math.min(1,a.elapsed/duration(a))};
}
export function mechanismValues(s:Session):Record<string,number>{return {'socket.lever':s.socketOpen?1:0,'socket.plate':s.socketOpen?1:0,'socket.release':s.socketOpen?1:0,'socket.cover':s.items.some(i=>categoryOf(i)==='cpu'&&i.installed)?1:0,case:s.caseOpen?1:0,slotCovers:installed(s,'gpu')?1:0,...Object.fromEntries(s.latches.map(k=>['latch.'+k,1])),...s.mechanisms};}
export function fastenerCount(id:string){const cat=product(id)?.category;return cat==='motherboard'?getAsset(id).anchors.filter(a=>/^board_screw_/.test(a.name)).length:cat==='cooler'?(id==='cooler_laminar'||id==='cooler_le520'?4:2):cat==='psu'?4:id==='cooler_le520_radiator'?8:cat==='gpu'||cat==='ssd'?1:0;}
export function migrateSession(s:Session):Session{
 const legacy=!s.retention;
 const items=legacy?s.items.map(i=>{if(!i.installed||categoryOf(i)==='case')return i;const count=fastenerCount(i.productId),secured=i.screws.length>0&&i.screws.every(v=>v===3);return {...i,screws:Array.from({length:count},(_,n)=>secured?3:i.screws[n]||0)};}):s.items;
 const retention=s.retention||(s.cpuLocked?'locked':s.socketOpen?'open':'closed');
 return {...s,items,retention,socketOpen:retention==='open'||retention==='seated',cpuLocked:retention==='locked',mechanisms:s.mechanisms||{}};
}
export const cableBindings:Record<string,{category:'gpu'|'motherboard';anchor:string;source:'psu'|'cooler'|'case';sourceAnchor:string}>={atx24:{category:'motherboard',anchor:'atx_power',source:'psu',sourceAnchor:'modular_connector_0'},eps8:{category:'motherboard',anchor:'eps_power',source:'psu',sourceAnchor:'modular_connector_1'},cpu_fan:{category:'motherboard',anchor:'fan_header_0',source:'cooler',sourceAnchor:'fan_cable'},pump:{category:'motherboard',anchor:'fan_header_1',source:'cooler',sourceAnchor:'pump_cable'},front_power:{category:'motherboard',anchor:'front_panel',source:'case',sourceAnchor:'front_io_cable'},gpu0:{category:'gpu',anchor:'gpu_power',source:'psu',sourceAnchor:'modular_connector_2'},gpu1:{category:'gpu',anchor:'gpu_power_1',source:'psu',sourceAnchor:'modular_connector_5'}};
export function socketType(s:Session){return product(s.items.find(i=>categoryOf(i)==='motherboard')?.productId||'')?.socket||'AM4';}
export function quarterTurnLatch(s:Session,id:string,target?:string){const i=s.items.find(i=>i.id===id),board=s.items.find(i=>categoryOf(i)==='motherboard');return !!i&&categoryOf(i)==='ssd'&&!!board&&!!getAsset(board.productId).m2Latches?.some(b=>b.target===(target||i.target));}
export function bindingError(s:Session,nodes:string[],anchors:string[]=[]){const b=s.items.find(i=>categoryOf(i)==='motherboard');if(!b)return 'Choose a motherboard first.';const a=getAsset(b.productId);const missing=[...nodes.filter(n=>!a.nodes.some(o=>o.name===n)),...anchors.filter(n=>!a.anchors.some(o=>o.name===n))];return missing.length?'Action unavailable: missing asset bindings '+missing.join(', '):undefined;}
export function planAction(session:Session,intent:Intent):AssemblyAction|string{
 const s=migrateSession(session),after=structuredClone(s),steps:MotionStep[]=[];const step=(label:string,seconds:number,to:Record<string,number>)=>steps.push({label,seconds,to});
 let label='',itemId:string|undefined,target:string|undefined;const am4=socketType(s)==='AM4';
 const open=()=>{step('Release retention lever from catch',.5,{'socket.release':1});step(am4?'Raise AM4 cam lever':'Raise retention lever',.85,{'socket.lever':1});if(!am4)step('Lift the socket load plate',.85,{'socket.plate':1});};
 const close=()=>{const releaseCap=!am4&&(!!installed(s,'cpu')||intent.kind==='install')&&(mechanismValues(s)['socket.cover']||0)<.99;if(!am4)step('Lower load plate over the seated package',.9,{'socket.plate':0,...(releaseCap?{'socket.cover':.25}:{})});step(am4?'Lower AM4 cam lever':'Lower retention lever',.85,{'socket.lever':0});step('Engage lever beneath catch',.5,{'socket.release':0});if(releaseCap)step('Remove the released protective cap',.45,{'socket.cover':1});};
 if(intent.kind==='socket'){
  if(installed(s,'cooler'))return 'Remove the cooler before operating retention.';
  const e=bindingError(s,['cpu_retention_lever_pivot',...(!am4?['cpu_load_plate_pivot','cpu_transport_cover']:[])]);if(e)return e;
  const opening=!s.socketOpen;label=opening?'Open CPU retention':'Close CPU retention';if(opening)open();else close();after.socketOpen=opening;after.cpuLocked=!opening&&!!installed(s,'cpu');after.retention=opening?'open':after.cpuLocked?'locked':'closed';
 }else if(intent.kind==='latch'){
  if(!/^ram_[AB][12]$/.test(intent.target))return 'Unknown memory slot.';
  const slot=intent.target.slice(4),e=bindingError(s,['dimm_'+slot+'_latch_upper'],[intent.target]);if(e)return e;
  if(s.items.some(i=>i.installed&&i.target===intent.target))return 'Use Return to parts tray to release and remove seated memory.';
  const opening=!s.latches.includes(intent.target);label=(opening?'Open ':'Close ')+slot+' latch';step(label,.65,{['latch.'+intent.target]:opening?1:0});after.latches=opening?[...s.latches,intent.target]:s.latches.filter(k=>k!==intent.target);
 }else if(intent.kind==='case'){
  const asset=getAsset(caseAssetId(s));if(!asset?.nodes.some(n=>n.name==='case_side_panel'))return 'Action unavailable: case access panel binding is missing.';
  label=s.caseOpen?'Replace access panels':'Remove access panels';step(s.caseOpen?'Align access panels with chassis':'Release access panel mounts',.6,{caseRelease:s.caseOpen?1:1});step(label,1.1,{case:s.caseOpen?0:1});step('Settle panel mounts',.35,{caseRelease:0});after.caseOpen=!s.caseOpen;
 }else if(intent.kind==='install'){
  const i=s.items.find(i=>i.id===intent.id),t=targets.find(t=>t.id===intent.target);if(!i||!t)return 'Unknown component or target.';
  const reason=installError(s.detail==='standard'?{...s,caseOpen:true}:s,i,t);if(reason)return reason;const cat=categoryOf(i);itemId=i.id;target=t.id;
  const board=s.items.find(x=>categoryOf(x)==='motherboard');const parent=t.parent==='board'?board:s.items.find(x=>categoryOf(x)==='case');
  const anchor=t.parent==='case'&&t.id==='radiator'?'radiator_mount':t.anchor;
  if(!parent||!getAsset(t.parent==='case'?caseAssetId(s):parent.productId).anchors.some(a=>a.name===anchor))return 'Action unavailable: missing installation anchor '+anchor;
  const mating=cat==='gpu'?'pcie_mating':cat==='psu'?'mount_rear':cat==='cooler'?'cold_plate':cat==='radiator'?'mount_origin':cat==='ssd'?'connector_pivot':cat!=='motherboard'?'mating_surface':undefined;
  if(mating&&!getAsset(i.productId).anchors.some(a=>a.name===mating))return 'Action unavailable: missing component binding '+mating;
  if(cat==='ssd'){const e=bindingError(s,[],['m2_screw_'+t.id.slice(-1)]);if(e)return e;}
  if(cat==='gpu'){const e=bindingError(s,['pcie_0_retention_latch']);if(e)return e;}
  if(s.detail==='standard'&&!s.caseOpen&&(t.parent==='case'||installed(s,'motherboard'))){step('Remove case access panels',1.4,{case:1});after.caseOpen=true;}
  if(cat==='cpu'){const e=bindingError(s,['cpu_retention_lever_pivot',...(!am4?['cpu_load_plate_pivot','cpu_transport_cover']:[])]);if(e)return e;if(s.detail==='standard'&&!s.socketOpen)open();}
  if(cat==='ram'){const e=bindingError(s,['dimm_'+t.id.slice(4)+'_latch_upper']);if(e)return e;if(s.detail==='standard')step('Open memory retention',.6,{['latch.'+t.id]:1});}
  if(cat==='gpu'){step('Withdraw required expansion slot covers',.8,{slotCovers:1});step('Release PCIe retention',.6,{gpuLatch:1});}
  if(cat==='ssd'&&getAsset(board!.productId).nodes.some(n=>n.name==='m2_cover_'+t.id.slice(-1)))step('Remove M.2 heatsink / cover',.85,{['m2.'+t.id]:1});
  const bracket=caseAssetId(s)==='case_nr200p'&&(['motherboard','gpu','psu'].includes(cat||'')||cat==='cooler'&&!!installed(s,'motherboard'));if(bracket)step('Remove side mounting bracket for component access',.7,{sideBracket:1});
  label='Install '+(product(i.productId)?.name||'radiator');step('Lift component clear of the bench',.65,{lift:1});if(['motherboard','gpu','psu'].includes(cat||''))step('Move outside the installation opening',.85,{transit:1});step('Align with '+t.label,.95,{approach:1});if(getAsset(i.productId).serviceFanNode)step('Unclip fan for mounting-screw access',.8,{fanAccess:1});step(cat==='ssd'?'Insert M.2 edge at an angle':'Enter keyed mating interface',.85,{insert:1});if(cat==='ssd')step('Lower drive onto standoff',.75,{lower:1});step('Seat component',.4,{seat:1});
  if(cat==='cpu'&&s.detail==='standard')close();
  if(cat==='ram')step('Engage memory retention',.55,{['latch.'+t.id]:0});if(cat==='gpu')step('Engage PCIe retention',.5,{gpuLatch:0});
  const count=fastenerCount(i.productId);
  if(cat==='motherboard'&&count<4)return 'Action unavailable: motherboard mounting anchors are missing.';
  const required=cat==='psu'?Array.from({length:4},(_,n)=>'mount_screw_'+n):cat==='gpu'?['bracket_screw']:cat==='ssd'?['m2_screw']:[];
  if(required.some(n=>!getAsset(i.productId).anchors.some(a=>a.name===n)))return 'Action unavailable: mounting fastener anchor binding is missing.';
  if(['cooler','radiator'].includes(cat||'')&&!getAsset(i.productId).motionBindings?.length)return 'Action unavailable: independent mounting fastener geometry is missing.';
  if(s.detail==='standard'){
   const order=cat==='cooler'&&count===4?[0,3,1,2]:Array.from({length:count},(_,n)=>n);
   if(cat==='cooler'&&i.productId!=='cooler_laminar')for(let pass=1;pass<=3;pass++)for(const n of order)step('Alternate mounting fastener '+(n+1)+' · pass '+pass,.35,{['fastener.'+n]:pass});
   else for(const n of order)step(quarterTurnLatch(s,i.id,t.id)?'Rotate M.2 Q-Latch closed':i.productId==='cooler_laminar'?'Press and lock push pin '+(n+1):'Secure mounting point '+(n+1),.6,{['fastener.'+n]:3});
  }
  if(s.detail==='standard'&&cat==='ssd'&&getAsset(board!.productId).nodes.some(n=>n.name==='m2_cover_'+t.id.slice(-1)))step('Replace M.2 cover',.85,{['m2.'+t.id]:0});
  if(s.detail==='standard'&&getAsset(i.productId).serviceFanNode)step('Reattach fan and engage clips',.8,{fanAccess:0});
  if(bracket)step('Replace side mounting bracket',.7,{sideBracket:0});
  after.items=after.items.map(x=>x.id===i.id?{...x,installed:true,target:t.id,screws:Array(count).fill(s.detail==='standard'?3:0)}:x);
  if(cat==='cpu'){after.cpuLocked=s.detail==='standard';after.socketOpen=s.detail!=='standard';after.retention=after.cpuLocked?'locked':'seated';}
  if(cat==='ram')after.latches=after.latches.filter(k=>k!==t.id);
 }else if(intent.kind==='remove'){
  const i=s.items.find(i=>i.id===intent.id);if(!i||!i.installed)return 'Select an installed component.';const cat=categoryOf(i);itemId=i.id;target=i.target;
  if(cat==='case')return 'The case remains on the bench.';
  if(cat==='motherboard'&&s.items.some(x=>x.installed&&['cpu','cooler','ram','ssd','gpu'].includes(categoryOf(x)||'')))return 'Remove the motherboard components first.';
  if(cat==='cpu'&&installed(s,'cooler'))return 'Remove the cooler first.';
  if(s.connections.length)return 'Disconnect the cables before removing components.';
  label='Remove '+(product(i.productId)?.name||'radiator');if(cat==='cpu'&&!s.socketOpen){if(s.detail==='detailed')return 'Open retention before removing the CPU.';open();}
  if(getAsset(i.productId).serviceFanNode)step('Unclip fan for mounting-screw access',.8,{fanAccess:1});
  for(let n=0;n<i.screws.length;n++){if(i.productId==='cooler_laminar')step('Rotate push pin '+(n+1)+' to release position',.4,{['pushpinRelease.'+n]:1});step('Release mounting point '+(n+1),.4,{['fastener.'+n]:0});}
  if(cat==='ram')step('Release DIMM retention',.65,{['latch.'+i.target]:1});if(cat==='gpu')step('Release PCIe retention',.65,{gpuLatch:1});if(cat==='ssd'&&getAsset(s.items.find(x=>categoryOf(x)==='motherboard')!.productId).nodes.some(n=>n.name==='m2_cover_'+i.target!.slice(-1)))step('Remove M.2 cover',.8,{['m2.'+i.target]:1});
  step('Withdraw along the insertion axis',.9,{withdraw:1});step('Return component to the bench',1.1,{return:1});if(getAsset(i.productId).serviceFanNode)step('Reattach fan on the tray',.8,{fanAccess:0});if(cat==='gpu')step('Replace expansion slot covers',.8,{slotCovers:0});after.items=after.items.map(x=>x.id===i.id?{...x,installed:false,target:undefined,screws:[]}:x);
  if(cat==='cpu'){after.cpuLocked=false;after.socketOpen=true;after.retention='open';after.paste=0;}if(cat==='cooler')after.paste=0;if(cat==='ram'&&i.target)after.latches=[...after.latches,i.target];
 }else if(intent.kind==='tighten'){
  const i=s.items.find(i=>i.id===intent.id);if(!i||!i.installed||i.screws[intent.index]===undefined||i.screws[intent.index]>=3)return 'No loose fastener selected.';
  if(categoryOf(i)==='cooler'&&i.productId!=='cooler_laminar'&&i.screws[intent.index]>Math.min(...i.screws))return 'Alternate to a lower-progress fastener to maintain even pressure.';
  if(i.productId==='cooler_laminar'&&intent.index!==[0,3,1,2].find(n=>i.screws[n]<3))return 'Press the push pins diagonally: 1, 4, 2, then 3.';
  itemId=i.id;const quarter=quarterTurnLatch(s,i.id);const value=i.productId==='cooler_laminar'||quarter?3:i.screws[intent.index]+1;label=quarter?'Rotate M.2 Q-Latch closed':i.productId==='cooler_laminar'?'Lock push pin':'Turn fastener';step(label,.65,{['fastener.'+intent.index]:value});if(categoryOf(i)==='ssd'&&value===3&&getAsset(s.items.find(x=>categoryOf(x)==='motherboard')!.productId).nodes.some(n=>n.name==='m2_cover_'+i.target!.slice(-1)))step('Replace M.2 cover',.85,{['m2.'+i.target]:0});if(getAsset(i.productId).serviceFanNode&&i.screws.every((v,n)=>(n===intent.index?value:v)===3))step('Reattach fan and engage clips',.8,{fanAccess:0});after.items=after.items.map(x=>x.id===i.id?{...x,screws:x.screws.map((v,n)=>n===intent.index?value:v)}:x);
 }else{
  if(!requiredCables(s).includes(intent.cable))return 'Unknown cable for this build.';
  const disconnect=intent.kind==='disconnect';const e=disconnect?(!s.connections.includes(intent.cable)?'Cable is not connected.':undefined):cableError(s,intent.cable,intent.port);if(e)return e;
  const binding=cableBindings[intent.cable],component=s.items.find(i=>categoryOf(i)===binding?.category),source=s.items.find(i=>categoryOf(i)===binding?.source);
  if(!binding||!component||!source||!getAsset(component.productId).anchors.some(a=>a.name===binding.anchor)||!getAsset(source.productId).anchors.some(a=>a.name===binding.sourceAnchor))return 'Action unavailable: connector anchor binding is missing.';
  label=(disconnect?'Disconnect ':'Connect ')+intent.cable;step(disconnect?'Release connector latch':'Align keyed connector',.5,{['cableRelease.'+intent.cable]:1});step(disconnect?'Withdraw plug':'Insert plug into port',.9,{['cable.'+intent.cable]:disconnect?0:1});step(disconnect?'Return cable to tray':'Engage connector latch',.35,{['cableRelease.'+intent.cable]:0});after.connections=disconnect?s.connections.filter(c=>c!==intent.cable):[...s.connections,intent.cable];
 }
 const initial=mechanismValues(s);if(itemId){const i=s.items.find(x=>x.id===itemId);i?.screws.forEach((v,n)=>initial['fastener.'+n]=v);}for(const c of s.connections)initial['cable.'+c]=1;
 return {intent,label,steps,initial,after,elapsed:0,playing:true,itemId,target};
}
export function completedSession(a:AssemblyAction):Session{
 const values=sampleAction({...a,elapsed:duration(a)}).values;
 // Placement/fastener channels belong to an action, not the next component.
 const mechanisms=Object.fromEntries(Object.entries(values).filter(([k])=>k.startsWith('socket.')||k.startsWith('latch.')||k.startsWith('m2.')||k==='case'||k==='gpuLatch'||k==='slotCovers'||k==='fanAccess'));
 return {...migrateSession(a.after),mechanisms};
}
