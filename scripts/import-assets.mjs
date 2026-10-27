import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
export const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const library = process.env.PC_ASSET_LIBRARY || 'G:/Game Development/PC-Assembly AR/PC_Assembly_3D_Library';
export const defaultManifest = path.join(library, 'Refinement_Revisions/Adaptive_Inspection_Thermal_v08_20261024_r001/CURRENT_DELIVERY.json');
export async function safeSource(value, base = library) {
  if (typeof value !== 'string' || !path.isAbsolute(value)) throw Error(`Expected absolute source: ${value}`);
  const [real, boundary] = await Promise.all([fs.realpath(value), fs.realpath(base)]);
  const relative = path.relative(boundary, real);
  if (relative.startsWith('..') || path.isAbsolute(relative)) throw Error(`Source escapes library: ${value}`);
  return real;
}
export function selectAssets(manifest) {
  const active = manifest.active_product_ids;
  const ancillary = manifest.ancillary_asset_ids || [];
  if (!Array.isArray(active) || new Set(active).size !== active.length || active.length !== manifest.active_product_count) throw Error('Missing or ambiguous active product list/count');
  const ids = [...active, ...ancillary];
  if (new Set(ids).size !== ids.length) throw Error('Ambiguous asset IDs');
  return ids.map(id => {
    if (!/^[a-z0-9_]+$/.test(id) || manifest.archived_product_ids?.includes(id)) throw Error(`Archived or invalid asset: ${id}`);
    const asset = manifest.assets?.[id];
    if (!asset || asset.asset_id !== id || /archived|superseded/i.test(asset.status || '')) throw Error(`Missing or rejected asset: ${id}`);
    return { id, asset, kind: active.includes(id) ? 'product' : 'ancillary' };
  });
}
export function inspectGLB(bytes) {
  if (bytes.readUInt32LE(0) !== 0x46546c67 || bytes.readUInt32LE(4) !== 2 || bytes.readUInt32LE(8) !== bytes.length) throw Error('Invalid GLB 2 header');
  if (bytes.readUInt32LE(16) !== 0x4e4f534a) throw Error('Missing GLB JSON');
  const gltf = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)).toString('utf8').trim());
  const dependencies = [...(gltf.buffers || []), ...(gltf.images || [])].filter(x => x.uri && !x.uri.startsWith('data:')).map(x => x.uri);
  return { gltf, dependencies };
}
const hash = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
export async function run(manifestPath = process.argv[2] || defaultManifest) {
  const manifest = JSON.parse(await fs.readFile(await safeSource(path.resolve(manifestPath)), 'utf8'));
  const selected = selectAssets(manifest);
  // Preflight every file before copying anything. No writes ever target the library.
  const entries = [];
  for (const {id, asset:a, kind} of selected) {
    const source = await safeSource(a.glb), blend = await safeSource(a.blend);
    const bytes = await fs.readFile(source), sha256 = hash(bytes);
    if (a.sha256 && sha256 !== a.sha256) throw Error(`GLB hash mismatch: ${id}`);
    if (a.blend_sha256 && hash(await fs.readFile(blend)) !== a.blend_sha256) throw Error(`Blend hash mismatch: ${id}`);
    const {gltf:g, dependencies} = inspectGLB(bytes);
    if (dependencies.length) throw Error(`${id}: external dependencies require reviewed packaging: ${dependencies.join(', ')}`);
    const nodes = (g.nodes || []).map((n,index) => ({index,name:n.name || `node_${index}`,children:n.children || [],translation:n.translation,rotation:n.rotation,scale:n.scale,matrix:n.matrix,mesh:n.mesh}));
    const names = new Set(nodes.map(n => n.name));
    const anchors = Object.entries(a.anchors || {}).map(([name,value]) => ({name,...value}));
    const warnings = [...(a.reference?.uncertainties || [])];
    for (const anchor of anchors) if (!names.has(anchor.node)) warnings.push(`Missing anchor node: ${anchor.node}`);
    if (!anchors.length) warnings.push('No installation anchors declared');
    for (const part of a.moving_parts || []) if (!names.has(part.node)) warnings.push(`Missing moving node: ${part.node}`);
    for (const image of g.images || []) if (image.bufferView === undefined && !image.uri) warnings.push(`Missing image data: ${image.name || 'unnamed'}`);
    if (g.extensionsRequired?.length) warnings.push(`Required extensions: ${g.extensionsRequired.join(', ')}`);
    entries.push({id,kind,name:a.reference?.product || id.replaceAll('_',' '),url:`/assets/models/${id}.glb`,source,blend,sha256,bytes:bytes.length,dimensionsMm:a.roundtrip?.dimensions_gltf_xyz_mm || a.source?.dimensions_gltf_xyz_mm || null,anchors,movingParts:a.moving_parts || [],nodes,animations:(g.animations || []).map(x => x.name || 'unnamed'),textures:(g.images || []).length,warnings,frame:a.frame_correction || 'glTF Y-up, metres; verify mating orientation',status:a.status || 'DELIVERY_SELECTED',bytesData:bytes});
  }
  await fs.mkdir(path.join(root,'public/assets/models'),{recursive:true});
  for (const e of entries) {
    const output=path.join(root,'public/assets/models',`${e.id}.glb`);
    await fs.writeFile(output,e.bytesData);
    if (hash(await fs.readFile(output)) !== e.sha256) throw Error(`Copy verification failed: ${e.id}`);
    delete e.bytesData;
  }
  await fs.mkdir(path.join(root,'src/assets'),{recursive:true});
  await fs.writeFile(path.join(root,'src/assets/catalogue.json'),JSON.stringify(entries,null,2)+'\n');
  const summary={manifest:path.resolve(manifestPath),revision:manifest.revision,manifestEntries:Object.keys(manifest.assets).length,products:manifest.active_product_ids.length,ancillary:manifest.ancillary_asset_ids.length,archived:manifest.archived_product_ids,imported:entries.length,totalBytes:entries.reduce((s,e)=>s+e.bytes,0)};
  await fs.writeFile(path.join(root,'asset-import-report.json'),JSON.stringify({summary,assets:entries},null,2)+'\n');
  console.log(JSON.stringify(summary,null,2));
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) run().catch(e=>{console.error(e);process.exitCode=1});
