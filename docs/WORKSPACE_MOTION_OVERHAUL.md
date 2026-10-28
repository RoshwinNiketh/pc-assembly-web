# Workspace and assembly motion overhaul

Implementation and verification: 28 October 2026. Branch: `codex/model-fidelity-overhaul`. No commit, push or deployment was performed.

## Implemented behaviour

- Cursor-directed wheel zoom, bounds-based Focus selected, Frame table and Reset camera. Focus uses visible world-space mesh bounds and updates minimum distance and near clipping for small parts. Orbit and pan are not reset each animation frame. Arrow keys pan and + / − zoom when the workspace has keyboard focus.
- Guided frames a mechanism/destination once per action. Orbit, pan or zoom cancels the camera transition. Free Build does not automatically frame actions.
- Larger central viewport, collapsible parts list, contextual prerequisites, an action monitor with stage/progress/Pause/Resume/Cancel and keyboard-accessible equivalents to the direct interactions. Branding and colours are preserved.
- Shared typed action controller in `src/domain/motion.ts`, integrated with Zustand. Standard and Detailed use the same definitions, renderer and deterministic elapsed-time clock. Only completed actions update committed assembly state. Loose dragging and installation poses are separate from saved poses.
- CPU catch release, lever and separate plate movement for AM5/LGA1700; AM4 uses its cam lever and has no invented plate. CPU approach, alignment, insertion, seating, retention closure and transport-cap handling are staged. Socket state has explicit closed/released/open/seated/locked states; legacy compatibility flags are derived at migration/completion.
- RAM opening/insertion/retention/removal, with stationary lower stops on the single-ended ASUS slots. The other supported boards operate both declared latch ends. GPU retention and required expansion covers move before insertion; covers return after removal.
- M.2 covers where actually present, ASUS clockwise quarter-turn Q-Latches, angled connector entry, lowering about the connector pivot, fastening and cover replacement. Drive orientation follows the connector-to-standoff direction, including the reverse-side B550I slot. Reverse-side installation is blocked after board mounting.
- Board, PSU, GPU, tower-cooler, RM1 and radiator mounting. Tower fans move aside for screw access and return after fastening. Standard cooler screws alternate in passes. Detailed tightening prevents one screw overtaking lower-progress screws. RM1 presses diagonally in order 1, 4, 2, 3 and rotates pins to release them on removal. These are visual practice turns, not torque values.
- Oriented plug approach/insertion/removal and continuous cable/hose curves. Fan, pump and front-panel leads originate at their component anchors; PSU power leads originate at the PSU. POST refuses an active action and checks committed installation, retention, fastening and connections.
- Pointer capture separates parts/mechanisms from background navigation. Cancellation, blur and inspection release active input; blur/Escape pause motion. Partial retention/latches can be retained and block dependent insertion. A temporary placement cancels to its last committed pose. Inspection uses a separate object clone and preserves the assembly.
- Save/export version 2. Existing local storage keeps its key and migrates version 1 saves, including the changed mounting-point counts. Export cancels temporary actions, and validation rejects malformed mechanisms, invalid installed targets and missing fasteners. Browser-origin storage remains separate between localhost, 127.0.0.1 and other browsers.

## Functional asset copies

`scripts/build-motion-rigs.py` reads the selected web delivery and writes six separate `_motion_r001` Blender/GLB copies inside this project. Originals and `assets-src/web-delivery.json` are unchanged. `src/assets/motion-catalogue.json` overlays these functional copies only when the original selected asset hash matches; fidelity candidates remain separate. Content-hash URL queries prevent stale loader/browser caches.

| Asset | Functional repair |
| --- | --- |
| ASUS B650-A | Separate protective socket cap attached to the load plate and three quarter-turn M.2 latches |
| Assassin X 120 | Two independently moving mount screws and serviceable fan hierarchy |
| NH-U12S redux | Two independently moving mount screws and serviceable fan hierarchy |
| Laminar RM1 | Four independently moving push-pin heads |
| LE520 block | Separate fasteners for the existing AM4/AM5/LGA1700 mounting groups |
| LE520 radiator | Eight independent case-mount screws |

No product was replaced with placeholder geometry. The small new cap/screw geometry is functional approximation at existing interfaces; it is not a new likeness claim. GLBs retain embedded textures. Runtime rig checks and the test suite verify declared nodes/anchors instead of silently using missing nodes. Missing required mechanism/installation/connector bindings give an unavailable-action error.

Regenerate these copies only after reviewing baseline changes:

```powershell
& 'G:\Blender Foundation\Blender 5.2\blender.exe' --background --factory-startup --python-exit-code 1 --python scripts/build-motion-rigs.py
npm test
npm run build
```

## References used

Manufacturer sequencing is distinguished from estimated visual travel and timings. Existing local references and hashes are recorded under `assets-src/references/motherboards/`.

- [ASUS B650-A manual](https://dlcdnets.asus.com/pub/ASUS/mb/Socket%20AM5/ROG%20STRIX%20B650-A%20GAMING%20WIFI/E20268_ROG_STRIX_B650-A_GAMING_WIFI_UM_WEB.pdf): CPU opening/seating/closure/cap, DIMMs, M.2 and board mounting; CPU diagrams on printed pages 2-1 and 2-2 were visually checked.
- [MSI Z790-P manual](https://download-2.msi.com/archive/mnu_exe/mb/PROZ790-P_PROZ790-PWIFI.pdf): LGA1700 CPU/retention, DIMMs and M.2. Saved local PDF/text used; web extraction was too large.
- [Gigabyte B550I manual](https://download.gigabyte.com/FileList/Manual/mb_manual_b550i-aorus-pro-ax_e_1101.pdf) and the saved B550M DS3H manual: AM4 lever, DIMMs, M.2 angled insertion and heatsink access. Local references used for diagrams/text when web extraction was too large.
- [Intel RM1 instructions](https://www.intel.com/content/www/us/en/support/articles/000089627.html) and [official installation transcript](https://www.intel.com/content/dam/support/us/en/videos/processors/transcripts/6297485774001_us_en_ThermalInstall_RM1_RS1_v2.html): supported LGA1700 boxed CPUs, pre-applied compound, diagonal push-pin order and CPU-fan connection.
- [Noctua installation manual](https://cdn.noctua.at/media/noctua_nh_u12s_redux_manual_en_web.pdf?download=true): fan access, mounting bars/backplate and alternating heatsink fastening. No torque or force model is inferred from practice turns.
- Existing [case/cooler specification references](../assets-src/references/sources.json) and the actual selected GLB hierarchy define the available panel/pivot/anchor bindings.

## Verification evidence

- `npm test`: 29 passing tests, including ten Standard/Detailed full-build paths (four presets plus B550M), prerequisites, duplicate actions, pause/scrub/cancel/export, partial retention/latches, malformed saves and migration.
- Actual CPU action advancement at 30, 60 and 144 FPS gives equivalent committed state. Stage-boundary presentation continuity and reduced-motion endpoint sampling are checked. Reduced motion suppresses camera interpolation and uses stage endpoints for part/mechanism/fastener/plug presentation.
- All 36 runtime GLBs pass hash checks and contain every declared anchor/moving node. Five cooler/radiator rigs additionally verify independent fastener child geometry. Source-integrity verification confirms all 50 original-library GLB/Blender hashes and all 72 selected web-source hashes unchanged.
- TypeScript compilation and Vite production build pass. The existing Three.js/metadata chunks still produce the >500 kB warning. No build warning was suppressed.
- Browser: full Standard Intel build through POST with zero issues; full Detailed compact AMD build through POST with zero remaining issues and one deliberate closed-socket attempt recorded. Pause/cancel/reopen of partial AM4 retention, two RAM slots, paste keyboard hold, all mounting fasteners and five wiring actions were exercised.
- Browser: ASUS AM5 full CPU sequence, single-ended RAM, Detailed Q-Latch/cover replacement and tower-fan service/reattachment; B550M Free Build CPU sequence; all four boards were therefore loaded in assembly scenes. CPU removal and reseating were also exercised on Intel.
- Browser: case and CPU focus, extensive orbit, keyboard pan then wheel zoom in/out, reset/frame, loose-part dragging without camera orbit, persistent inspection left-drag rotation and Escape. Desktop review at 1440 × 1000; 375 px viewport had no horizontal overflow. See the caveats below for unexecuted input combinations.
- Actual browser-exported version-2 Detailed project validates in the test suite: [project](../test-artifacts/workshop-motion/detailed-project-v2.json), [POST screenshot](../test-artifacts/workshop-motion/detailed-post.png).
- Short actual browser recordings (animated WebP with captured timestamps): [AM5 full sequence including cap](../test-artifacts/workshop-motion/am5-complete-sequence.webp), [Intel seating/locking](../test-artifacts/workshop-motion/cpu-installation.webp), [Intel removal](../test-artifacts/workshop-motion/cpu-removal.webp). Frame PNGs/timestamps are retained beside them. Earlier `am5-installation` and `cpu-sequence` captures are preliminary and are not final cap/complete-sequence evidence.

## Remaining acceptance limits

This is a functional motion overhaul, not engineering certification of every product mechanism or clearance.

- Platform brackets/backplates remain preconfigured mounting groups. Individual mounting-kit spacers, adhesive films, all cover/thumb screws and cable latch flex are not separately rigged. The ASUS Q-Latch has a separate clockwise quarter-turn binding; its small functional geometry is estimated. Every product-specific M.2 heatsink fastener variant is not independently rigged.
- Socket pivots use the selected model declarations and were visually reviewed in the exercised sequences. Some source heights, standoff locations, spring travel and panel paths remain estimated. There is no swept-volume collision solver or exhaustive mesh-intersection proof. Small pose/clearance adjustments may still be needed per product, especially rear M.2 access, cooler kits and dense GPU/cable areas.
- Cable/hose routes stay continuous but do not enforce constant physical length, bend radius or collisions. Thermal paste is an application visual, with no pressure/coverage/thermal simulation. POST remains an assembly-rules check, not firmware emulation.
- Full current UI builds were performed for the Intel Standard and compact AMD Detailed configurations, not every combinatorial part selection. All four board profiles and supported latch targets have automated checks, but every mechanism was not manually dragged from every viewing angle.
- Pointer-cancel/window-blur handlers are implemented. Every outside-window capture path, simultaneous Space-plus-drag inspection, right-drag pan and every Guided override timing were not exhaustively automated. These remain manual interaction acceptance checks. Reduced-motion OS/browser preference changes were not browser-automated; controller/presentation endpoint behaviour was tested deterministically.
- Cross-browser project file-picker import remains a manual check because the earlier browser extension refused file URL access. The actual exported JSON passes import validation and migration tests. Browser logs contain the dependency's Three.Clock deprecation warning; no model-load errors were observed in the exercised scenes.

Final professional-accuracy sign-off should follow these remaining per-product rig/clearance checks. Cosmetic fidelity candidates have not been promoted by this work.

Temporary Vite server was stopped after verification. No listeners remained on ports 5173, 5174 or 4173. The temporary test tab was closed and its viewport override reset.
