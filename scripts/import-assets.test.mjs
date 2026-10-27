import test from 'node:test';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {selectAssets,safeSource,inspectGLB} from './import-assets.mjs';
const manifest=()=>({active_product_ids:['cpu'],active_product_count:1,ancillary_asset_ids:[],archived_product_ids:[],assets:{cpu:{asset_id:'cpu'}}});
test('rejects archived and ambiguous selections',()=>{let m=manifest();m.archived_product_ids=['cpu'];assert.throws(()=>selectAssets(m),/Archived/);m=manifest();m.ancillary_asset_ids=['cpu'];assert.throws(()=>selectAssets(m),/Ambiguous/);});
test('rejects missing products and count drift',()=>{let m=manifest();delete m.assets.cpu;assert.throws(()=>selectAssets(m),/Missing/);m=manifest();m.active_product_count=2;assert.throws(()=>selectAssets(m),/count/);});
test('rejects source paths outside the library and missing sources',async()=>{await assert.rejects(safeSource(fileURLToPath(import.meta.url), path.resolve('public')),/escapes library/);await assert.rejects(safeSource(path.resolve('missing-file.glb')),/ENOENT/);await assert.rejects(safeSource('relative.glb'),/absolute/);});
test('rejects corrupt GLB',()=>assert.throws(()=>inspectGLB(Buffer.alloc(20)),/Invalid/));

