# Validation — 26 October 2026

- `npm test`: 13 passing tests; all four presets in both detail modes complete with required wiring.
- `npm run build`: TypeScript and production output pass; lazy renderer chunk warning retained.
- Blender 5.2.2 LTS: 36 web sources reopen; all GLBs exported and round-tripped. Accuracy measurements are in `assets-src/reports/accuracy-checks.json`.
- 50 original GLB/Blender hashes match the v0.8 delivery manifest (`original-source-integrity.json`).
- Chrome: all 36 final GLBs loaded and measured; values recorded in `test-artifacts/browser-model-checks.json`.
- UI: Standard compact PC completed with one deliberately rejected CPU-alignment error; Detailed Intel/AIO completed with retention, paste, DIMM latches, fasteners and six connections, zero mistakes.
- Optional showroom loads the catalogue separately. Close-up left-drag rotates the actual model. 375 px Library layout has no horizontal overflow.
- Real browser export produced a valid 10-component, six-connection, full-paste project. Fresh tab restored it from local storage. Its JSON passes the actual save-import validator and restores a passing assembly in tests.
- Automated file-picker import is blocked by the Chrome extension's missing file-URL access. No browser security setting was changed. Manual cross-browser file import remains unverified.
- Dependency warning: deprecated THREE.Clock; no errors in the final inspector load run.

Fine mechanical accuracy, inaccessible internal details, continuous collision/hoses, simulated temperatures and real firmware behavior are not certified. These boundaries are visible in the UI/docs. No Android or original-library file was modified. No commit/push/deployment occurred.

## Motherboard r002 follow-up — 27 October 2026

- Four new photograph-calibrated models replace the earlier board revisions. No other product models were rebuilt in this follow-up.
- All four editable sources reopen. Documented PCB width/height, estimated 1.6 mm thickness, packed images/UVs, declared anchors and socket opening motion pass the Blender checks. Shroud surface area checks catch missing cover faces; rays through selected USB apertures reach connector geometry without hitting the I/O cover/supports.
- All four final GLBs render and measure in the live desktop browser, with no console errors. Report: `test-artifacts/motherboards-r002/browser-checks.json`; screenshots accompany it. The ASUS screenshot was recaptured after its cover correction.
- Front, oblique, I/O and reverse renders inspect the actual exported GLBs. Comparison sheets: `review-overview.png` and `reference-comparison.jpg` in that folder.
- 15 project tests pass. TypeScript/Vite production build passes; the existing renderer chunk-size warning remains.
- Four current .blend/GLB hashes match the validated manifest, all 36 runtime assets pass import integrity, and all 50 original-library hashes remain unchanged.
- These checks establish structure and loading, not exact likeness or mechanical tolerances. See `MOTHERBOARD_REPLICA_AUDIT.md` for the remaining estimated heights, small details and underside geometry.
