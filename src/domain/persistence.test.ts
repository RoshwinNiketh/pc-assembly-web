import fs from 'node:fs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {validateSave,useLab} from '../state/lab';
import {postIssues} from './assembly';
test('actual browser export validates and round-trips its completed assembly',()=>{const data=JSON.parse(fs.readFileSync('test-artifacts/completed-project.json','utf8'));assert.equal(validateSave(data),undefined);assert.equal(useLab.getState().replace(data),undefined);assert.deepEqual(postIssues(useLab.getState().session),[]);assert.equal(useLab.getState().session.items.length,10)});
test('rejects unknown cable, slot occupancy and mismatched saved cart',()=>{const data=JSON.parse(fs.readFileSync('test-artifacts/completed-project.json','utf8'));assert.match(validateSave({...data,session:{...data.session,connections:['invented-wire']}})!,/cable/);const items=structuredClone(data.session.items);const ram=items.filter((i:any)=>i.productId==='ram_corsair_ddr5');ram[1].target=ram[0].target;assert.match(validateSave({...data,session:{...data.session,items}})!,/same target/);assert.match(validateSave({...data,cart:{...data.cart,ram_corsair_ddr5:1}})!,/match/);});
