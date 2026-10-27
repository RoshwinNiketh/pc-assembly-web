// Replace only the explicitly reviewed four board entries; preserve every other asset.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {root,safeSource,inspectGLB} from './import-assets.mjs';
const expected=['mb_asus_b650a','mb_msi_z790p','mb_gigabyte_b550m','mb_b550i_aorus'];
const sourceRoot=path.join(root,'assets-src');
const manifestPath=path.join(sourceRoot,'web-delivery.json');
const report=JSON.parse(await fs.readFile(path.join(sourceRoot,'reports/motherboard-r002-build.json'),'utf8'));
const checked=JSON.parse(await fs.readFile(path.join(sourceRoot,'reports/motherboard-r002-validation.json'),'utf8'));
if(report.length!==4||new Set(report.map(a=>a.id)).size!==4||report.some(a=>!expected.includes(a.id)||a.revision!=='web_r002'))throw Error('Expected exactly the four r002 motherboards');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
for(const a of report){
 const validation=checked.find(v=>v.id===a.id);if(!validation?.pass||validation.glbSha256!==a.sha256||validation.blendSha256!==a.blendSha256)throw Error(`Current Blender validation required ${a.id}`);
 const [source,blend]=await Promise.all([safeSource(a.source,sourceRoot),safeSource(a.blend,sourceRoot)]);
 const [bytes,editable]=await Promise.all([fs.readFile(source),fs.readFile(blend)]);
 if(hash(bytes)!==a.sha256||hash(editable)!==a.blendSha256)throw Error(`Hash mismatch ${a.id}`);
 const {gltf,dependencies}=inspectGLB(bytes);if(dependencies.length||gltf.images?.length!==3||gltf.images.some(i=>i.bufferView===undefined))throw Error(`Missing embedded surface maps ${a.id}`);
 const names=new Set(gltf.nodes.map(n=>n.name));
 for(const item of [...a.anchors,...a.movingParts])if(!names.has(item.node))throw Error(`Missing node ${a.id}: ${item.node}`);
}
const manifest=JSON.parse(await fs.readFile(manifestPath,'utf8'));
if(expected.some(id=>manifest.assets.filter(a=>a.id===id).length!==1))throw Error('Ambiguous existing board entries');
manifest.assets=manifest.assets.map(a=>report.find(n=>n.id===a.id)||a);
await fs.writeFile(manifestPath,JSON.stringify(manifest,null,2)+'\n');
console.log('Packaged four motherboard r002 revisions. All other manifest entries preserved.');
