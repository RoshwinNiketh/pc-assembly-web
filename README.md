# PC Labz

Standalone desktop-browser PC assembly learning app built with React, TypeScript, Vite, Three.js, React Three Fiber, Drei and Zustand. Includes Library and Build Lab; all model edits are separate from the Android project and original asset library.

## Start

Node.js 22.12+ and a WebGL2-capable desktop browser are required. Validated with Node 24.13.0.

```powershell
npm ci
npm run dev -- --port 5174
```

Open http://127.0.0.1:5174/. Library is `/#/library`, Build Lab is `/#/build`, and the technical asset inspector is `/#/inspector`.

```powershell
npm test
npm run build
npm run preview
```

## Use

**Library:** filter/search the 26 products, inspect their actual GLBs, read manufacturer references and add quantities to the cart. The optional 3D showroom loads the catalogue only when opened. Showroom display sizes are normalized; the assembly table preserves metre scale.

**Build Lab:** select a researched preset or assemble a compatible cart. Conflicts block workspace import. Select Standard or Detailed, then Guided or Free Build. Standard visibly performs retention, insertion and fastening in order. Detailed includes case access, retention, DIMM latches, thermal paste, screws/push pins and cable connections. Both guidance settings show pending interaction points; Guided adds explanations and a recommended lesson.

- Select a component in 3D or in the parts list. Left-drag loose components on the table. Drop near a matching glowing target, or use the Install buttons.
- Press **R** to rotate a loose component by 90°. Incorrect alignment, occupied slots and missing prerequisites are refused and counted once per attempt.
- **Focus selected**, **Frame table** and **Reset camera** use actual world-space bounds. Drag the background to orbit; right-drag it to pan; scroll for cursor-directed zoom. With the workspace focused, arrow keys pan and + / − zoom. Guided frames the active mechanism once; manual input overrides it. Free Build keeps framing manual.
- Hold **Space**, then left-drag for temporary inspection. Release Space to return. Alternatively right-click the part → **View item**, or use its View item button, and close with Escape/Close. Inspection uses a separate clone and does not change assembly transforms.
- Detailed paste tool: with the CPU seated and locked, activate the tool and hold left-click on **Hold to apply paste**, or hold Space. Progress pauses on release and stops at full application. Space applies paste only while this tool is active. Pre-applied-paste coolers do not need another layer.
- Select a power/control cable and drag its visible plug to a port, or use the port buttons. Required cable ends are connected through keyed-type checks, with controlled visible routes. Do not mix modular PSU cable families in real hardware.
- Detailed screws use three training turns; RM1 push pins press diagonally in order 1, 4, 2, 3. ASUS M.2 Q-Latches rotate a quarter turn. Cooler mounting remains balanced. These are educational actions, not torque physics.
- After a complete build, **Power on / POST** brings a generic monitor, keyboard and mouse onto the workspace, connects their leads, shows POST and boots a fictional PC Labz desktop on the monitor. **Show display** frames the screen; **Frame table** shows the whole setup. **View build results** opens the report. **Power off** removes the peripherals and unlocks assembly work. Incomplete builds go to troubleshooting without revealing peripherals. See [power-on notes](docs/POWER_ON_DESK.md).

## Save, export and review notes

Cart, modes and assembly progress autosave in the current browser. ChatGPT's in-app browser and Chrome have separate local storage, even at the same URL. Host and port also identify separate storage origins.

**Export project** downloads a versioned JSON project containing the cart, assembly, errors and Adjustment Notes. **Import** restores a validated file and merges its review notes. Invalid/unknown assets, transforms and wiring are rejected. The original per-model notes remain available in the technical inspector under the same IDs.

## Assets and provenance

36 selected runtime GLBs: 26 products, two supporting assets and eight training assets. Additions include B550I AORUS PRO AX rev. 1.0, Corsair SF750 CP-9020284, i5-14400, connector plugs, a screw and a paste tool. The complete original delivery is not treated as an active catalogue: archived NH-D15 and Peerless Assassin remain excluded.

- `assets-src/blender/`: editable project-only Blender revisions.
- `assets-src/exports/`: source GLB exports.
- `public/assets/models/web/`: verified runtime copies.
- `assets-src/web-delivery.json`: hashed web revision/addition manifest.
- `src/assets/web-catalogue.json`: generated runtime catalogue.
- `public/assets/thumbnails/`: Blender renders of real exports.
- `docs/HARDWARE_RESEARCH.md`: manufacturer sources and compatibility decisions.
- `docs/ASSET_REVISION_REPORT.md`: corrections and geometry limitations.
- `docs/MOTHERBOARD_REPLICA_AUDIT.md`: the four current r002 motherboard reconstructions, references and exactness limits.
- `docs/USER_CORRECTIONS.md`: captured feedback from the in-app browser.

```powershell
npm run assets:import
```

This reads the authoritative v0.8 delivery, resolves library-contained source paths, rejects archived/missing/ambiguous assets, verifies original hashes, and then imports explicit hashed web revisions. The original files are never modified. Set `PC_ASSET_LIBRARY` if the library moves; manifest paths must also resolve correctly.

The four motherboards now use independent **r002** visual reconstructions. Their PCB layout, raised components and markings follow official product photographs and manuals. Undocumented heights and unseen undersides remain estimates; they are not manufacturer CAD. The inspector shows the actual selected revision and distinguishes PCB dimensions from the full model envelope.

To regenerate just these four boards (requires Blender at the supplied path, Python and Pillow):

```powershell
npm run assets:motherboards
npm run assets:motherboards:validate
npm run assets:motherboards:render
```

The saved official references and traced layouts are in `assets-src/references/motherboards/`. The legacy r001 generator refuses to replace newer selected assets. Keep hand edits in a new revision before regenerating. `scripts/verify-source-integrity.mjs` checks the original 50 GLB/Blender hashes.

## Model fidelity review branch

`codex/model-fidelity-overhaul` adds **36 separate review candidates** (motherboards r004; other models r002). The current assembly delivery is unchanged. These revisions correct structural omissions and several documented component details; they have **not** met the requested exact likeness from every angle.

Open `http://127.0.0.1:5174/#/inspector?revision=candidate&model=mb_asus_b650a`, or choose **Fidelity candidate** in the asset inspector. The six axis buttons and Oblique help compare every side. GLBs load on selection; review URLs include a content hash to avoid stale meshes. Product Adjustment Notes remain available under the same IDs.

The full inventory, findings, reference access issues, validation evidence and next action are in [MODEL_FIDELITY_PROGRESS.md](docs/MODEL_FIDELITY_PROGRESS.md). Review exports are additional local assets, not new shop products. Only the Noctua fan subassembly uses official vendor CAD; its vendor accuracy/usage limitations are retained.

```powershell
npm run assets:fidelity:validate
npm run assets:fidelity:import
npm run assets:fidelity:render
python scripts/fidelity/contact_sheet.py candidate
python scripts/fidelity/checkpoint.py
```

While continuing this branch, preserve the baseline snapshot and use the builders in `scripts/fidelity/` for new candidates. Re-running older r001/r002 generators would invalidate the saved baseline evidence. Candidate source metadata is `assets-src/fidelity/candidates.json`; its importer checks hashes, dependencies, declared interfaces and fresh Blender validation before copying new revision filenames. It does not modify `assets-src/web-delivery.json` or the selected catalogue.

All 36 candidates loaded and measured in the in-app Chromium browser. Contract checks and the build pass; exact visual likeness, physical clearances and mating alignment remain open. See the checkpoint for the limits of each model before using a candidate for installation work.

## Workspace motion overhaul — 28 October 2026

Actions now show ordered physical stages and visible progress with Pause, Resume and Cancel. Detailed mode supports mechanism dragging and holding fasteners, with equivalent buttons. Placement stays temporary until completion. Window blur or inspection pauses active motion; export cancels temporary placement. Saves export as version 2 and migrate older projects locally.

Six separate functional rig copies add the missing ASUS socket cap/Q-Latches, tower-fan service access, cooler fasteners, RM1 pins and radiator screws. They overlay the selected web assets after checking baseline hashes; cosmetic fidelity candidates remain separate. The source library and selected delivery manifest are preserved.

See [WORKSPACE_MOTION_OVERHAUL.md](docs/WORKSPACE_MOTION_OVERHAUL.md) for changed modules, manufacturer references, recordings, checks and remaining mechanism/clearance acceptance limits. [AM5 sequence recording](test-artifacts/workshop-motion/am5-complete-sequence.webp).

## Architecture

Domain modules own product specs, compatibility, installation prerequisites, transforms and POST. Zustand owns the versioned session. Rendering loads GLBs on demand and handles pointer input/overlays; pages own the Library, cart, mode choices, workbench and results. Source metadata, anchors and movable-part declarations remain inspectable. UI/UX Pro Max guidance and the user-approved palette are recorded in `design-system/pc-labz/MASTER.md`.

## Validation and limits

- 29 tests pass, including ten Standard/Detailed completion paths across all four boards, staged actions, interrupted mechanisms, deterministic 30/60/144 FPS advancement, migration and actual browser exports. See the motion report for current acceptance evidence.
- TypeScript compilation and Vite production build pass. The lazy Three.js renderer chunk exceeds 500 kB; the warning remains visible.
- All 36 baseline web GLBs loaded and measured in Chrome; the four replacement r002 boards have separate browser verification in `test-artifacts/motherboards-r002/`. Standard compact and Detailed Intel/AIO builds reached POST through the UI, including wiring, retention, memory latches, fastening and paste progress.
- All 36 editable Blender sources reopened. Four PCB outlines and two tower-cooler body envelopes pass documented visualization tolerances. Original 50 source hashes remain unchanged.
- Export and fresh-tab autosave restoration were verified. The browser automation extension blocked file selection because **Allow access to file URLs** is disabled. The actual exported JSON passed the app's import validator and restored a completed session in automated tests; a full cross-browser file-picker round trip remains a manual check.
- Library checked at 375 px with no horizontal overflow; mouse close-up rotation and the optional showroom were reviewed. Exhaustive drag trajectories, every full-build combination and all browser/GPU combinations have not been certified.
- Three.js emits a Clock deprecation warning from the dependency stack. No model-load console errors occurred in the final 36-model check.

Models are educational visualizations, not engineering CAD. Some internal mounts, port interiors and cable/hose routes are estimated. Hose geometry is illustrative and does not enforce constant length or full collision physics. BIOS support is assumed prepared, overclocked memory is not simulated, and POST does not certify real cooling/performance. Read the research report before relying on dimensions for actual hardware.

## Deploy to Vercel

The repository includes `vercel.json` for Vite (`npm ci`, `npm run build`, output `dist`). Use Node.js 24.x in the Vercel project settings. No environment variables are required. Hash routes work without rewrites.

Deploy the current local files from PowerShell:

```powershell
npx vercel login
npx vercel --prod
```

Select your Vercel account/team and create or link the `pc-assembly-web` project when prompted. `.vercelignore` excludes editable Blender sources and local review artifacts; the runtime models and thumbnails in `public/` are included.

Alternatively, push the application files to GitHub and import the repository at https://vercel.com/new. Select the Vite preset, repository root, build command `npm run build`, and output directory `dist`.
