import {useMemo} from 'react';
import {useGLTF} from '@react-three/drei';
import {Box3,Vector3} from 'three';
export function useAssetObject(url:string,socket='AM4',inspection=false){
 const {scene}=useGLTF(url);
 return useMemo(()=>{const object=scene.clone(true);object.traverse(n=>{
  const name=n.name.toLowerCase();
  if(name.startsWith('mounting_am')||name.startsWith('mounting_lga'))n.visible=name.includes(socket.toLowerCase());
 });object.updateMatrixWorld(true);return object;},[scene,socket,inspection]);
}
export function meshBounds(object:import('three').Object3D){return new Box3().setFromObject(object).getSize(new Vector3());}
