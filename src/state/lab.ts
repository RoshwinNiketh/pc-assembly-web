import {BOOT_DURATION} from '../domain/boot';
import {create} from 'zustand';
import {persist,createJSONStorage} from 'zustand/middleware';
import {product,presets} from '../domain/products';
import {checkCart,type Cart} from '../domain/compatibility';
import {emptySession,targets,type Session,type Instance,type Detail,type Guidance} from '../domain/types';
import {categoryOf,postIssues,requiredCables} from '../domain/assembly';
import {planAction,sampleAction,duration,completedSession,migrateSession,fastenerCount,type Intent,type AssemblyAction} from '../domain/motion';
import type {Vec3} from '../assets/catalogue';
const memoryStorage={getItem:(_key:string)=>null,setItem:(_key:string,_value:string)=>{},removeItem:(_key:string)=>{}};
const browserStorage=()=>{if(typeof window==='undefined')return memoryStorage;let previous='';return {getItem:(key:string)=>localStorage.getItem(key),setItem:(key:string,value:string)=>{if(value!==previous){localStorage.setItem(key,value);previous=value;}},removeItem:(key:string)=>localStorage.removeItem(key)};};
export type Stage='cart'|'mode'|'workspace'|'results';
interface LabState {
 cart:Cart;stage:Stage;session:Session;coolingAcknowledged:boolean;selected:string;message:string;postPassed:boolean;boot:number|null;powerOff:()=>void;action:AssemblyAction|null;
 setCart:(id:string,n:number)=>void;preset:(name:string)=>void;setStage:(s:Stage)=>void;setModes:(d:Detail,g:Guidance)=>void;start:()=>void;select:(id:string)=>void;move:(id:string,p:Vec3)=>void;rotate:(id:string)=>void;install:(id:string,t:string)=>void;remove:(id:string)=>void;casePanel:()=>void;socket:()=>void;latch:(id:string)=>void;paste:(p:number)=>void;tighten:(id:string,n:number)=>void;connect:(c:string,p:string)=>void;disconnect:(c:string)=>void;post:()=>void;acknowledge:(v:boolean)=>void;replace:(data:unknown)=>string|undefined;
 request:(intent:Intent,manual?:boolean)=>void;advance:(seconds:number)=>void;seek:(progress:number)=>void;pause:()=>void;resume:()=>void;cancel:()=>void;exportSession:()=>Session;
}
export const useLab=create<LabState>()(persist((set,get)=>({
 cart:{},stage:'cart',session:emptySession(),selected:'',message:'Choose parts or begin with a researched build.',postPassed:false,coolingAcknowledged:false,action:null,boot:null,
 setCart:(id,n)=>{if(!product(id)||get().action)return;set(s=>({cart:{...s.cart,[id]:Math.max(0,Math.min(n,product(id).category==='ram'?4:product(id).category==='ssd'?2:1))},stage:'cart'}));},
 preset:name=>set({cart:{...presets[name]},stage:'cart',coolingAcknowledged:false,action:null,boot:null,postPassed:false}),acknowledge:coolingAcknowledged=>set({coolingAcknowledged}),
 setStage:stage=>{get().cancel();set({stage,boot:null,postPassed:stage==='results'?get().postPassed:false});},setModes:(detail,guidance)=>{if(!get().action)set(s=>({session:{...s.session,detail,guidance}}));},
 start:()=>{const state=get();if(checkCart(state.cart,state.coolingAcknowledged).some(x=>x.level==='error')){set({stage:'cart',message:'Resolve cart conflicts first.'});return;}
  const items:Instance[]=[];let index=0;for(const [id,qty] of Object.entries(state.cart))for(let n=0;n<qty;n++){const cat=product(id)?.category;if(!cat)continue;items.push({id:`${id}:${n}`,productId:id,position:cat==='case'?[.65,.045,.05]:[-.82+(index%4)*.29,.065,-.44+Math.floor(index/4)*.43],turns:0,installed:cat==='case',screws:[]});if(cat!=='case')index++;}
  if(items.some(i=>i.productId==='cooler_le520'))items.push({id:'radiator:0',productId:'cooler_le520_radiator',position:[-.5,.065,.48],turns:0,installed:false,screws:[]});
  set({session:{...emptySession(),items,detail:state.session.detail,guidance:state.session.guidance},action:null,stage:'workspace',selected:items.find(i=>categoryOf(i)==='motherboard')?.id||'',message:'Select a part to place it. Open the case before mounting components inside.',postPassed:false,boot:null});
 },
 select:selected=>set({selected}),move:(id,position)=>{if(!get().action)set(s=>({session:{...s.session,items:s.session.items.map(i=>i.id===id&&!i.installed?{...i,position}:i)}}));},
 rotate:id=>{if(!get().action)set(s=>({session:{...s.session,items:s.session.items.map(i=>i.id===id&&!i.installed?{...i,turns:(i.turns+1)%4}:i)},message:'Rotated 90°. Match the keyed orientation.'}));},
 request:(intent,manual=false)=>{if(get().boot!==null){set({message:'Power off before changing the assembly.'});return;}if(get().action){set({message:'Finish or cancel the current action first.'});return;}const result=planAction(get().session,intent);if(typeof result==='string'){set(s=>({message:result,session:{...s.session,errors:[...s.session.errors,{id:s.session.errors.length+1,message:result,at:new Date().toISOString()}]}}));return;}set({action:{...result,playing:!manual},message:result.label});},
 advance:seconds=>{const b=get().boot;if(b!==null){if(Number.isFinite(seconds)&&seconds>0&&b<BOOT_DURATION){const next=Math.min(BOOT_DURATION,b+seconds);set({boot:next,postPassed:next>=BOOT_DURATION});}return;}const a=get().action;if(!a||!a.playing||!Number.isFinite(seconds)||seconds<=0)return;const next={...a,elapsed:Math.min(duration(a),a.elapsed+seconds)};if(next.elapsed>=duration(a)-1e-9)set({session:completedSession(next),action:null,message:a.label+' — complete.'});else set({action:next});},
 seek:progress=>{const a=get().action;if(!a||!Number.isFinite(progress))return;const next={...a,elapsed:Math.max(0,Math.min(1,progress))*duration(a),playing:false};if(progress>=1)set({session:completedSession(next),action:null,message:a.label+' — complete.'});else set({action:next});},
 pause:()=>set(s=>s.action?{action:{...s.action,playing:false}}:{}),resume:()=>set(s=>s.action?{action:{...s.action,playing:true}}:{}),
 cancel:()=>{const a=get().action;if(!a)return;const mechanical=['socket','latch'].includes(a.intent.kind);if(mechanical&&a.elapsed>0){const sampled=sampleAction(a).values;const mechanisms=Object.fromEntries(Object.entries(sampled).filter(([k])=>k.startsWith('socket.')||k.startsWith('latch.')));set(s=>({session:{...s.session,mechanisms:{...s.session.mechanisms,...mechanisms},...(a.intent.kind==='socket'?{socketOpen:false,cpuLocked:false,retention:'released' as const}:{latches:s.session.latches.filter(k=>a.intent.kind!=='latch'||k!==a.intent.target)})},action:null,message:'Mechanism paused in place. Complete its operation before inserting parts.'}));}else set({action:null,message:'Action cancelled. Last valid assembly state restored.'});},
 exportSession:()=>{get().cancel();const {cart,session}=get();const counts=Object.fromEntries(Object.keys(cart).map(id=>[id,session.items.filter(i=>i.productId===id).length]));const matches=Object.entries(cart).every(([id,n])=>n===counts[id]);return structuredClone(matches?session:{...emptySession(),detail:session.detail,guidance:session.guidance});},
 install:(id,target)=>get().request({kind:'install',id,target}),remove:id=>get().request({kind:'remove',id}),casePanel:()=>get().request({kind:'case'}),socket:()=>get().request({kind:'socket'}),latch:target=>get().request({kind:'latch',target}),tighten:(id,index)=>get().request({kind:'tighten',id,index}),connect:(cable,port)=>get().request({kind:'connect',cable,port}),disconnect:cable=>get().request({kind:'disconnect',cable,port:cable}),
 paste:p=>{const s=get().session;if(get().action)return;const cooler=s.items.find(i=>categoryOf(i)==='cooler');if(cooler&&product(cooler.productId).preapplied){set({message:'The cooler has pre-applied paste.'});return;}if(!s.cpuLocked||s.retention==='released'||s.items.some(i=>categoryOf(i)==='cooler'&&i.installed)){set({message:'Paste requires a locked CPU without a cooler.'});return;}set({session:{...s,paste:Math.min(1,Math.max(0,p))},message:p>=1?'Paste applied.':'Applying thermal paste…'});},
 post:()=>{const s=get();if(s.action){set({message:'Complete the current assembly action before POST.'});return;}if(s.boot!==null)return;const issues=postIssues(s.session);set(issues.length?{boot:null,postPassed:false,stage:'results',message:'POST stopped: inspect assembly faults.'}:{boot:0,postPassed:false,stage:'workspace',selected:'',message:'Assembly checks passed. Connecting your display and starting the PC...'});},
 powerOff:()=>set({boot:null,postPassed:false,message:'PC powered off. You can continue working on the assembly.'}),
 replace:data=>{const reason=validateSave(data);if(reason)return reason;const d=data as SaveFile;set({cart:d.cart,session:migrateSession(d.session),coolingAcknowledged:d.coolingAcknowledged,stage:d.session.items.length?'workspace':'cart',selected:'',action:null,boot:null,postPassed:false,message:'Project imported.'});return undefined;}
}),{name:'pc-labz-build-v1',storage:createJSONStorage(browserStorage),partialize:s=>({cart:s.cart,stage:s.stage,session:s.session,coolingAcknowledged:s.coolingAcknowledged}),version:2,migrate:(saved)=>{const p=saved as Partial<LabState>;return {...p,session:migrateSession(p.session||emptySession())};}}));
export interface SaveFile {format:'pc-labz';version:1|2;cart:Cart;session:Session;coolingAcknowledged:boolean;notes:Record<string,string>;}
export function validateSave(data:unknown):string|undefined{
 if(!data||typeof data!=='object')return 'Not a PC Labz project.';const d=data as SaveFile;
 if(d.format!=='pc-labz'||![1,2].includes(d.version))return 'Unsupported project format/version.';
 if(!d.cart||typeof d.cart!=='object'||!d.session||!Array.isArray(d.session.items))return 'Project is missing cart or session data.';
 for(const [id,n] of Object.entries(d.cart))if(!product(id)||!Number.isInteger(n)||n<0||n>4)return `Unknown product or invalid quantity: ${id}`;
 const s=d.session;if(!['standard','detailed'].includes(s.detail)||!['guided','free'].includes(s.guidance)||!Array.isArray(s.connections)||!Array.isArray(s.errors)||!Array.isArray(s.latches)||!Number.isFinite(s.paste)||s.paste<0||s.paste>1)return 'Invalid assembly state.';
 if(d.version===2&&(!['closed','released','open','seated','locked'].includes(s.retention)||!s.mechanisms||typeof s.mechanisms!=='object'||Object.entries(s.mechanisms).some(([k,v])=>!(/^(socket\.(lever|plate|release|cover)|latch\.ram_[AB][12]|m2\.ssd[01]|case|gpuLatch|slotCovers|fanAccess)$/.test(k))||!Number.isFinite(v)||v<0||v>1)))return 'Invalid mechanism state.';
 const seen=new Set<string>();for(const i of s.items){if(!product(i.productId)&&i.productId!=='cooler_le520_radiator')return `Asset unavailable: ${i.productId}`;if(typeof i.id!=='string'||seen.has(i.id)||!Array.isArray(i.position)||i.position.length!==3||i.position.some(n=>!Number.isFinite(n)||Math.abs(n)>10)||!Number.isInteger(i.turns)||i.turns<0||i.turns>3||typeof i.installed!=='boolean'||!Array.isArray(i.screws)||i.screws.some(n=>!Number.isInteger(n)||n<0||n>3))return 'Invalid component transform or fastener data.';seen.add(i.id);}
 if(typeof d.coolingAcknowledged!=='boolean'||typeof s.caseOpen!=='boolean'||typeof s.socketOpen!=='boolean'||typeof s.cpuLocked!=='boolean')return 'Invalid project flags.';
 const validTargets=new Set(targets.map(t=>t.id));
 if(s.items.some(i=>i.target&&!validTargets.has(i.target))||s.latches.some(t=>!/^ram_[AB][12]$/.test(t)))return 'Invalid installation target.';
 if(s.items.some(i=>i.installed&&categoryOf(i)!=='case'&&(!i.target||targets.find(t=>t.id===i.target)?.category!==categoryOf(i))))return 'Installed component has an invalid target.';
 if(s.cpuLocked&&(!s.items.some(i=>categoryOf(i)==='cpu'&&i.installed)||s.socketOpen))return 'Invalid CPU retention state.';
 if(d.version===2&&s.items.some(i=>i.installed&&i.screws.length!==fastenerCount(i.productId)))return 'Invalid mounting fastener count.';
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

