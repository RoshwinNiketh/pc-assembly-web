import { create } from 'zustand';
interface InspectionState { selected: string; axes: boolean; anchors: boolean; select: (id:string)=>void; toggleAxes:()=>void; toggleAnchors:()=>void; }
export const useInspection = create<InspectionState>(set=>({selected:'mb_asus_b650a',axes:true,anchors:false,select:selected=>set({selected}),toggleAxes:()=>set(s=>({axes:!s.axes})),toggleAnchors:()=>set(s=>({anchors:!s.anchors}))}));
