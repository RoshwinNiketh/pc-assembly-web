# PC Labz web asset revisions

Current delivery contains **36 GLBs**: 26 catalogue products, two supporting assets and eight training assets. Original Phase 1 selection remains separately recorded (23 products, two ancillary, two archived coolers excluded). No archived cooler was reactivated.

## Motherboard follow-up — 27 October 2026

The four boards now select r002 reconstructions instead of their generic r001 geometry. See [MOTHERBOARD_REPLICA_AUDIT.md](MOTHERBOARD_REPLICA_AUDIT.md) for official references, preserved pivots, texture provenance, measured dimensions and remaining accuracy limits. Other products retain their existing revisions.

## Earlier r001 changes

- Revised all 25 original active/supporting copies in Blender, preserving originals and IDs.
- Added B550I AORUS PRO AX rev. 1.0, SF750 CP-9020284, and the i5-14400 LGA1700 package variant. The CPU uses the same documented package family, with revised product marking; contact layouts remain illustrative.
- Authored six distinguishable connector plug GLBs, a screw and a paste syringe in Blender. Visible cable/hose curves are generated in Three.js around the actual component anchors.
- Cases: separated floor-filter changes from the vented shroud; added side-access drive-cage support and moved rear-fan/pivot together; added original-NR200P SFX/frame detail. These interior changes still need comparison with a physical sample for fine accuracy.
- Coolers: supported formerly floating mount details; corrected AMD bracket orientation. A source-wide 98 mm envelope was not incorrectly treated as a 98 mm heatsink body.
- Boards: connected I/O support geometry, retained named moving mechanisms, added AM4 retention and DIMM latch nodes for the new ITX board.
- GPUs: visible power sockets/contacts. PSUs: opaque inlet support plus simplified PCB, capacitors and heatsinks. RAM: SKU-based per-stick capacity labels.
- Batched static export meshes by material while retaining editable named parts in the Blender files and protecting movable/panel nodes in GLBs.

## Locations and reproducibility

- `assets-src/blender/`: editable web-only Blender revisions.
- `assets-src/exports/`: source GLB exports; `public/assets/models/web/`: verified runtime copies.
- `assets-src/web-delivery.json`: explicit hashed override/addition manifest.
- `src/assets/web-catalogue.json`: generated runtime catalogue.
- `assets-src/reports/`: original hashes, source inspection, GLB round trips, reopen/dimension checks and logs.
- `public/assets/thumbnails/`: Blender-rendered previews of the actual GLBs, not AI product images.

Run `npm run assets:import` for read-only import from the original delivery followed by explicit web overrides. To regenerate the current boards, run `npm run assets:motherboards`. The older r001 generator is guarded against replacing newer assets. Run Blender with `scripts/validate-blender.py` to repeat the independent checks. The scripts never save into the original library.

All 50 original delivery GLB/Blender hashes were rechecked and remain unchanged. Full geometry is educational, not tolerance-certified CAD. Manufacturer source links and unresolved distinctions are in HARDWARE_RESEARCH.md. A successful load/POST is not a certificate of real hardware fit or thermal safety.
