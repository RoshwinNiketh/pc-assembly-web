import {Suspense,useMemo,useRef} from 'react';
import {Canvas,useThree} from '@react-three/fiber';
import {Bounds,OrbitControls} from '@react-three/drei';
import {Box3,Vector3,type Group} from 'three';
import {getAsset} from '../assets/catalogue';
import {useAssetObject} from './assets';
function Object({id}:{id:string}){const a=getAsset(id);const o=useAssetObject(a.url,'AM4',true);return <primitive object={o}/>;}
export default function Inspection({id}:{id:string}){return <Canvas camera={{position:[.6,.3,.6],near:.0001,far:20}} dpr={[1,1.5]}><ambientLight intensity={2}/><directionalLight position={[2,3,4]} intensity={3}/><directionalLight position={[-2,2,-2]} intensity={2}/><Suspense fallback={null}><Bounds key={id} fit clip observe margin={1.25}><Object id={id}/></Bounds></Suspense><OrbitControls makeDefault enablePan={false}/></Canvas>;}
