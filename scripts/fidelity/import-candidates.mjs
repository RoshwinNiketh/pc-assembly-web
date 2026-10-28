// Copy hash-validated review revisions. Never changes the active delivery.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {root,safeSource,inspectGLB} from '../import-assets.mjs';
import {runtimeOutput} from '../import-web-assets.mjs';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const sourceRoot=path.join(root,'assets-src');
const delivery=JSON.parse(await fs.readFile(path.join(sourceRoot,'fidelity/candidates.json'),'utf8'));
const baseline=JSON.parse(await fs.readFile(path.join(sourceRoot,'fidelity/baseline-delivery.json'),'utf8'));
const validations=JSON.parse(await fs.readFile(path.join(sourceRoot,'reports/fidelity-contract-validation.json'),'utf8'));
const seen=new Set(),prepared=[];
for(const a of delivery.assets){
 const old=baseline.assets.find(b=>b.id===a.id),checked=validations.find(v=>v.id===a.id);
 if(!old||seen.has(a.id)||['cooler_nhd15','cooler_pa120'].includes(a.id)||a.status!=='FIDELITY_CANDIDATE_REVIEW_REQUIRED')throw Error(`Invalid/ambiguous candidate ${a.id}`);seen.add(a.id);
 const source=await safeSource(a.source,sourceRoot),blend=await safeSource(a.blend,sourceRoot);
 const [bytes,editable]=await Promise.all([fs.readFile(source),fs.readFile(blend)]);
 if(source===old.source||blend===old.blend||hash(bytes)!==a.sha256||hash(editable)!==a.blendSha256)throw Error(`Source/hash mismatch ${a.id}`);
 if(!checked?.contractPass||checked.sha256!==a.sha256||checked.blendSha256!==a.blendSha256)throw Error(`Fresh contract validation required ${a.id}`);
 const {gltf,dependencies}=inspectGLB(bytes);if(dependencies.length)throw Error(`External dependency ${a.id}`);
 const names=new Set(gltf.nodes.map(n=>n.name));for(const item of [...a.anchors,...a.movingParts])if(!names.has(item.node))throw Error(`Missing interface ${a.id} ${item.node}`);
 const output=runtimeOutput(a);if(output===runtimeOutput(old))throw Error('Candidate overwrites active filename');prepared.push({a,bytes,output});
}
if(seen.size!==baseline.assets.length)throw Error('Incomplete candidate catalogue');
for(const {a,bytes,output} of prepared){
 await fs.mkdir(path.dirname(output),{recursive:true});
 const parent=await fs.realpath(path.dirname(output)),publicRoot=await fs.realpath(path.join(root,'public'));
 const relative=path.relative(publicRoot,parent);if(relative.startsWith('..')||path.isAbsolute(relative))throw Error('Destination escapes public');
 const stat=await fs.lstat(output).catch(e=>{if(e.code!=='ENOENT')throw e;return null});if(stat?.isSymbolicLink())throw Error('Symlink destination');
 await fs.writeFile(output,bytes);if(hash(await fs.readFile(output))!==a.sha256)throw Error(`Copy failed ${a.id}`);
}
// Review iterations may replace an unpromoted revision in place. Its content hash
// must change the loader key so a browser never keeps showing an earlier mesh.
const preview=delivery.assets.map(a=>({...a,url:a.url+'?v='+a.sha256.slice(0,16)}));
await fs.writeFile(path.join(root,'src/assets/fidelity-catalogue.json'),JSON.stringify(preview,null,2)+'\n');
console.log(`Copied ${prepared.length} review candidates. Active manifest/catalogue unchanged.`);
