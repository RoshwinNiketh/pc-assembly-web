import {categories,product,type Category,type Product} from './products';
export type Cart=Record<string,number>;
export interface RuleResult {code:string;level:'error'|'warning';message:string;}
export const cartProducts=(cart:Cart)=>Object.entries(cart).filter(([,n])=>n>0).map(([id,qty])=>({p:product(id),qty})).filter(x=>x.p);
export function checkCart(cart:Cart, coolingAcknowledged=false):RuleResult[]{
 const results:RuleResult[]=[];const rows=cartProducts(cart);
 const by=(c:Category):Product|undefined=>rows.find(x=>x.p.category===c)?.p;
 const fail=(code:string,message:string)=>results.push({code,level:'error',message});
 for(const c of categories){const n=rows.filter(x=>x.p.category===c).reduce((n,x)=>n+x.qty,0);if(!n)fail('missing-'+c,`Choose ${c==='ram'?'at least one memory module':`a ${c}`}.`);if(!['ram','ssd'].includes(c)&&n>1)fail('duplicate-'+c,`Use one ${c} per build.`);}
 const board=by('motherboard'),cpu=by('cpu'),cooler=by('cooler'),box=by('case'),gpu=by('gpu'),psu=by('psu');
 if(cpu&&board&&cpu.socket!==board.socket)fail('socket',`${cpu.name} requires ${cpu.socket}; ${board.name} uses ${board.socket}.`);
 if(board){const ram=rows.filter(x=>x.p.category==='ram');if(ram.some(x=>x.p.ram!==board.ram))fail('ram-generation',`${board.name} accepts ${board.ram} memory only.`);if(ram.reduce((s,x)=>s+x.qty,0)>(board.slots||0))fail('ram-count',`This board has ${board.slots} DIMM slots.`);if(rows.filter(x=>x.p.category==='ssd').reduce((s,x)=>s+x.qty,0)>2)fail('ssd-count','This lesson supports up to two M.2 drives.');}
 if(box&&board&&box.form==='ITX'&&board.form!=='ITX')fail('board-fit','The original NR200P requires Mini-ITX/Mini-DTX. Select the B550I AORUS board.');
 if(box&&psu&&box.form==='ITX'&&psu.form!=='SFX')fail('psu-fit','This NR200P lesson uses the factory SFX bracket. Select SF750; no ATX adapter is modeled.');
 if(cooler&&cpu&&!cooler.sockets?.includes(cpu.socket||''))fail('cooler-socket','Cooler mounting kit does not support this CPU socket.');
 if(cooler&&box&&(cooler.height||0)>(box.height||0))fail('cooler-height',`${cooler.name} is ${cooler.height} mm tall; this case configuration allows ${box.height} mm.`);
 if(cooler?.id==='cooler_laminar'&&cpu&&cpu.id!=='cpu_i5_14400')fail('rm1-thermal','RM1 is documented for 65 W Intel processors. Select the documented boxed i5-14400 pairing, not an unlocked K-series CPU.');
 if(cooler?.id==='cooler_le520'&&box?.id==='case_nr200p')fail('aio-layout','NR200P has no validated LE520 mount/route in this lesson. Choose Assassin X 120 or LANCOOL 216.');
 if(cpu?.id==='cpu_i9_14900k'&&(cooler?.id!=='cooler_le520'||!coolingAcknowledged))fail('i9-cooling','i9 requires the LE520 and explicit acknowledgement that cooling under unrestricted load is not certified.');
 if(gpu&&box&&(gpu.length||0)>(box.length||0))fail('gpu-length','Graphics card exceeds case length clearance.');
 if(gpu&&psu&&(psu.watts||0)<(gpu.minPsu||0))fail('psu-watts',`GPU manufacturer guidance calls for at least ${gpu.minPsu} W system power; selected PSU is ${psu.watts} W.`);
 if(box?.id==='case_nr200p'&&gpu?.id==='gpu_rtx4090')fail('gpu-cable-clearance','RTX 4090 power-cable/side-panel clearance is not validated in this NR200P configuration.');
 if(board)results.push({code:'firmware',level:'warning',message:'Lesson assumes CPU-supporting BIOS and default JEDEC memory settings. XMP/EXPO and firmware updates are not simulated.'});
 if(cpu?.id==='cpu_i9_14900k'&&coolingAcknowledged)results.push({code:'thermal-review',level:'warning',message:'Cooling performance is not certified. POST is an assembly lesson, not a thermal stress test.'});
 return results;
}
