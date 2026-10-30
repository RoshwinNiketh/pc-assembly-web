# In-workspace power-on desk

Added 29 October 2026. Changes remain local on `rn/workspace-upgrades`.

After the user clicks **Power on / POST**, completed assembly checks start an 11-second workspace presentation: desk accessories arrive, display/USB leads connect, the monitor shows POST, a boot screen, and a fictional PC Labz OS desktop. The scene stays in the existing workbench. The camera frames the setup, then the screen; manual camera input interrupts each camera transition. **Show display** and **Frame table** offer explicit framing controls. **View build results** remains available after startup.

Monitor, keyboard and mouse are authored generic lab accessories built in Three.js. They are not catalogue products, licensed external models or replicas of branded hardware. They remain absent before explicit successful Power on, on incomplete builds, and after Power off. The sequence is transient: project loading/reloading does not automatically show peripherals or boot the PC. Powered assembly edits are blocked until Power off.

The selected product GLBs currently lack display-output and rear-USB anchors. Display cable placement uses an explicit estimated offset from the GPU rear-bracket anchor; USB endpoints are estimated chassis/board rear positions. These are visible illustrative connections, not verified connector mating/clearance data. Real port anchors and mains wiring can be added as a later asset refinement. Startup assumes mains power; it is an educational visual, not firmware or electrical emulation.

Implementation: `src/domain/boot.ts`, `src/state/lab.ts`, `src/rendering/PowerOnDesk.tsx`, camera and assembly-page integration. No external fonts/images are downloaded for the screen: its UI uses a local canvas texture. Reduced motion removes accessory arrival translation and camera tweening while preserving stage order.

Validation: 33 tests pass, including hidden-before-power-on gating, failed builds, duplicate activation, edit blocking, project reset and equivalent startup completion at 30/60/144 FPS. TypeScript and Vite production build pass; the existing chunk-size warning remains. Browser project import, explicit Power on, visible desktop, camera framing, and Power off were verified; no browser console errors were recorded. Evidence: `test-artifacts/boot-sequence/workspace.png` and `desktop.png`. OS reduced-motion switching and every product's estimated cable endpoint were not visually certified.

No source-library assets were modified. No commit, push or deployment was performed for this feature.
