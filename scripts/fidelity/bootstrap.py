"""Create a resumable work ledger without changing the selected asset delivery."""
import json,hashlib,subprocess
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'assets-src/fidelity';OUT.mkdir(exist_ok=True)
manifest=json.loads((ROOT/'assets-src/web-delivery.json').read_text(encoding='utf-8'))
phases={
 '02-motherboards':['mb_asus_b650a','mb_msi_z790p','mb_gigabyte_b550m','mb_b550i_aorus'],
 '03-cases':['case_lancool_216','case_nr200p','case_lancool_216_aio'],
 '04-core':['cpu_i5_14600k','cpu_i9_14900k','cpu_i5_14400','cpu_r5_5600x','cpu_r7_7800x3d','ram_corsair_ddr5','ram_kingston_ddr4','ssd_990pro','ssd_sn770'],
 '05-cooling':['cooler_ax120','cooler_laminar','cooler_le520','cooler_u12s_redux','cooler_le520_radiator'],
 '06-graphics':['gpu_rtx4070s','gpu_rtx4090','gpu_rx7800xt'],
 '07-power':['psu_focus1000','psu_rm650e','psu_rm850x','psu_sf750'],
 '08-tools':['plug_atx24','plug_eps8','plug_pcie8','plug_gpu16','plug_fan4','plug_front2','screw_m3','paste_tool']}
assert sorted(x for ids in phases.values() for x in ids)==sorted(a['id'] for a in manifest['assets'])
file=OUT/'progress.json'
if file.exists():raise SystemExit('Progress ledger already exists; preserved for resume.')
records=[]
for a in manifest['assets']:
 source=Path(a['source']);blend=Path(a['blend'])
 assert hashlib.sha256(source.read_bytes()).hexdigest()==a['sha256']
 assert hashlib.sha256(blend.read_bytes()).hexdigest()==a['blendSha256']
 records.append({'id':a['id'],'name':a['name'],'kind':a['kind'],'phase':next(k for k,v in phases.items() if a['id'] in v),'baseline':{'source':a['source'],'blend':a['blend'],'sha256':a['sha256'],'blendSha256':a['blendSha256'],'revision':a.get('revision','web_r001')},'status':'reference_audit','referenceUrls':[a['referenceUrl']] if a.get('referenceUrl') else [],'candidate':None,'referenceReview':'pending','geometryCheck':'pending','sixViewReview':'pending','browserCheck':'pending','promotion':'not_promoted','unresolved':[]})
ledger={'version':1,'startedAt':datetime.now(timezone.utc).isoformat(),'branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),'baseCommit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'scope':{'products':26,'ancillary':2,'tools':8,'total':36},'activePhase':'01-reference-audit','phases':phases,'constraints':['Original Android and asset-library directories are read-only.','No commits, pushes, purchases or deployment.','Exactness cannot be inferred from successful loading or matching envelopes.','Keep unverified assets as candidates; do not silently replace the selected delivery.'],'nextAction':'Run baseline inspection and collect exact-product references; start with motherboard I/O/shroud gaps.','assets':records}
(OUT/'baseline-delivery.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
file.write_text(json.dumps(ledger,indent=2)+'\n',encoding='utf-8')
print('Checkpoint created:',ledger['branch'],len(records),'assets')
