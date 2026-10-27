import {Suspense,useMemo} from 'react';
import {Canvas} from '@react-three/fiber';
import {OrbitControls} from '@react-three/drei';
import {Box3,Vector3} from 'three';
import {products} from '../domain/products';
import {getAsset} from '../assets/catalogue';
import {useAssetObject} from './assets';
function Display({id,index,onSelect}:{id:string;index:number;onSelect:(id:string)=>void}){const o=useAssetObject(getAsset(id).url,'AM4',true);const {center,scale}=useMemo(()=>{const b=new Box3().setFromObject(o);return{center:b.getCenter(new Vector3()),scale:.33/Math.max(...b.getSize(new Vector3()).toArray())}},[o]);return <group position={[(index%5-2)*.65,0,(Math.floor(index/5)-2)*.65]} onClick={e=>{e.stopPropagation();onSelect(id)}} onPointerOver={()=>{document.body.style.cursor='pointer'}} onPointerOut={()=>{document.body.style.cursor='auto'}}><mesh position={[0,.01,0]}><boxGeometry args={[.49,.02,.49]}/><meshStandardMaterial color="#26373f"/></mesh><group scale={scale} position={[-center.x*scale,.2-center.y*scale,-center.z*scale]}><primitive object={o}/></group></group>}
export default function Showroom({onSelect}:{onSelect:(id:string)=>void}){return <Canvas camera={{position:[3,3.7,4],fov:40,near:.01,far:30}} dpr={[1,1.5]}><color attach="background" args={['#111b23']}/><ambientLight intensity={2.2}/><directionalLight position={[3,5,4]} intensity={3}/><directionalLight position={[-3,2,-3]} intensity={2}/>{products.map((p,i)=><Suspense key={p.id} fallback={null}><Display id={p.id} index={i} onSelect={onSelect}/></Suspense>)}<OrbitControls target={[0,.1,0]} maxPolarAngle={Math.PI*.47} minDistance={.5} maxDistance={10}/></Canvas>}
