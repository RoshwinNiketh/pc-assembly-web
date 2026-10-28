# Model fidelity checkpoint

Branch: `codex/model-fidelity-overhaul`. 2026-10-27T20:14:53.935638+00:00.

**First candidate pass covers all 36 assets. Zero candidates have been approved as exact replicas or promoted to the assembly delivery.**

The original Android repository and asset library remain read-only. The 36 selected baseline GLBs and their 36 editable Blender sources retain their hashes; all 50 original-library GLB/Blender hashes also pass the original integrity check. No commit, push, purchase or deployment was made.

## Review in the app

Run `npm run dev -- --port 5174`, open `http://127.0.0.1:5174/#/inspector`, select a product and choose **Fidelity candidate**. Current delivery remains the default. Use the six axis buttons and Oblique, or orbit/pan/zoom. Candidate GLBs load only when selected. Hash query keys prevent stale review meshes. Product Adjustment Notes remain shared between versions and stored in the current browser.

## What changed

- Four motherboard r004 candidates (r003 retained): nominal Intel ATX rear-I/O frame, corrected 2 mm USB3 headers/orientation, estimated ASUS cover parallax correction and MSI cap placement; also side/end closure of incomplete I/O covers on ASUS/MSI/B550I, right-angle SATA orientation on ASUS/MSI, a full B550I reverse plate with socket/M.2 cutouts and AM4 support, DIMM reinforcement, and a recessed PS/2 insert on B550M. The B550M main front layout was retained.
- Three case configurations: perforated top/front/right/shroud sheets where appropriate, folded returns and panel parenting. New perforated sheets pass closed-manifold checks. NR200P no longer has unsupported front stripes; its complete 185 × 292 × 376 mm envelope is checked against Cooler Master.
- Nine CPU/RAM/SSD candidates: package edge/skirt details, an estimated eight-foot AM5 IHS, removal of detached RAM labels, per-module identity stickers, Kingston eight-package population, ten DDR5 light zones and SSD reverse/edge details.
- Five cooler/radiator candidates: official Noctua NF-P12 redux CAD fan, RM1 push-pin arms, AX120 direct-contact strips and fan supports, LE520 collar/coldplate detail, folded radiator fins.
- Three GPUs: duplicate protruding power blocks removed, exposed FE fin stacks and stationary supports, reverse-cover returns/fasteners and display-port shell tunnels.
- Four PSUs: SF750 block replaced with a folded enclosure, triangular fan grille, rear grille/inlet and Type-5-style cavities; the three ATX PSUs retain their earlier bodies with fan support/inlet corrections.
- Eight training assets: recessed female cavities and cable exits, 12 power + 4 sense GPU connector arrangement, single-row PWM/front-panel plugs, helical M3 thread, physical syringe parts.

## Fidelity gaps that remain

- These are reference-informed candidates. They still do **not** satisfy the requested exact likeness from every angle. Successful loading, manifold checks or matching dimensions do not prove that.
- Motherboard placement/heights remain partly estimated. The ASUS r004 full PCB-plane extents are now 310.59 × 248.12 mm, reduced from 321.44 × 270.46 mm; its PCB stays 305 × 244 mm. The remaining bounds include real and estimated connector/capacitor overhangs. Intel ATX 2.2 figures 3–5 now define the nominal rear-I/O frame; the ASUS cap correction is an estimate, not a solved camera. Reverse traces, socket backs, port profiles and internal anchor positions need further work.
- Case perforation pitch/diameter, stamped folds, drive cages and fan profiles are estimates. No full matching chassis CAD was obtained. Cooler Master’s public 3D download contains printable feet/optional bracket files rather than a full NR200P chassis.
- CPU IHS contours, land/pin maps and stepping-specific component populations are not certified. The two AMD image downloads were packaging photos and are not evidence for a traced IHS outline.
- GPU silhouettes, fin/blade shapes, power socket fit, backplate graphics and port alignment still need reference convergence. A more detailed exact-product RTX 4090 FE model by Alexander Ershov/exéla was found under CC BY-NC 4.0, but the official download opens a login dialog. No account was accessed and no viewer data was extracted.
- SF750 modular placement/keying and all PSU rating labels require matching-revision views. Cable-family identity is retained; geometry is not an electrical pinout verification.
- Connector key patterns and detailed mouldings are still estimates. Check interface drawings and physical mating before using these candidates for installation validation.

## Source reuse and access

Noctua’s public STEP is saved with its unmodified vendor README in `assets-src/fidelity/references/vendor-noctua/`. Mounting/external dimensions are vendor supplied; impeller and internal frame features are deliberately modified by Noctua. It is for visualization/integration, not manufacturing or airflow simulation. The full cooler is not manufacturer CAD.

Manufacturer/reviewer source URLs are recorded per candidate. Reviewer photos were used as inspection references, not baked into new exported materials. The inherited motherboard photographic maps retain their existing redistribution warning. The older files named b550m-back.png and b550i-back.png are angled component-side views, not underside evidence; the newer B550I teardown references really do show the reverse. Intel ATX 2.2 was retrieved unmodified with its full notices; direct Intel USB3 PDF downloads returned HTTP 403 on both country endpoints, although the indexed primary PDF provided the 2 mm header drawing dimensions. The Digital Citizen RX7800 image requests returned HTTP 403; the LANCOOL HTML fetch and ASUS reverse photo timed out. These failures were not treated as successful geometry references.

## Verification

- 36/36 candidate GLBs reopened, rendered from ±X/±Y/±Z plus oblique, and loaded/measured in the in-app Chromium browser. Browser console errors: zero.
- 36/36 candidate contract checks pass: source/copy hashes, embedded dependencies, retained anchor positions and named movable interfaces, exported bounds, board USB aperture rays/PCB sizes, nominal ATX frames and 19-pin/2 mm USB3 arrays, case envelopes and closed perforated panels, RAM thickness and GPU connector cavity count.
- All seven camera presets, version selection, mouse orbit and zoom were exercised. These checks do not approve exact visual fidelity.
- TypeScript + Vite production build passed; 15 existing regression tests passed. The existing large Three.js chunk and dependency Clock deprecation warning remain.
- Browser evidence: `test-artifacts/fidelity/browser-loads.json` and `browser-viewer.png`. Geometry/render evidence: `test-artifacts/fidelity/{baseline,candidate}/`. Hash-bound contracts: `assets-src/reports/fidelity-contract-validation.json`.

## Inventory

| ID | Candidate | MiB | Status |
|---|---|---:|---|
| `case_lancool_216` | web_r002 | 26.55 | Loaded; exactness review required |
| `case_lancool_216_aio` | web_r002 | 26.48 | Loaded; exactness review required |
| `case_nr200p` | web_r002 | 23.92 | Loaded; exactness review required |
| `cooler_ax120` | web_r002 | 0.46 | Loaded; exactness review required |
| `cooler_laminar` | web_r002 | 0.36 | Loaded; exactness review required |
| `cooler_le520` | web_r002 | 0.36 | Loaded; exactness review required |
| `cooler_le520_radiator` | web_r002 | 2.87 | Loaded; exactness review required |
| `cooler_u12s_redux` | web_r002 | 7.62 | Loaded; exactness review required |
| `cpu_i5_14400` | web_r002 | 2.31 | Loaded; exactness review required |
| `cpu_i5_14600k` | web_r002 | 2.37 | Loaded; exactness review required |
| `cpu_i9_14900k` | web_r002 | 2.38 | Loaded; exactness review required |
| `cpu_r5_5600x` | web_r002 | 1.67 | Loaded; exactness review required |
| `cpu_r7_7800x3d` | web_r002 | 2.52 | Loaded; exactness review required |
| `gpu_rtx4070s` | web_r002 | 2.11 | Loaded; exactness review required |
| `gpu_rtx4090` | web_r002 | 2.10 | Loaded; exactness review required |
| `gpu_rx7800xt` | web_r002 | 2.34 | Loaded; exactness review required |
| `mb_asus_b650a` | web_r004 | 7.57 | Loaded; exactness review required |
| `mb_b550i_aorus` | web_r004 | 3.99 | Loaded; exactness review required |
| `mb_gigabyte_b550m` | web_r004 | 4.56 | Loaded; exactness review required |
| `mb_msi_z790p` | web_r004 | 5.98 | Loaded; exactness review required |
| `paste_tool` | web_r002 | 0.21 | Loaded; exactness review required |
| `plug_atx24` | web_r002 | 0.39 | Loaded; exactness review required |
| `plug_eps8` | web_r002 | 0.15 | Loaded; exactness review required |
| `plug_fan4` | web_r002 | 0.08 | Loaded; exactness review required |
| `plug_front2` | web_r002 | 0.04 | Loaded; exactness review required |
| `plug_gpu16` | web_r002 | 0.25 | Loaded; exactness review required |
| `plug_pcie8` | web_r002 | 0.15 | Loaded; exactness review required |
| `psu_focus1000` | web_r002 | 5.18 | Loaded; exactness review required |
| `psu_rm650e` | web_r002 | 4.64 | Loaded; exactness review required |
| `psu_rm850x` | web_r002 | 4.85 | Loaded; exactness review required |
| `psu_sf750` | web_r002 | 2.09 | Loaded; exactness review required |
| `ram_corsair_ddr5` | web_r002 | 3.13 | Loaded; exactness review required |
| `ram_kingston_ddr4` | web_r002 | 2.90 | Loaded; exactness review required |
| `screw_m3` | web_r002 | 0.27 | Loaded; exactness review required |
| `ssd_990pro` | web_r002 | 1.25 | Loaded; exactness review required |
| `ssd_sn770` | web_r002 | 0.81 | Loaded; exactness review required |

Candidate GLB total: 154.92 MiB. These review exports are intentionally uncompressed; the earlier hosting/compression discussion remains a separate phase. They are additional to the current delivery and are not all downloaded on app startup.

## Reproduce and resume

The authoritative review input is `assets-src/fidelity/candidates.json`; the unchanged baseline snapshot is `baseline-delivery.json`; `progress.json` records the next action. Editable copies are in `assets-src/blender/*_web_r002.blend` (boards r004; prior r003 copies retained), exports in `assets-src/exports/`. Runtime review copies use new versioned names in `public/assets/models/web/`.

```powershell
npm run assets:fidelity:validate
npm run assets:fidelity:import
npm run assets:fidelity:render
python scripts/fidelity/contact_sheet.py candidate
npm test
npm run build
```

Model builders are `scripts/fidelity/{motherboards,cases,core,cooling,graphics,power,tools}.py`; `motherboard-calibration.py` applies the r004 pass from the hash-checked r003 snapshot, run with Blender in background mode and `--python-exit-code 1`. Run only the relevant builder, then validate, import, render and checkpoint. Do not run the legacy r001 generator over this work. `checkpoint.py` refuses stale source/render/browser evidence.

Next: obtain better exact-revision geometry/references, correct the recorded differences, review the resulting six-axis views and only then decide whether to promote individual assets. No candidate has yet met the exactness criteria for promotion; no promotion has been performed.
