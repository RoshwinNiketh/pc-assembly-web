# Motherboard visual reconstruction — r002

27 October 2026. Scope: the four motherboards only. Their earlier r001 models were too generic. The runtime catalogue now selects separate r002 GLBs and packed, editable Blender sources. Other product models and the original Android/Blender library are preserved.

| Model and selected appearance | Documented PCB height × width | Primary references |
| --- | --- | --- |
| ASUS ROG STRIX B650-A GAMING WIFI | 305 × 244 mm | [Gallery](https://rog.asus.com/us/motherboards/rog-strix/rog-strix-b650-a-gaming-wifi-model/gallery/), [specifications](https://rog.asus.com/us/motherboards/rog-strix/rog-strix-b650-a-gaming-wifi-model/spec/) |
| MSI PRO Z790-P WIFI, DDR5 | 304.8 × 243.84 mm | [Gallery](https://www.msi.com/Motherboard/PRO-Z790-P-WIFI/Gallery), [specifications](https://www.msi.com/Motherboard/PRO-Z790-P-WIFI/Specification) |
| GIGABYTE B550M DS3H, rev.1.0 appearance | 244 × 244 mm | [Rev.1.0/1.1/1.2/1.3 product family](https://www.gigabyte.com/Motherboard/B550M-DS3H-rev-10-11-12-13), [support/manual](https://www.gigabyte.com/Motherboard/B550M-DS3H-rev-10-11-12-13/support) |
| GIGABYTE B550I AORUS PRO AX, rev.1.0 | 170 × 170 mm | [Product/gallery](https://www.gigabyte.com/Motherboard/B550I-AORUS-PRO-AX-rev-10), [support/manual](https://www.gigabyte.com/Motherboard/B550I-AORUS-PRO-AX-rev-10/support) |

MSI specifies the inch-derived dimensions above; its manual also rounds them to 305 × 244 mm. GIGABYTE's combined B550M manual covers both AC and non-AC models; this model follows the non-AC photograph and does not add Wi-Fi hardware. Neither a later DS3H revision nor the MSI DDR4 variant is substituted.

## What was reconstructed

- Product-specific PCB outline, heatsink/shroud silhouettes, M.2 covers, socket position, memory and expansion-slot layout. Source pixel calibration and traced polygons are in `assets-src/references/motherboards/layouts.json`.
- Sculpted and bevelled metal faces, exposed VRM fins, milled channels and the AORUS layered M.2 face/heatpipe. I/O covers are thin shells around the hardware, with supports and space for port cavities.
- AM4 PGA socket surfaces and retention brackets; AM5/LGA1700 load-plate rings, contact fields and separate lever/plate pivots. MSI's transport cap is a separate part, shown during inspection and removed when opening/installing in the workbench.
- Open DIMM and PCIe sockets with keys, recessed contact geometry and separate latches; individual power-connector cavities; SATA receptacles, headers, capacitors, controller bodies, coin cells and mounting holes.
- Connected rear I/O housings, recessed USB/RJ45 contacts, shaped HDMI/DisplayPort/USB-C profiles, hollow audio/SMA barrels and rear panel markings. B550M retains its distinctive DVI port.
- Three embedded photographic surface maps per GLB: PCB/circuitry, component/heatsink markings and rear I/O. Dense traces and many sub-millimetre details are baked image detail, not individually modelled components. The GLBs contain raised geometry and separate mechanisms, not just a board-shaped image plane.

The front maps are calibrated to the PCB envelope and projected separately onto the component surfaces. Images of raised covers, sockets and slots are removed from the PCB surface underneath. The visible textures still include some photographic lighting and cannot behave like fully measured material scans under every lighting condition.

## Accuracy limits — do not call these manufacturer CAD

The PCB height and width follow manufacturer specifications. Visible layouts are traced from product photographs and checked against the manuals. Component heights, bevel radii, deep connector internals, exact mounting-hole centres and hinge travel remain visual estimates. The 1.6 mm PCB thickness is an estimate. Photographs are not metrology and can include perspective or rendering distortion.

No orthographic underside reference or manufacturer STEP/CAD source was obtained. Underside solder joints, socket backplates and the ITX thermal baseplate are structural approximations. Individual LGA spring shapes/PGA bores, every tiny SMD, internal PCB layers and hidden cooling interfaces are not manufacturing replicas. The models are suitable for visual review; **an exact, tolerance-certified replica has not been established**.

Before treating interactive installation as accurate, verify socket/contact heights, mating directions, CPU/cooler clearances, slot keys, screw centres and case fit against manufacturer CAD or measured hardware. Existing anchor names are retained, but revised positions are photo-derived and require that fit review. A successful simulated POST does not validate those clearances.

Source image URLs, local filenames and SHA-256 values are recorded in `reference-provenance.json` alongside the references. The images and trademarks retain their original ownership; no public redistribution licence was established. Nothing was published or deployed.

## Files and regeneration

- Editable sources: `assets-src/blender/mb_*_web_r002.blend` (all maps packed).
- Exports: `assets-src/exports/mb_*_web_r002.glb`.
- Runtime copies: `public/assets/models/web/mb_*_web_r002.glb`.
- Selected manifest: `assets-src/web-delivery.json`; generated catalogue: `src/assets/web-catalogue.json`.
- Build metadata: `assets-src/reports/motherboard-r002-build.json`.
- Geometry/rig checks: `assets-src/reports/motherboard-r002-validation.json`.
- Rendered GLBs: `test-artifacts/motherboards-r002/` (front, oblique, rear I/O and underside views).

```powershell
npm run assets:motherboards
npm run assets:motherboards:validate
npm run assets:motherboards:render
```

Regeneration needs the supplied Blender path, Python and Pillow, plus the saved official references. It only writes web-project copies. The legacy r001 generator refuses to run over a newer selected revision. Packaging replaces only the four board entries and verifies source hashes and embedded images; import validates revision-specific runtime paths and all declared nodes. r001 files remain as history.

## Validation

Four editable Blender sources reopened; their PCB envelopes were measured, packed images and UV layers checked, and all declared anchor positions verified. Opening each CPU mechanism raises its geometry away from the PCB. Rays into selected rear USB openings reach connector geometry through the I/O covers. The JSON report contains measured values rather than a visual-accuracy score.

Production TypeScript/Vite build and the project test suite are checked separately. Browser measurements and screenshots are saved in `test-artifacts/motherboards-r002/`. These checks establish that the assets load and their declared structures work; they do not certify exact likeness or mechanical fit.
