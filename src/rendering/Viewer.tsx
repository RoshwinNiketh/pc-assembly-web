import { Component, Suspense, useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { Canvas,useThree } from '@react-three/fiber';
import { Bounds, OrbitControls, useBounds,useGLTF } from '@react-three/drei';
import { Box3, Vector3, AxesHelper,PerspectiveCamera } from 'three';
import type { Asset } from '../assets/catalogue';
import { useInspection } from '../state/inspection';
class ModelError extends Component<{children:ReactNode},{error:string}> {
  state={error:''};
  static getDerivedStateFromError(error:Error) {return {error:error.message};}
  render(){return this.state.error ? <div role="alert" className="model-error">Model could not load: {this.state.error}</div> : this.props.children;}
}
const directions={'+X':[1,0,0],'-X':[-1,0,0],'+Y':[0,1,0],'-Y':[0,-1,0],'+Z':[0,0,1],'-Z':[0,0,-1],Oblique:[1,.65,1]} as const;
type ViewRequest={name:keyof typeof directions;sequence:number};
function Model({asset,onReady,view}:{asset:Asset;onReady:(s:string)=>void;view:ViewRequest|null}) {
  const {scene}=useGLTF(asset.url);
  const axes=useInspection(s=>s.axes), anchors=useInspection(s=>s.anchors);
  const object=useMemo(()=>scene.clone(true),[scene]);
  const bounds=useBounds(),camera=useThree(s=>s.camera),controls=useThree(s=>s.controls),invalidate=useThree(s=>s.invalidate);
  useEffect(()=>{
    if(!view)return;
    const box=new Box3().setFromObject(object),center=box.getCenter(new Vector3()),size=box.getSize(new Vector3());
    bounds.refresh(object); // Stop a pending fit from fighting the chosen angle.
    const perspective=camera as PerspectiveCamera,extent=Math.max(...size.toArray());
    const distance=extent/(2*Math.tan(perspective.fov*Math.PI/360))*1.25*Math.max(1,1/perspective.aspect)+extent*.5;
    camera.position.copy(center).addScaledVector(new Vector3(...directions[view.name]).normalize(),distance);
    camera.up.set(0,1,0);if(view.name.endsWith('Y'))camera.up.set(0,0,view.name==='+Y'?-1:1);
    camera.lookAt(center);camera.updateMatrixWorld();bounds.clip();
    const orbit=controls as unknown as {target:Vector3;update:()=>void}|null;
    if(orbit){orbit.target.copy(center);orbit.update();}invalidate();
  },[view,object,bounds,camera,controls,invalidate]);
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
  const [view,setView]=useState<ViewRequest|null>(null);
  const [measurement,setMeasurement]=useState({id:'',value:''});
  const setDimensions=useCallback((value:string)=>setMeasurement({id:asset.url,value}),[asset.url]);
  const dimensions=measurement.id===asset.url?measurement.value:'Loading…';
  return <><div className="view-presets" role="group" aria-label="Camera views"><span>View from</span>{(Object.keys(directions) as (keyof typeof directions)[]).map(name=><button key={name} aria-pressed={view?.name===name} onClick={()=>setView(v=>({name,sequence:(v?.sequence||0)+1}))}>{name}</button>)}</div><section className="viewport" aria-label="Interactive 3D asset inspection"><ModelError key={asset.url}><Canvas camera={{position:[.65,.4,.65],near:.0001,far:100}} dpr={[1,2]}><color attach="background" args={['#121b23']}/><ambientLight intensity={1.4}/><directionalLight position={[2,3,4]} intensity={3}/><directionalLight position={[-2,1,-3]} intensity={2}/><Suspense fallback={null}><Bounds key={asset.url} fit clip observe margin={1.15}><Model asset={asset} onReady={setDimensions} view={view}/></Bounds></Suspense><OrbitControls makeDefault minDistance={.001} onStart={()=>setView(null)}/></Canvas></ModelError><div className="viewport-caption"><span>MEASURED GLB EXTENTS · X / Y / Z</span><strong data-testid="measured-dimensions">{dimensions}</strong></div><div className="mouse-help">Left drag orbit · Right drag pan · Scroll zoom</div></section></>;
}



