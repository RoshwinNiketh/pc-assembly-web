import {useEffect,useMemo,useRef} from 'react';
import {useFrame} from '@react-three/fiber';
import {CanvasTexture,CatmullRomCurve3,TubeGeometry,Vector3,type Group} from 'three';
import {useLab} from '../state/lab';
import {bootPresentation} from '../domain/boot';
import {componentAnchor} from '../domain/transforms';
import type {Vec3} from '../assets/catalogue';

// Generic, authored lab accessories, not catalogue products or branded replicas.
function Block({at,size,color='#222e36'}:{at:Vec3;size:Vec3;color?:string}){return <mesh position={at}><boxGeometry args={size}/><meshStandardMaterial color={color} roughness={.55}/></mesh>;}
function Lead({start,end,progress=1}:{start:Vec3;end:Vec3;progress?:number}){
 const tip=new Vector3(...end).add(new Vector3(0,0,.1*(1-progress)));
 const geometry=useMemo(()=>new TubeGeometry(new CatmullRomCurve3([new Vector3(...start),new Vector3(start[0],.07,-.52),new Vector3(tip.x,.07,.49),tip]),40,.002,6,false),[...start,...end,progress]);
 useEffect(()=>()=>geometry.dispose(),[geometry]);
 return <><mesh geometry={geometry}><meshStandardMaterial color="#182129"/></mesh><Block at={tip.toArray() as Vec3} size={[.014,.009,.025]} color="#6d828c"/></>;
}
function MonitorImage({elapsed}:{elapsed:number}){
 const phase=bootPresentation(elapsed).screen;
 const texture=useMemo(()=>{const canvas=document.createElement('canvas');canvas.width=1024;canvas.height=576;return new CanvasTexture(canvas);},[]);
 useEffect(()=>()=>texture.dispose(),[texture]);
 useEffect(()=>{const c=texture.image as HTMLCanvasElement,ctx=c.getContext('2d')!;ctx.fillStyle='#080e17';ctx.fillRect(0,0,1024,576);
  if(phase==='off'){ctx.fillStyle='#81929e';ctx.font='24px sans-serif';ctx.fillText('Waiting for display connection',290,300);}
  else if(phase==='desktop'){
   const gradient=ctx.createLinearGradient(0,0,1024,576);gradient.addColorStop(0,'#122c3d');gradient.addColorStop(1,'#246055');ctx.fillStyle=gradient;ctx.fillRect(0,0,1024,576);
   ctx.fillStyle='#f3c65c';ctx.font='bold 32px sans-serif';ctx.fillText('PC LABZ',62,82);ctx.fillStyle='#e8fff6';ctx.font='bold 58px sans-serif';ctx.fillText('You built it.',62,232);ctx.font='25px sans-serif';ctx.fillText('Your PC is up and running.',65,282);
   ctx.fillStyle='#0c1e2b';ctx.fillRect(50,332,920,128);ctx.fillStyle='#75dbc0';ctx.font='24px sans-serif';ctx.fillText('CPU  OK     MEMORY  OK     GRAPHICS  OK',75,380);ctx.fillStyle='#d7e6ea';ctx.fillText('Storage detected  /  Input devices connected',75,423);ctx.fillStyle='#101e29';ctx.fillRect(0,530,1024,46);ctx.fillStyle='#b4c5d1';ctx.font='18px sans-serif';ctx.fillText('PC Labz OS     |     Assembly demo desktop',28,559);
  }else{ctx.fillStyle='#75dbc0';ctx.font='bold 52px sans-serif';ctx.fillText('PC LABZ',350,185);ctx.fillStyle='#e3eaf0';ctx.font='26px monospace';const rows=phase==='post'?['CPU detected                 OK','Memory initialized           OK','Graphics output detected     OK','Boot drive detected          OK']:['Starting PC Labz OS...','Preparing your desktop'];rows.forEach((r,i)=>ctx.fillText(r,205,270+i*42));}
  ctx.fillStyle='#a9bdc8';ctx.font='16px sans-serif';ctx.fillText('SIMULATED BOOT / educational assembly check',28,phase==='desktop'?505:550);texture.needsUpdate=true;
 },[phase,texture]);
 return <mesh position={[0,.355,.020]}><planeGeometry args={[.606,.341]}/><meshBasicMaterial map={texture} toneMapped={false}/></mesh>;
}
export default function PowerOnDesk(){
 const lab=useLab(),t=lab.boot??0,p=bootPresentation(t),root=useRef<Group>(null);
 const gpu=lab.session.items.find(i=>i.productId.startsWith('gpu_'))!,board=lab.session.items.find(i=>i.productId.startsWith('mb_'))!;
 // These source GLBs lack display/USB anchors. Offsets are explicit visual estimates
 // relative to their declared rear bracket/board pose, never compatibility inputs.
 const rear=componentAnchor(lab.session,gpu,'bracket_screw');const video:Vec3=[rear[0]-.06,rear[1]-.01,rear[2]+.006];
 const box=lab.session.items.find(i=>i.productId.startsWith('case_'))!;
 const usb:Vec3=[box.position[0]-.04,box.position[1]+(board.productId==='mb_b550i_aorus'?.20:.34),box.position[2]+.245];
 useFrame(()=>{if(root.current){const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;root.current.position.y=reduced?0:(1-p.arrival)*.55;}});
 return <group name="power-on-desk" ref={root}>
  <group position={[-.30,0,-.24]} name="lab-monitor"><Block at={[0,.355,0]} size={[.64,.375,.034]}/><Block at={[0,.14,-.01]} size={[.035,.22,.035]} color="#536675"/><Block at={[0,.052,.005]} size={[.22,.025,.14]}/><MonitorImage elapsed={t}/><mesh position={[.29,.178,.022]}><sphereGeometry args={[.003,10,8]}/><meshBasicMaterial color={t>=3?'#75dbc0':'#f3c65c'}/></mesh></group>
  <group position={[-.35,.065,.23]} name="lab-keyboard"><Block at={[0,0,0]} size={[.43,.025,.145]}/>{Array.from({length:5},(_,row)=>Array.from({length:15},(_,col)=><Block key={row+':'+col} at={[-.193+col*.027,.017,-.055+row*.025]} size={[.022,.012,.020]} color={row===0?'#526773':'#83959e'}/>))}<Block at={[0,.023,.055]} size={[.145,.01,.019]} color="#a3b8bf"/></group>
  <group position={[.04,.082,.25]} name="lab-mouse"><mesh scale={[.032,.018,.053]}><sphereGeometry args={[1,24,16]}/><meshStandardMaterial color="#526774"/></mesh><Block at={[0,.018,-.012]} size={[.004,.005,.018]} color="#75dbc0"/></group>
  {t>=1.4&&<><Lead start={[-.30,.27,-.265]} end={video} progress={p.connection}/><Lead start={[-.35,.07,.15]} end={usb} progress={p.connection}/><Lead start={[.04,.07,.20]} end={[usb[0]+.016,usb[1],usb[2]]} progress={p.connection}/></>}
 </group>;
}
