export type Vec3 = [number,number,number];
export interface Anchor { name:string; node:string; position_m:number[]; confidence?:string; rotation_quaternion_xyzw?:number[]; }
export interface MovingPart {node:string;axis_gltf?:string;range_degrees?:number[];pivot_gltf_m?:number[];translation_gltf_m?:number[];motion_type?:string;}
export interface Asset {id:string;kind:string;name:string;url:string;source:string;blend:string;sha256:string;bytes:number;dimensionsMm:number[]|null;pcbDimensionsMm?:number[];anchors:Anchor[];movingParts:MovingPart[];nodes:{index:number;name:string;children:number[]}[];animations:string[];textures:number;warnings:string[];frame:string;status:string;revision?:string;corrections?:string[];referenceUrl?:string;originalSource?:string;}
import original from './catalogue.json';
import revised from './web-catalogue.json';
export const originalCatalogue=original as Asset[];
export const catalogue=revised as Asset[];
export const getAsset=(id:string)=>catalogue.find(a=>a.id===id)!;
