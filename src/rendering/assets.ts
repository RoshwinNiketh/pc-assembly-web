import {useMemo} from 'react';
import {useGLTF} from '@react-three/drei';
import {Box3,Vector3} from 'three';
export function useAssetObject(url:string,socket='AM4',inspection=false){
 const {scene}=useGLTF(url);
 return useMemo(()=>{const object=scene.clone(true);object.traverse(n=>{
  const name=n.name.toLowerCase();
  if(name.startsWith('mounting_am')||name.startsWith('mounting_lga'))n.visible=name.includes(socket.toLowerCase());
  // Cases have removable inspection panels. In assembly they remain open to expose the work area.
  if(!inspection&&(/case_side_panel|case_right_side_panel|case_side_steel_panel|case_top_panel|case_front_panel/.test(name)))n.visible=false;
 });object.updateMatrixWorld(true);return object;},[scene,socket,inspection]);
}
export function meshBounds(object:import('three').Object3D){return new Box3().setFromObject(object).getSize(new Vector3());}
