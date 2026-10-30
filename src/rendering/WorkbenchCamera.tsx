import {useEffect,useRef} from 'react';
import {useFrame,useThree} from '@react-three/fiber';
import {OrbitControls} from '@react-three/drei';
import {Box3,PerspectiveCamera,Vector3,Mesh} from 'three';
import {useLab} from '../state/lab';
export default function WorkbenchCamera({blocked}:{blocked:boolean}){
 const {camera,scene}=useThree();const controls=useRef<any>(null);const transition=useRef<{position:Vector3;target:Vector3}|null>(null);const priorAction=useRef<object|null>(null);const bootFramed=useRef(0);const manual=()=>{transition.current=null;};
 const frame=(selected:boolean,reset=false,id?:string,anchor?:string)=>{const lab=useLab.getState();const obj=selected?scene.getObjectByName(id==='display'?'lab-monitor':'instance:'+(id||lab.selected)):scene.getObjectByName('assembly-content');if(!obj||!controls.current)return;
  const b=new Box3();obj.updateWorldMatrix(true,true);obj.traverseVisible(n=>{if(n instanceof Mesh){if(!n.geometry.boundingBox)n.geometry.computeBoundingBox();if(n.geometry.boundingBox)b.union(n.geometry.boundingBox.clone().applyMatrix4(n.matrixWorld));}});if(b.isEmpty())return;if(anchor){const node=obj.getObjectByName('anchor__'+anchor);if(node)b.setFromCenterAndSize(node.getWorldPosition(new Vector3()),new Vector3(.14,.14,.14));}const center=b.getCenter(new Vector3()),size=b.getSize(new Vector3());const c=camera as PerspectiveCamera;
  const direction=reset?(id==='display'?new Vector3(.15,.1,1):new Vector3(1.5,1.55,1.95)).normalize():camera.position.clone().sub(controls.current.target).normalize();
  const radius=Math.max(.004,size.length()/2);const distance=radius/Math.sin(Math.min(c.fov*Math.PI/360,Math.atan(Math.tan(c.fov*Math.PI/360)*c.aspect)))*1.15;
  controls.current.minDistance=Math.max(.002,radius*.12);camera.near=Math.min(.001,Math.max(.00003,radius/100));camera.updateProjectionMatrix();
  transition.current={target:center,position:center.clone().addScaledVector(direction,distance)};
 };
 useEffect(()=>{const command=(e:Event)=>{const key=(e as CustomEvent).detail;if(key==='display')frame(true,true,'display');else frame(key==='focus',key==='reset');};const focus=()=>frame(true);window.addEventListener('pc-labz-camera',command);window.addEventListener('pc-labz-focus',focus);return()=>{window.removeEventListener('pc-labz-camera',command);window.removeEventListener('pc-labz-focus',focus);};},[camera,scene]);
 useEffect(()=>{const key=(e:KeyboardEvent)=>{
  const target=e.target as HTMLElement;if(blocked||!target.closest?.('[aria-label="3D assembly workspace"]')||target.closest('button,input,textarea,select'))return;
  const c=controls.current;if(!c)return;const distance=camera.position.distanceTo(c.target);
  if(e.key.startsWith('Arrow')){e.preventDefault();manual();const right=new Vector3().setFromMatrixColumn(camera.matrixWorld,0),up=new Vector3().setFromMatrixColumn(camera.matrixWorld,1);const offset=(e.key==='ArrowLeft'?right.negate():e.key==='ArrowRight'?right:e.key==='ArrowDown'?up.negate():up).multiplyScalar(distance*.045);camera.position.add(offset);c.target.add(offset);c.update();}
  if(['+','=','-','_'].includes(e.key)){e.preventDefault();manual();const direction=camera.position.clone().sub(c.target).normalize();const next=Math.max(c.minDistance,Math.min(c.maxDistance,distance*(e.key==='-'||e.key==='_'?1.15:1/1.15)));camera.position.copy(c.target).addScaledVector(direction,next);c.update();}
 };window.addEventListener('keydown',key);return()=>window.removeEventListener('keydown',key);},[camera,blocked]);
 useFrame((_,dt)=>{const lab=useLab.getState();const action=lab.action;if(lab.boot===null)bootFramed.current=0;else if(lab.boot>=8&&bootFramed.current<2){bootFramed.current=2;frame(true,true,'display');}else if(lab.boot>=3&&bootFramed.current<1){bootFramed.current=1;frame(false,true);}
  if(action&&action.intent!==priorAction.current){priorAction.current=action.intent;if(lab.session.guidance==='guided'){
   const board=lab.session.items.find(i=>i.productId.startsWith('mb_')),box=lab.session.items.find(i=>i.productId.startsWith('case_'));
   if(action.intent.kind==='socket'||action.target==='cpu')frame(true,false,board?.id,'cpu_install');
   else if(action.intent.kind==='latch'||action.target?.startsWith('ram_'))frame(true,false,board?.id,action.target||('target' in action.intent?action.intent.target:undefined));
   else if(action.intent.kind==='case')frame(true,false,box?.id);
   else if(action.intent.kind==='install'||action.intent.kind==='remove')frame(true,false,['motherboard','psu','gpu','radiator'].includes(action.target||'')?box?.id:board?.id);
   else frame(true,false,action.itemId);
  }}
  if(!action)priorAction.current=null;
  const t=transition.current;if(t&&controls.current){const a=window.matchMedia('(prefers-reduced-motion: reduce)').matches?1:1-Math.exp(-dt*9);camera.position.lerp(t.position,a);controls.current.target.lerp(t.target,a);controls.current.update();if(camera.position.distanceTo(t.position)<.0001)transition.current=null;}
  const c=camera as PerspectiveCamera;const distance=controls.current?camera.position.distanceTo(controls.current.target):2;c.near=Math.max(.00002,Math.min(.002,distance/1000));c.updateProjectionMatrix();
 });
 return <OrbitControls ref={controls} makeDefault enabled={!blocked} zoomToCursor enableDamping dampingFactor={.12} target={[0,.14,0]} minDistance={.002} maxDistance={8} maxPolarAngle={Math.PI*.495} onStart={manual}/>;
}
