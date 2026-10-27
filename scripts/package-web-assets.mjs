import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const assets=JSON.parse(await fs.readFile('src/assets/web-catalogue.json','utf8'));await fs.mkdir('assets-src/exports',{recursive:true});
const existing=JSON.parse(await fs.readFile('assets-src/web-delivery.json','utf8').catch(e=>{if(e.code!=='ENOENT')throw e;return '{"assets":[]}'}));
for(const a of assets){const previous=existing.assets.find(p=>p.id===a.id);if(previous?.revision>a.revision)throw Error(`Refusing to downgrade ${a.id} from ${previous.revision} to ${a.revision}`);}
for(const a of assets){const output=path.resolve('assets-src/exports',path.basename(a.source));if(path.resolve(a.source)!==output)await fs.copyFile(a.source,output);a.source=output;a.blendSha256=hash(await fs.readFile(a.blend));}
await fs.writeFile('assets-src/web-delivery.json',JSON.stringify({version:1,baseDelivery:'Adaptive_Inspection_Thermal_v08_20261024_r001',assets},null,2));
