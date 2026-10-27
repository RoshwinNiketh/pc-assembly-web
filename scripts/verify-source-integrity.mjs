import fs from 'node:fs/promises';
import crypto from 'node:crypto';
const manifest=JSON.parse(await fs.readFile('G:/Game Development/PC-Assembly AR/PC_Assembly_3D_Library/Refinement_Revisions/Adaptive_Inspection_Thermal_v08_20261024_r001/CURRENT_DELIVERY.json','utf8'));
const checks=[];
for(const id of [...manifest.active_product_ids,...manifest.ancillary_asset_ids])for(const [kind,key]of [['glb','sha256'],['blend','blend_sha256']]){const a=manifest.assets[id];const bytes=await fs.readFile(a[kind]);const actual=crypto.createHash('sha256').update(bytes).digest('hex');checks.push({id,kind,path:a[kind],expected:a[key],actual,pass:actual===a[key]});}
await fs.writeFile('assets-src/reports/original-source-integrity.json',JSON.stringify(checks,null,2));
if(checks.some(c=>!c.pass))throw Error('Original source hash mismatch');console.log(`All ${checks.length} original GLB/Blender hashes unchanged.`);
