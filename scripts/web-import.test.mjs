import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import {runtimeOutput} from './import-web-assets.mjs';
test('web importer resolves the selected revision without overwriting an older revision',()=>{
 const a={id:'mb_asus_b650a',url:'/assets/models/web/mb_asus_b650a_web_r002.glb'};
 assert.equal(path.basename(runtimeOutput(a)),'mb_asus_b650a_web_r002.glb');
 assert.notEqual(runtimeOutput(a),runtimeOutput({...a,url:a.url.replace('r002','r001')}));
});
test('web importer rejects path traversal, foreign files, external URLs and mismatched IDs',()=>{
 for(const url of ['/assets/models/web/../mb_asus_b650a_web_r002.glb','https://example.com/mb_asus_b650a_web_r002.glb','/assets/models/web/mb_msi_z790p_web_r002.glb','/assets/models/web/mb_asus_b650a_web_r002.glb/../../other']){
  assert.throws(()=>runtimeOutput({id:'mb_asus_b650a',url}));
 }
 assert.throws(()=>runtimeOutput({id:'../x',url:'/assets/models/web/x_web_r002.glb'}));
});
