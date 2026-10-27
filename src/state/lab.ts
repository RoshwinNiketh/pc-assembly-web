import {create} from 'zustand';
import {persist,createJSONStorage} from 'zustand/middleware';
const memoryStorage={getItem:(_key:string)=>null,setItem:(_key:string,_value:string)=>{},removeItem:(_key:string)=>{}};
import {product,presets} from '../domain/products';
import {checkCart,type Cart} from '../domain/compatibility';
import {emptySession,type Session,type Instance,type Detail,type Guidance,targets} from '../domain/types';
import {installError,categoryOf,cableError,postIssues,requiredCables} from '../domain/assembly';
import type {Vec3} from '../assets/catalogue';
export type Stage='cart'|'mode'|'workspace'|'results';
interface LabState {cart:Cart;stage:Stage;session:Session;coolingAcknowledged:boolean;selected:string;message:string;postPassed:boolean;setCart:(id:string,n:number)=>void;preset:(name:string)=>void;setStage:(s:Stage)=>void;setModes:(d:Detail,g:Guidance)=>void;start:()=>void;select:(id:string)=>void;move:(id:string,p:Vec3)=>void;rotate:(id:string)=>void;install:(id:string,t:string)=>void;remove:(id:string)=>void;casePanel:()=>void;socket:()=>void;latch:(id:string)=>void;paste:(p:number)=>void;tighten:(id:string,n:number)=>void;connect:(c:string,p:string)=>void;post:()=>void;acknowledge:(v:boolean)=>void;replace:(data:unknown)=>string|undefined;}
const err=(session:Session,message:string):Session=>({...session,errors:[...session.errors,{id:session.errors.length+1,message,at:new Date().toISOString()}]});
export const useLab=create<LabState>()(persist((set,get)=>({cart:{},stage:'cart',session:emptySession(),selected:'',message:'Choose parts or begin with a researched build.',postPassed:false,coolingAcknowledged:false,
 setCart:(id,n)=>{if(!product(id))return;set(s=>({cart:{...s.cart,[id]:Math.max(0,Math.min(n,product(id).category==='ram'?4:product(id).category==='ssd'?2:1))},stage:'cart'}));},
 preset:name=>set({cart:{...presets[name]},stage:'cart',coolingAcknowledged:false}),
 acknowledge:coolingAcknowledged=>set({coolingAcknowledged}),
 setStage:stage=>set({stage}),setModes:(detail,guidance)=>set(s=>({session:{...s.session,detail,guidance}})),
 start:()=>{const state=get();if(checkCart(state.cart,state.coolingAcknowledged).some(x=>x.level==='error')){set({stage:'cart',message:'Resolve cart conflicts first.'});return;}
 const items:Instance[]=[];let index=0;for(const [id,qty]of Object.entries(state.cart)){for(let n=0;n<qty;n++){const cat=product(id)?.category;if(!cat)continue;items.push({id:`${id}:${n}`,productId:id,position:cat==='case'?[.65,.045,.05]:[-.82+(index%4)*.29,.065,-.44+Math.floor(index/4)*.43],turns:0,installed:cat==='case',screws:[]});if(cat!=='case')index++;}}
 if(items.some(i=>i.productId==='cooler_le520'))items.push({id:'radiator:0',productId:'cooler_le520_radiator',position:[-.5,.065,.48],turns:0,installed:false,screws:[]});
 set({session:{...emptySession(),items,detail:state.session.detail,guidance:state.session.guidance,caseOpen:state.session.detail==='standard'},stage:'workspace',selected:items.find(i=>categoryOf(i)==='motherboard')?.id||'',message:'Select a part. Drag it to a glowing target, or use the Install controls.',postPassed:false});},
 select:selected=>set({selected}),
 move:(id,position)=>set(s=>({session:{...s.session,items:s.session.items.map(i=>i.id===id&&!i.installed?{...i,position}:i)}})),
 rotate:id=>set(s=>({session:{...s.session,items:s.session.items.map(i=>i.id===id&&!i.installed?{...i,turns:(i.turns+1)%4}:i)},message:'Rotated 90°. Keyed orientation must match before seating.'})),
 install:(id,t)=>set(s=>{const i=s.session.items.find(i=>i.id===id),target=targets.find(x=>x.id===t);if(!i||!target)return {};const reason=installError(s.session,i,target);if(reason)return {session:err(s.session,reason),message:reason};const cat=categoryOf(i);const count=cat==='motherboard'?4:cat==='cooler'?(['cooler_le520','cooler_laminar'].includes(i.productId)?4:2):cat==='psu'?4:cat==='gpu'||cat==='ssd'?1:cat==='radiator'?4:0;
 return {session:{...s.session,cpuLocked:cat==='cpu'&&s.session.detail==='standard'?true:s.session.cpuLocked,latches:cat==='ram'?s.session.latches.filter(x=>x!==t):s.session.latches,items:s.session.items.map(x=>x.id===id?{...x,installed:true,target:t,screws:Array(count).fill(s.session.detail==='standard'?3:0)}:x)},message:`${target.label}: seated${s.session.detail==='detailed'&&count?' — tighten the highlighted fasteners.':'.'}`};}),
 remove:id=>set(s=>{const item=s.session.items.find(i=>i.id===id);if(!item)return{};const cat=categoryOf(item);if(cat==='case')return{message:'The case remains on the workbench.'};if(cat==='motherboard'&&s.session.items.some(i=>i.installed&&['cpu','cooler','ram','ssd','gpu'].includes(categoryOf(i)||'')))return{message:'Remove the components from the motherboard before returning it to the tray.'};if(cat==='cpu'&&s.session.items.some(i=>i.installed&&categoryOf(i)==='cooler'))return{message:'Remove the cooler before removing the processor.'};return {session:{...s.session,connections:[],cpuLocked:cat==='cpu'?false:s.session.cpuLocked,paste:cat==='cpu'||cat==='cooler'?0:s.session.paste,items:s.session.items.map(i=>i.id===id?{...i,installed:false,target:undefined,screws:[]}:i)},message:'Returned to its tray position. Wiring reset for reassembly.'};}),
 casePanel:()=>set(s=>({session:{...s.session,caseOpen:!s.session.caseOpen},message:s.session.caseOpen?'Case panels closed.':'Case access panels removed.'})),
 socket:()=>set(s=>{if(s.session.items.some(i=>i.installed&&categoryOf(i)==='cooler'))return {message:'Remove the cooler before operating CPU retention.'};const seated=s.session.items.some(i=>i.installed&&categoryOf(i)==='cpu');return {session:{...s.session,socketOpen:!s.session.socketOpen,cpuLocked:seated&&s.session.socketOpen},message:s.session.socketOpen?'Retention closed.':'Retention opened.'};}),
 latch:id=>set(s=>({session:{...s.session,latches:s.session.latches.includes(id)?s.session.latches.filter(x=>x!==id):[...s.session.latches,id]},message:'DIMM latch toggled.'})),
 paste:p=>set(s=>{const cooler=s.session.items.find(i=>categoryOf(i)==='cooler');if(cooler&&product(cooler.productId).preapplied)return {message:'The selected cooler has pre-applied paste. Do not add another layer.'};if(!s.session.cpuLocked||s.session.items.some(i=>categoryOf(i)==='cooler'&&i.installed))return{message:'Paste requires a locked CPU with no cooler installed.'};return{session:{...s.session,paste:Math.min(1,Math.max(0,p))},message:p>=1?'Thermal paste applied. Mount the cooler.':'Applying thermal paste…'};}),
 tighten:(id,n)=>set(s=>{const i=s.session.items.find(i=>i.id===id);if(!i||!i.installed||i.screws[n]===undefined||i.screws[n]>=3)return{};if(categoryOf(i)==='cooler'&&i.productId!=='cooler_laminar'&&i.screws[n]>Math.min(...i.screws)){const message='Tighten the opposite/lower-progress fastener before another turn. Keep mounting pressure even.';return{session:err(s.session,message),message};}return{session:{...s.session,items:s.session.items.map(x=>x.id===id?{...x,screws:x.screws.map((v,k)=>k===n?(i.productId==='cooler_laminar'?3:v+1):v)}:x)},message:i.productId==='cooler_laminar'?`Push pin ${n+1} locked.`:`Fastener ${n+1}: ${i.screws[n]+1}/3 training turns.`};}),
 connect:(c,p)=>set(s=>{const reason=cableError(s.session,c,p);return reason?{session:err(s.session,reason),message:reason}:{session:{...s.session,connections:[...s.session.connections,c]},message:'Connection seated. Cable routed automatically.'};}),
 post:()=>set(s=>{const issues=postIssues(s.session);return{postPassed:!issues.length,stage:'results',message:issues.length?'POST stopped: inspect the reported assembly faults.':'Assembly POST passed.'};}),
 replace:data=>{const reason=validateSave(data);if(reason)return reason;const d=data as SaveFile;set({cart:d.cart,session:d.session,coolingAcknowledged:d.coolingAcknowledged,stage:d.session.items.length?'workspace':'cart',selected:'',message:'Saved project imported.'});return undefined;}
}),{name:'pc-labz-build-v1',storage:createJSONStorage(()=>typeof window==='undefined'?memoryStorage:localStorage),partialize:s=>({cart:s.cart,stage:s.stage,session:s.session,coolingAcknowledged:s.coolingAcknowledged}),version:1}));
export interface SaveFile {format:'pc-labz';version:1;cart:Cart;session:Session;coolingAcknowledged:boolean;notes:Record<string,string>;}
export function validateSave(data:unknown):string|undefined{
 if(!data||typeof data!=='object')return 'Not a PC Labz project.';const d=data as SaveFile;
 if(d.format!=='pc-labz'||d.version!==1)return 'Unsupported project format/version.';
 if(!d.cart||typeof d.cart!=='object'||!d.session||!Array.isArray(d.session.items))return 'Project is missing cart or session data.';
 for(const [id,n] of Object.entries(d.cart))if(!product(id)||!Number.isInteger(n)||n<0||n>4)return `Unknown product or invalid quantity: ${id}`;
 const s=d.session;if(!['standard','detailed'].includes(s.detail)||!['guided','free'].includes(s.guidance)||!Array.isArray(s.connections)||!Array.isArray(s.errors)||!Array.isArray(s.latches)||!Number.isFinite(s.paste)||s.paste<0||s.paste>1)return 'Invalid assembly state.';
 const seen=new Set<string>();for(const i of s.items){if(!product(i.productId)&&i.productId!=='cooler_le520_radiator')return `Asset unavailable: ${i.productId}`;if(typeof i.id!=='string'||seen.has(i.id)||!Array.isArray(i.position)||i.position.length!==3||i.position.some(n=>!Number.isFinite(n)||Math.abs(n)>10)||!Number.isInteger(i.turns)||i.turns<0||i.turns>3||typeof i.installed!=='boolean'||!Array.isArray(i.screws)||i.screws.some(n=>!Number.isInteger(n)||n<0||n>3))return 'Invalid component transform or fastener data.';seen.add(i.id);}
 if(typeof d.coolingAcknowledged!=='boolean'||typeof s.caseOpen!=='boolean'||typeof s.socketOpen!=='boolean'||typeof s.cpuLocked!=='boolean')return 'Invalid project flags.';
 const validTargets=new Set(targets.map(t=>t.id));
 if(s.items.some(i=>i.target&&!validTargets.has(i.target))||s.latches.some(t=>!/^ram_[AB][12]$/.test(t)))return 'Invalid installation target.';
 if(s.connections.some(c=>!requiredCables(s).includes(c))||new Set(s.connections).size!==s.connections.length)return 'Invalid cable data.';
 if(s.errors.some(e=>!Number.isInteger(e.id)||typeof e.message!=='string'||e.message.length>2000||typeof e.at!=='string'))return 'Invalid error history.';
 if(s.items.length){
  if(checkCart(d.cart,d.coolingAcknowledged).some(r=>r.level==='error'))return 'Saved workspace has incompatible parts.';
  const counts:Record<string,number>={};for(const i of s.items)counts[i.productId]=(counts[i.productId]||0)+1;
  for(const [id,n] of Object.entries(d.cart))if(n!==(counts[id]||0))return 'Saved components do not match the cart.';
  if((counts.cooler_le520_radiator||0)!==(d.cart.cooler_le520?1:0))return 'Saved AIO assembly is incomplete.';
  const occupied=s.items.filter(i=>i.installed&&i.target).map(i=>i.target);if(new Set(occupied).size!==occupied.length)return 'Multiple parts occupy the same target.';
 }
 return undefined;
}

