import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {useLab} from '../state/lab';
import {BOOT_DURATION,bootPresentation} from './boot';
const lab=()=>useLab.getState();
function ready(){const data=JSON.parse(fs.readFileSync('test-artifacts/workshop-motion/detailed-project-v2.json','utf8'));assert.equal(lab().replace(data),undefined);}
test('peripherals remain absent until a valid explicit power-on; startup stays in workspace',()=>{
 ready();assert.equal(lab().boot,null);lab().post();assert.equal(lab().stage,'workspace');assert.equal(lab().boot,0);assert.equal(lab().postPassed,false);lab().advance(2);const time=lab().boot;lab().post();assert.equal(lab().boot,time);lab().advance(BOOT_DURATION);assert.equal(lab().postPassed,true);assert.equal(lab().stage,'workspace');lab().powerOff();assert.equal(lab().boot,null);
});
test('incomplete builds cannot show peripherals or a successful desktop',()=>{
 lab().preset('Compact AMD');lab().start();lab().post();assert.equal(lab().boot,null);assert.equal(lab().postPassed,false);assert.equal(lab().stage,'results');
});
test('boot presentation orders connection before POST and desktop, with deterministic timing',()=>{
 assert.equal(bootPresentation(0).screen,'off');assert.equal(bootPresentation(2).screen,'off');assert.equal(bootPresentation(3).screen,'post');assert.equal(bootPresentation(6).screen,'boot');assert.equal(bootPresentation(9).screen,'desktop');
 for(const fps of [30,60,144]){ready();lab().post();for(let i=0;i<Math.ceil(BOOT_DURATION*fps)+1;i++)lab().advance(1/fps);assert.equal(lab().boot,BOOT_DURATION);assert.equal(lab().postPassed,true);}
});
test('powered assembly is locked; loading a project clears the transient boot scene',()=>{
 ready();lab().post();const cpu=lab().session.items.find(i=>i.productId.startsWith('cpu_'))!;lab().remove(cpu.id);assert.equal(lab().action,null);assert.match(lab().message,/Power off/);ready();assert.equal(lab().boot,null);
});
