"""Refresh candidate extents from actual exported glTF scene data; no re-export."""
import sys,json,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,exported_dimensions
p=ROOT/'assets-src/fidelity/candidates.json';delivery=json.loads(p.read_text(encoding='utf-8'))
for a in delivery['assets']:
    raw=Path(a['source']).read_bytes();gltf=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    a['dimensionsMm']=exported_dimensions(gltf)
    print('EXPORTED_EXTENTS',a['id'],a['dimensionsMm'])
p.write_text(json.dumps(delivery,indent=2)+'\n',encoding='utf-8')
