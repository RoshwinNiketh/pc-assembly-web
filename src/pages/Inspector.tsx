import {lazy,Suspense,useEffect,useState} from 'react';
import {catalogue} from '../assets/catalogue';
import {fidelityCatalogue} from '../assets/fidelity';
import {useInspection} from '../state/inspection';
import '../fidelity.css';
const Viewer=lazy(()=>import('../rendering/Viewer'));
type Revision='current'|'candidate';
const params=()=>new URLSearchParams(location.hash.split('?')[1]||'');

export default function Inspector(){
 const state=useInspection(),[query,setQuery]=useState('');
 const [revision,setRevision]=useState<Revision>(()=>params().get('revision')==='candidate'?'candidate':'current');
 const [flags,setFlags]=useState<Record<string,string>>(()=>{try{return JSON.parse(localStorage.getItem('asset-review-notes')||'{}')}catch{return {}}});
 useEffect(()=>{
  const read=()=>{const p=params();setRevision(p.get('revision')==='candidate'?'candidate':'current');const id=p.get('model');if(id&&catalogue.some(a=>a.id===id))state.select(id);};
  read();window.addEventListener('hashchange',read);return()=>window.removeEventListener('hashchange',read);
 },[state.select]);
 const current=catalogue.find(a=>a.id===state.selected)||catalogue[0];
 const candidate=fidelityCatalogue.find(a=>a.id===current.id);
 const asset=revision==='candidate'&&candidate?candidate:current;
 const note=flags[asset.id]||'';
 function select(id:string,version:Revision=revision){state.select(id);setRevision(version);location.hash='/inspector?'+new URLSearchParams({model:id,revision:version});}
 function updateNote(value:string){const next={...flags,[asset.id]:value};setFlags(next);localStorage.setItem('asset-review-notes',JSON.stringify(next));}
 return <>
  <header><div className="brand">PC / ASSEMBLY <span>ASSET LAB</span></div></header>
  <main id="main-content" tabIndex={-1}>
   <aside className="library">
    <div className="section-heading"><h1>Hardware library</h1><span>{catalogue.length}</span></div>
    <p className="muted">26 products · 2 supporting assets · 8 training assets</p>
    <label className="search">Find a model<input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search name or ID"/></label>
    <nav aria-label="Imported models">{catalogue.filter(a=>(a.name+' '+a.id).toLowerCase().includes(query.toLowerCase())).map(a=><button key={a.id} aria-pressed={a.id===asset.id} onClick={()=>select(a.id)}>
     <small>{a.kind==='ancillary'?'SUPPORTING ASSET':a.id.split('_')[0].toUpperCase()}</small><span>{a.name}</span><code>{a.id}</code>{flags[a.id]&&<em>Review noted</em>}
    </button>)}</nav>
   </aside>
   <div className="workspace">
    <div className="model-heading">
     <div><p className="eyebrow">{revision==='candidate'&&candidate?'FIDELITY CANDIDATE':'CURRENT DELIVERY'} / {asset.revision?.replace(/^web_/i,'')||'r001'}</p><h2>{asset.name}</h2><code>{asset.id}</code></div>
     <div className="toggles"><label><input type="checkbox" checked={state.axes} onChange={state.toggleAxes}/>Axes</label><label><input type="checkbox" checked={state.anchors} onChange={state.toggleAnchors}/>Anchors ({asset.anchors.length})</label></div>
    </div>
    <fieldset className="revision-picker"><legend>Model version</legend>
     <label><input type="radio" name="model-revision" value="current" checked={revision==='current'} onChange={()=>select(asset.id,'current')}/>Current delivery</label>
     <label><input type="radio" name="model-revision" value="candidate" checked={revision==='candidate'} disabled={!candidate} onChange={()=>select(asset.id,'candidate')}/>Fidelity candidate {candidate&&<span>{candidate.revision?.replace('web_','')}</span>}</label>
    </fieldset>
    <p className="revision-status" role="status">{revision==='candidate'&&candidate?'Review version: geometry has changed; exact likeness and installation fit remain under review.':`Current assembly model. ${candidate?'Select Fidelity candidate to compare the new geometry.':'A replacement is not available yet.'}`}</p>
    <Suspense fallback={<p>Loading 3D renderer…</p>}><Viewer key={asset.sha256} asset={asset}/></Suspense>
    <div className="details">
     <section><h3>Asset information</h3>
      <dl><dt>Scale / coordinates</dt><dd>1 unit = 1 metre · Y up</dd>
       <dt>Source extents X / Y / Z</dt><dd>{asset.dimensionsMm?.map(n=>n.toFixed(2)).join(' × ')} mm</dd>
       {asset.pcbDimensionsMm&&<><dt>PCB height × width</dt><dd>{asset.pcbDimensionsMm.slice(1).map(n=>n.toFixed(2)).join(' × ')} mm · documented outline</dd></>}
       <dt>Hierarchy / motion</dt><dd>{asset.nodes.length} nodes · {asset.movingParts.length} declared movable parts · {asset.animations.length} clips</dd>
       <dt>File</dt><dd>{(asset.bytes/1048576).toFixed(2)} MiB · {asset.textures} images</dd>
      </dl><p className="muted">{asset.frame}</p>
      {revision==='candidate'&&candidate&&<><h3>Changes in this candidate</h3><ul>{candidate.corrections?.map(c=><li key={c}>{c}</li>)}</ul><details><summary>Reference sources</summary><ul>{candidate.fidelity.referenceUrls.map(url=><li key={url}><a className="path" href={url} target="_blank" rel="noreferrer">{url}</a></li>)}</ul></details></>}
      <details><summary>Source provenance and hierarchy</summary><p className="path">GLB: {asset.source}</p><p className="path">Blender: {asset.blend}</p><code className="path">SHA-256: {asset.sha256}</code><p>Anchors: {asset.anchors.map(a=>a.name).join(', ')}</p><pre>{asset.nodes.map(n=>`${n.index}: ${n.name} → [${n.children.join(', ')}]`).join('\n')}</pre></details>
     </section>
     <section><h3>Review and installation readiness</h3>
      <p className="notice">Mating frames and clearances require verification before these revisions can replace the assembly models.</p>
      {asset.warnings.length?<ul>{asset.warnings.map((w,i)=><li key={i}>{w}</li>)}</ul>:<p className="muted">Visual and installation approval pending.</p>}
      <label className="notes">Adjustment notes<textarea value={note} onChange={e=>updateNote(e.target.value)} placeholder="Record orientation, geometry or pivot corrections…"/></label>
      <small className="muted">Product notes are shared between versions and saved in this browser. Use Export project to move them to another browser.</small>
     </section>
    </div>
   </div>
  </main>
 </>;
}



