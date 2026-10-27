import { Component, Suspense, useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { Canvas } from '@react-three/fiber';
import { Bounds, OrbitControls, useGLTF } from '@react-three/drei';
import { Box3, Vector3, AxesHelper } from 'three';
import type { Asset } from '../assets/catalogue';
import { useInspection } from '../state/inspection';
class ModelError extends Component<{children:ReactNode},{error:string}> {
  state={error:''};
  static getDerivedStateFromError(error:Error) {return {error:error.message};}
  render(){return this.state.error ? <div role="alert" className="model-error">Model could not load: {this.state.error}</div> : this.props.children;}
}
function Model({asset,onReady}:{asset:Asset;onReady:(s:string)=>void}) {
  const {scene}=useGLTF(asset.url);
  const axes=useInspection(s=>s.axes), anchors=useInspection(s=>s.anchors);
  const object=useMemo(()=>scene.clone(true),[scene]);
  const helpers=useMemo(()=>{
    object.updateMatrixWorld(true);
    const box=new Box3().setFromObject(object), size=box.getSize(new Vector3());
    const length=Math.max(...size.toArray())*.12;
    return asset.anchors.flatMap(a=>{
      const node=object.getObjectByName(a.node);
      if (!node) return [];
      const helper=new AxesHelper(length);
      helper.matrixAutoUpdate=false;helper.matrix.copy(node.matrixWorld);
      return [{helper,name:a.name,position:node.getWorldPosition(new Vector3())}];
    });
  },[object,asset]);
  useEffect(()=>{const size=new Box3().setFromObject(object).getSize(new Vector3());onReady(size.toArray().map(n=>(n*1000).toFixed(2)).join(' × ')+' mm');},[object,onReady]);
  const extent=useMemo(()=>new Box3().setFromObject(object).getSize(new Vector3()).length(),[object]);
  return <><primitive object={object}/>{axes&&<axesHelper args={[extent*.25]}/ >}{anchors&&helpers.map(({helper,name})=><group key={name}><primitive object={helper}/></group>)}</>;
}
export default function Viewer({asset}:{asset:Asset}) {
  const [measurement,setMeasurement]=useState({id:'',value:''});
  const setDimensions=useCallback((value:string)=>setMeasurement({id:asset.id,value}),[asset.id]);
  const dimensions=measurement.id===asset.id?measurement.value:'Loading…';
  return <section className="viewport" aria-label="Interactive 3D asset inspection"><ModelError><Canvas camera={{position:[.65,.4,.65],near:.0001,far:100}} dpr={[1,2]}><color attach="background" args={['#121b23']}/><ambientLight intensity={1.4}/><directionalLight position={[2,3,4]} intensity={3}/><directionalLight position={[-2,1,-3]} intensity={2}/><Suspense fallback={null}><Bounds key={asset.id} fit clip observe margin={1.15}><Model asset={asset} onReady={setDimensions}/></Bounds></Suspense><OrbitControls makeDefault minDistance={.001}/></Canvas></ModelError><div className="viewport-caption"><span>MEASURED GLB EXTENTS · X / Y / Z</span><strong data-testid="measured-dimensions">{dimensions}</strong></div><div className="mouse-help">Left drag orbit · Right drag pan · Scroll zoom</div></section>;
}



