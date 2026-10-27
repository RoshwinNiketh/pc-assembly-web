import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {safeSource,inspectGLB,root} from './import-assets.mjs';
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const sourceRoot=path.join(root,'assets-src');
export function runtimeOutput(asset){
 if(!/^[a-z0-9_]+$/.test(asset.id))throw Error('Invalid asset ID');
 // Runtime paths are a closed namespace, not arbitrary manifest filesystem paths.
 const pathname=asset.url?.split('?')[0];
 const match=new RegExp(`^/assets/models/web/(${asset.id}_web_r[0-9]{3}\\.glb)$`).exec(pathname||'');
 if(!match)throw Error(`Invalid web revision URL ${asset.id}: ${asset.url}`);
 return path.join(root,'public/assets/models/web',match[1]);
}
export async function runWebImport(){
const manifest=JSON.parse(await fs.readFile(path.join(sourceRoot,'web-delivery.json'),'utf8'));
if(manifest.version!==1)throw Error('Unsupported web delivery version');
const seen=new Set();const prepared=[];
for(const asset of manifest.assets){
 if(seen.has(asset.id)||!/^[a-z0-9_]+$/.test(asset.id)||['cooler_nhd15','cooler_pa120'].includes(asset.id))throw Error(`Archived/ambiguous asset ${asset.id}`);seen.add(asset.id);
 const glb=await safeSource(asset.source,sourceRoot),blend=await safeSource(asset.blend,sourceRoot);
 const [bytes,blendBytes]=await Promise.all([fs.readFile(glb),fs.readFile(blend)]);
 if(digest(bytes)!==asset.sha256||digest(blendBytes)!==asset.blendSha256)throw Error(`Web source hash mismatch ${asset.id}`);
 const inspection=inspectGLB(bytes);if(inspection.dependencies.length)throw Error(`Unpackaged dependency ${asset.id}`);
 const output=runtimeOutput(asset);
 const names=new Set((inspection.gltf.nodes||[]).map(n=>n.name));
 for(const item of [...(asset.anchors||[]),...(asset.movingParts||[])])if(!names.has(item.node))throw Error(`Missing declared node ${asset.id}: ${item.node}`);
 for(const im of inspection.gltf.images||[])if(im.bufferView===undefined&&!im.uri)throw Error(`Missing texture data ${asset.id}`);
 prepared.push({asset,bytes,output});
}
for(const {asset,bytes,output} of prepared){await fs.mkdir(path.dirname(output),{recursive:true});
 const parent=await fs.realpath(path.dirname(output)),boundary=await fs.realpath(path.join(root,'public'));
 const relative=path.relative(boundary,parent);if(relative.startsWith('..')||path.isAbsolute(relative))throw Error('Runtime destination escapes public directory');
 const stat=await fs.lstat(output).catch(e=>{if(e.code!=='ENOENT')throw e;return null});if(stat?.isSymbolicLink())throw Error('Refusing symlink runtime destination');
 await fs.writeFile(output,bytes);if(digest(await fs.readFile(output))!==asset.sha256)throw Error(`Copy failed ${asset.id}`);}
await fs.writeFile(path.join(root,'src/assets/web-catalogue.json'),JSON.stringify(manifest.assets,null,2)+'\n');
console.log(`Verified and imported ${prepared.length} web revisions/additions. Sources preserved.`);
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))runWebImport().catch(e=>{console.error(e);process.exitCode=1});
