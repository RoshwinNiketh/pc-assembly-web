import test from 'node:test';
import assert from 'node:assert/strict';
import {checkCart} from './compatibility';
import {presets} from './products';
import {useLab,validateSave} from '../state/lab';
import {categoryOf,availableTargets,requiredCables,postIssues} from './assembly';
import {emptySession} from './types';
const store=()=>useLab.getState();
function begin(name:string,detail:'standard'|'detailed'='standard',board?:string){store().preset(name);if(board){store().setCart('mb_b550i_aorus',0);store().setCart(board,1);store().setCart('case_nr200p',0);store().setCart('case_lancool_216',1);store().setCart('psu_sf750',0);store().setCart('psu_rm650e',1);}store().setModes(detail,'guided');store().start();}
function finish(){let n=0;while(store().action&&n++<1000)store().advance(.1);assert.equal(store().action,null);}
function complete(name:string,detail:'standard'|'detailed',board?:string){
 begin(name,detail,board);
 if(detail==='detailed'){store().casePanel();finish();store().socket();finish();}
 const sequence=['cpu','ram','ssd','cooler','motherboard','psu','gpu','radiator'];
 for(const category of sequence){
  for(const item of store().session.items.filter(i=>categoryOf(i)===category)){
   const s=store().session;const target=availableTargets(s).find(t=>t.category===category&&!s.items.some(i=>i.installed&&i.target===t.id));assert.ok(target,`target for ${category}`);
   if(detail==='detailed'&&category==='ram'){store().latch(target.id);finish();}
   if(detail==='detailed'&&category==='cooler')store().paste(1);
   store().install(item.id,target.id);finish();
   if(detail==='detailed'&&category==='cpu'){store().socket();finish();}
   const seated=store().session.items.find(i=>i.id===item.id)!;assert.equal(seated.installed,true,store().message);
   for(let turn=0;turn<3;turn++)for(let n=0;n<seated.screws.length;n++){store().tighten(item.id,n);finish();}
  }
 }
 for(const c of requiredCables(store().session)){store().connect(c,c);finish();}
 assert.deepEqual(postIssues(store().session),[]);store().post();store().advance(11);assert.equal(store().postPassed,true);
}
test('all four researched presets pass cart checks',()=>{for(const cart of Object.values(presets))assert.deepEqual(checkCart(cart).filter(r=>r.level==='error'),[])});
test('rejects mismatched sockets, memory, case, power and RM1',()=>{
 const wrong={...presets['Compact AMD'],mb_b550i_aorus:0,mb_msi_z790p:1,psu_sf750:0,psu_rm650e:1,cooler_ax120:0,cooler_laminar:1};
 const codes=checkCart(wrong).map(r=>r.code);for(const c of ['socket','ram-generation','board-fit','psu-fit','cooler-socket','rm1-thermal'])assert.ok(codes.includes(c),c);
});
test('every preset completes in Standard and Detailed modes',()=>{for(const name of Object.keys(presets))for(const detail of ['standard','detailed'] as const)complete(name,detail)});
test('B550M board also completes in Standard and Detailed modes',()=>{for(const detail of ['standard','detailed'] as const)complete('Compact AMD',detail,'mb_gigabyte_b550m')});
test('wrong orientation refuses installation and counts once',()=>{begin('Compact AMD');const cpu=store().session.items.find(i=>categoryOf(i)==='cpu')!;store().rotate(cpu.id);store().install(cpu.id,'cpu');assert.equal(store().session.errors.length,1);assert.equal(store().session.items.find(i=>i.id===cpu.id)!.installed,false)});
test('closed retention and closed DIMM latches block detailed insertion',()=>{begin('Compact AMD','detailed');const cpu=store().session.items.find(i=>categoryOf(i)==='cpu')!;store().install(cpu.id,'cpu');const ram=store().session.items.find(i=>categoryOf(i)==='ram')!;store().install(ram.id,'ram_A2');assert.equal(store().session.errors.length,2)});
test('wrong cable type cannot become a valid connection',()=>{begin('Intel workstation');store().connect('eps8','gpu0');assert.equal(store().session.errors.length,1);assert.deepEqual(store().session.connections,[])});
test('invalid saves cannot replace transforms or unknown assets',()=>{const data={format:'pc-labz',version:1,cart:presets['Compact AMD'],session:emptySession(),coolingAcknowledged:false,notes:{}};assert.equal(validateSave(data),undefined);assert.match(validateSave({...data,version:99})!,/version/);assert.match(validateSave({...data,cart:{fake_asset:1}})!,/Unknown/);});
