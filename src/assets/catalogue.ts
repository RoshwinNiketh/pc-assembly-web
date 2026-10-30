export type Vec3 = [number,number,number];
export interface Anchor { name:string; node:string; position_m:number[]; confidence?:string; rotation_quaternion_xyzw?:number[]; }
export interface MovingPart {node:string;axis_gltf?:string;range_degrees?:number[];pivot_gltf_m?:number[];translation_gltf_m?:number[];motion_type?:string;}
export interface FastenerBinding {node:string;kind:string;index:number;kit:string|null;axis:number[];travelM:number;practiceTurns:number;}
export interface Asset {m2Latches?:{node:string;target:string;rangeDegrees:number}[];serviceFanNode?:string;motionBindings?:FastenerBinding[];id:string;kind:string;name:string;url:string;source:string;blend:string;sha256:string;bytes:number;dimensionsMm:number[]|null;pcbDimensionsMm?:number[];anchors:Anchor[];movingParts:MovingPart[];nodes:{index:number;name:string;children:number[]}[];animations:string[];textures:number;warnings:string[];frame:string;status:string;revision?:string;corrections?:string[];referenceUrl?:string;originalSource?:string;}
import original from './catalogue.json';
import revised from './web-catalogue.json';
export const originalCatalogue=original as Asset[];
import motion from './motion-catalogue.json';
import assembly from './assembly-catalogue.json';
const selected=(revised as Asset[]).map(a=>{const rig=motion.find(r=>r.id===a.id);if(rig&&rig.baselineSha256!==a.sha256)throw Error('Stale motion rig: '+a.id);return rig?rig as Asset:a;});
export const catalogue=selected.map(a=>{const fit=assembly.find(r=>r.id===a.id);if(fit&&fit.baselineSha256!==a.sha256)throw Error('Stale assembly asset: '+a.id);return fit?fit as Asset:a;});
export const getAsset=(id:string)=>catalogue.find(a=>a.id===id)!;
