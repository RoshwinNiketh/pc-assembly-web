"""Tessellate Noctua's public NF-P12 redux STEP with project-local Gmsh.

Install locally: python -m pip install --target .cache/fidelity-cad gmsh
The Windows wheel's .data/data/gmsh-4.15.dll may need extraction beside gmsh.py
when pip --target omits that native library. No global install is required.
"""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'.cache/fidelity-cad'))
import gmsh
folder=ROOT/'assets-src/fidelity/references/vendor-noctua';source=folder/'NF-P12_redux_Public-CAD.stp'
gmsh.initialize();gmsh.option.setNumber('General.Terminal',0)
gmsh.model.occ.importShapes(str(source));gmsh.model.occ.synchronize()
for key,value in [('Mesh.MeshSizeMin',.35),('Mesh.MeshSizeMax',2.4),('Mesh.MeshSizeFromCurvature',24),('Mesh.ElementOrder',1),('Mesh.RecombineAll',0)]:gmsh.option.setNumber(key,value)
gmsh.model.mesh.generate(2)
nodes,coords,_=gmsh.model.mesh.getNodes();xyz={int(k):[float(x) for x in coords[3*i:3*i+3]] for i,k in enumerate(nodes)}
parts=[]
for dim,volume in gmsh.model.getEntities(3):
    faces=[]
    for _,surface in gmsh.model.getBoundary([(dim,volume)],combined=False,oriented=True):
        types,tags,connectivity=gmsh.model.mesh.getElements(2,abs(surface))
        for typ,indices in zip(types,connectivity):
            assert typ==2,('Expected first-order triangles',typ)
            for j in range(0,len(indices),3):
                tri=[int(t) for t in indices[j:j+3]]
                faces.append(tri if surface>0 else list(reversed(tri)))
    used=sorted(set(k for f in faces for k in f));lookup={k:i for i,k in enumerate(used)}
    vertices=[xyz[k] for k in used]
    parts.append({'name':gmsh.model.getEntityName(dim,volume).split('/')[-1],'volumeTag':volume,'verticesMm':vertices,'triangles':[[lookup[k] for k in f] for f in faces],'minMm':[min(p[i] for p in vertices) for i in range(3)],'maxMm':[max(p[i] for p in vertices) for i in range(3)]})
gmsh.finalize()
data={'source':'https://www.noctua.at/en/3d-cad-models','stepSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'tessellator':'Gmsh '+gmsh.__version__,'units':'millimetres','parts':parts,'limitations':'Vendor accurately represents mounting/external dimensions; impeller and internal frame geometry intentionally modified. For visualization/integration, not manufacture or performance simulation. See vendor README.txt.'}
(folder/'NF-P12_redux_mesh.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
print(json.dumps([{'name':p['name'],'vertices':len(p['verticesMm']),'triangles':len(p['triangles']),'minMm':p['minMm'],'maxMm':p['maxMm']} for p in parts],indent=2))
