import {product} from './products';

import {getAsset} from '../assets/catalogue';

import {targets,type Session,type Instance,type Target} from './types';

export const categoryOf=(i:Instance)=>i.productId==='cooler_le520_radiator'?'radiator':product(i.productId)?.category;

export const installed=(s:Session,cat:string)=>s.items.find(i=>categoryOf(i)===cat&&i.installed);

export function availableTargets(s:Session){

 const board=s.items.find(i=>categoryOf(i)==='motherboard');const a=board&&getAsset(board.productId);

 return targets.filter(t=>t.parent==='case'||a?.anchors.some(x=>x.name===t.anchor));

}

export function installError(s:Session,item:Instance,target:Target):string|undefined{

 const cat=categoryOf(item);

 if(!availableTargets(s).some(t=>t.id===target.id))return 'This installation point is not present on the selected motherboard.';

 if(!s.caseOpen&&(target.parent==='case'||installed(s,'motherboard')))return 'Remove the case access panels before working inside the chassis.';
 if(item.installed)return 'This component is already installed. Remove it before moving it.';

 if(cat!==target.category)return `${target.label} cannot accept this component. Choose its matching installation point.`;

 if(item.turns%4!==0)return 'Orientation does not match the key/alignment mark. Press R to rotate the loose component.';

 if(s.items.some(i=>i.installed&&i.target===target.id))return `${target.label} is occupied.`;

 if(s.detail==='detailed'&&cat==='cpu'&&!s.socketOpen)return 'Open the CPU retention mechanism before seating the processor.';

 if(s.detail==='detailed'&&cat==='ram'&&!s.latches.includes(target.id))return 'Open this DIMM latch before inserting the memory module.';

 if(cat==='cooler'){

  if(!installed(s,'cpu'))return 'Seat the CPU before installing its cooler.';

  if(!s.cpuLocked)return 'Lock the CPU retention mechanism before mounting the cooler.';

  if(s.detail==='detailed'&&s.paste<1&&!product(item.productId).preapplied)return 'Apply thermal paste with the paste tool before mounting this cooler.';

 }

 if(cat==='ssd'&&target.id==='ssd1'&&s.items.some(i=>i.productId==='mb_b550i_aorus'&&i.installed))return 'Install the reverse-side M.2 drive before mounting this motherboard in the case.';
 if(cat==='gpu'&&!installed(s,'motherboard'))return 'Mount the motherboard in the case before securing the graphics card.';

 if(cat==='radiator'&&!installed(s,'cooler'))return 'Mount the AIO pump/block before its radiator.';

 return undefined;

}

export const requiredCables=(s:Session)=>{

 const gpu=s.items.find(i=>categoryOf(i)==='gpu');const aio=s.items.some(i=>i.productId==='cooler_le520');

 return ['atx24','eps8','gpu0',...(gpu?.productId==='gpu_rx7800xt'?['gpu1']:[]),'cpu_fan','front_power',...(aio?['pump']:[])];

};

export const cableLabel:Record<string,string>={atx24:'24-pin motherboard power',eps8:'EPS CPU power',gpu0:'GPU power',gpu1:'GPU second 8-pin',cpu_fan:'CPU / radiator fan',pump:'AIO pump power',front_power:'Case power switch'};

export function cableError(s:Session,cable:string,port:string){

 if(cable!==port)return 'Connector key/type does not match this port. EPS CPU and PCIe GPU plugs are not interchangeable.';

 if(s.connections.includes(cable))return 'That connection is already complete.';

 if(['atx24','eps8','gpu0','gpu1'].includes(cable)&&!installed(s,'psu'))return 'Install the power supply before connecting its cable set.';

 if(['atx24','eps8','front_power'].includes(cable)&&!installed(s,'motherboard'))return 'Mount the motherboard before wiring the case.';

 if(cable.startsWith('gpu')&&!installed(s,'gpu'))return 'Install the graphics card before connecting GPU power.';

 if(['cpu_fan','pump'].includes(cable)&&!installed(s,'cooler'))return 'Install the cooler before connecting fan/pump power.';

 return undefined;

}

export function postIssues(s:Session):string[]{

 const issues:string[]=[];

 for(const i of s.items){if(categoryOf(i)==='case')continue;if(!i.installed)issues.push(`${categoryOf(i)} is not installed.`);if(s.detail==='detailed'&&i.installed&&i.screws.some(n=>n<3))issues.push(`${categoryOf(i)} has loose fasteners.`);}

 if(!s.cpuLocked)issues.push('CPU retention is not locked.');

 for(const cable of requiredCables(s))if(!s.connections.includes(cable))issues.push(`${cableLabel[cable]} is disconnected.`);

 return issues;

}

export function lessons(s:Session){

 const installedCount=s.items.filter(i=>i.installed).length;

 return [

 {title:'Prepare the processor socket',done:s.socketOpen||s.cpuLocked,why:'Release the retention mechanism so the package can seat without force.'},

 {title:'Seat and lock the processor',done:!!installed(s,'cpu')&&s.cpuLocked,why:'Match the keyed corners. The retention mechanism applies the intended contact pressure.'},

 {title:'Install memory and storage',done:s.items.filter(i=>['ram','ssd'].includes(categoryOf(i)||'')).every(i=>i.installed),why:'Use A2 and B2 first on four-slot boards. Key notches prevent the wrong orientation.'},

 {title:'Mount the cooling assembly',done:!!installed(s,'cooler')&&(!s.items.some(i=>categoryOf(i)==='radiator')||!!installed(s,'radiator')),why:'Use the correct socket mounting kit and thermal interface. Keep AIO hoses clear of memory.'},

 {title:'Secure components in the case',done:installedCount===s.items.length&&s.items.every(i=>i.screws.every(n=>n===3)),why:'Use the correct standoffs and fasteners; never bend the motherboard to fit.'},

 {title:'Connect power and controls',done:requiredCables(s).every(c=>s.connections.includes(c)),why:'Use only the cable set belonging to this PSU. Connect CPU, GPU, fan/pump and case power correctly.'},

 {title:'Inspect and power on',done:postIssues(s).length===0,why:'POST checks assembly requirements. It does not measure actual temperatures or real hardware performance.'}

 ];

}



export function memoryStatus(s:Session){const modules=s.items.filter(i=>categoryOf(i)==='ram'&&i.installed);const total=modules.reduce((n,i)=>n+(product(i.productId).capacity||0),0);const channels=new Set(modules.map(i=>i.target?.split('_')[1]?.[0]));return `${total} GB seated · ${channels.size===2?'dual channel':channels.size===1?'single channel':'no modules'}`;}
