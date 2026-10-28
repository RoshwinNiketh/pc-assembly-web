> Historical Phase 1 audit. Current web revisions and validation are documented in docs/ASSET_REVISION_REPORT.md and docs/VALIDATION.md. The subsequent 36-model fidelity candidate pass, outstanding exactness issues and hash-bound evidence are recorded in [docs/MODEL_FIDELITY_PROGRESS.md](docs/MODEL_FIDELITY_PROGRESS.md). No candidate has replaced the selected delivery.

# Asset audit — Phase 1

Audited 26 October 2026. Source library was read only. No Blender re-export, Android code port, commit, push, publication or deployment was performed.

## Authority and counts

Authoritative selection: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\Adaptive_Inspection_Thermal_v08_20261024_r001\CURRENT_DELIVERY.json

All five CURRENT_DELIVERY.json files were located: Refined_Models, AR_Stability_Fidelity, Animation_Placement_v06, AR_Stability_Cooling_v07, Adaptive_Inspection_Thermal_v08. Earlier manifests are historical, not additive catalogues. v0.8 explicitly reuses v0.7 geometry. v0.9 has BUILD_MANIFEST.json, not a replacement CURRENT_DELIVERY.json; its FINAL_REPORT.md confirms 27 byte-identical production files. Therefore v0.8 controls asset selection.

Verified manifest entries: **27 = 23 active products + 2 ancillary assets + 2 archived products**. Imported **25 GLBs**, 65.02 MiB. Archived cooler_nhd15 and cooler_pa120 were excluded even though their status remains REVIEW_CANDIDATE. They are retained in Android packages for old saved builds; packaged does not mean active.

## Source provenance and integrity

Every imported GLB and corresponding editable .blend exists inside the library after realpath containment checks. All 25 GLB hashes and 25 Blender hashes match the delivery manifest. Destination GLBs were byte-verified after copying. Full absolute paths, hashes, hierarchy, local transforms, mesh references, anchors, movable-part pivots and declared motion ranges are in asset-import-report.json and src/assets/catalogue.json. No sources are written by the importer.

## Coordinates and geometry

GLTF uses metres, right-handed Y-up, scale 1. No source rotation or normalization is applied. Corrected delivery frames specify X outward, Y up, Z rearward; do not repeat the historical Z reflection. Cases use floor-centred origins; motherboards use centred board origins with component normal +X. Dimensions below are source round-trip X/Y/Z extents; the viewer independently computes loaded Three.js world bounds. Anchors display actual exported node world matrices, not guessed primitive markers.

Models are procedural educational visualizations, not tolerance-certified CAD. Review-candidate status is preserved. Electrical contacts, SMD detail, screw threads and inaccessible geometry may be illustrative. Separate named mesh nodes and declared pivot metadata exist, but they do not certify collision-free installation. Existing clips and moving-node declarations are counted separately.

## Imported inventory

| ID | Role | X × Y × Z mm | Nodes | Anchors | Movable | Clips |
|---|---|---|---:|---:|---:|---:|
| case_lancool_216 | product | 235.00 × 491.70 × 481.40 | 83 | 22 | 24 | 0 |
| case_nr200p | product | 185.00 × 292.00 × 376.00 | 53 | 12 | 14 | 0 |
| cooler_ax120 | product | 148.00 × 120.00 × 98.00 | 20 | 4 | 4 | 0 |
| cooler_laminar | product | 47.80 × 98.00 × 98.00 | 16 | 8 | 1 | 0 |
| cooler_le520 | product | 52.20 × 87.00 × 98.00 | 19 | 5 | 3 | 0 |
| cooler_u12s_redux | product | 158.00 × 125.00 × 98.00 | 22 | 4 | 4 | 0 |
| cpu_i5_14600k | product | 4.28 × 45.00 × 37.50 | 7 | 2 | 0 | 0 |
| cpu_i9_14900k | product | 4.28 × 45.00 × 37.50 | 7 | 2 | 0 | 0 |
| cpu_r5_5600x | product | 6.34 × 40.00 × 40.00 | 7 | 2 | 0 | 0 |
| cpu_r7_7800x3d | product | 4.28 × 40.00 × 40.00 | 7 | 2 | 0 | 0 |
| gpu_rtx4070s | product | 137.55 × 41.90 × 251.50 | 18 | 3 | 2 | 0 |
| gpu_rtx4090 | product | 137.55 × 62.90 × 311.50 | 18 | 3 | 2 | 0 |
| gpu_rx7800xt | product | 137.55 × 51.80 × 274.50 | 18 | 3 | 2 | 0 |
| mb_asus_b650a | product | 39.64 × 305.00 × 246.50 | 142 | 36 | 15 | 0 |
| mb_gigabyte_b550m | product | 35.94 × 244.00 × 246.00 | 120 | 33 | 11 | 0 |
| mb_msi_z790p | product | 39.64 × 305.00 × 246.50 | 151 | 38 | 17 | 0 |
| psu_focus1000 | product | 150.17 × 88.34 × 140.57 | 31 | 14 | 1 | 0 |
| psu_rm650e | product | 150.83 × 87.63 × 140.57 | 32 | 15 | 1 | 0 |
| psu_rm850x | product | 150.15 × 87.63 × 160.57 | 31 | 14 | 1 | 0 |
| ram_corsair_ddr5 | product | 44.00 × 135.00 × 8.48 | 11 | 2 | 0 | 0 |
| ram_kingston_ddr4 | product | 34.10 × 133.35 × 7.68 | 10 | 2 | 0 | 0 |
| ssd_990pro | product | 2.37 × 22.00 × 80.00 | 10 | 2 | 0 | 0 |
| ssd_sn770 | product | 2.45 × 22.00 × 80.00 | 9 | 2 | 0 | 0 |
| cooler_le520_radiator | ancillary | 120.00 × 53.64 × 292.00 | 15 | 4 | 2 | 0 |
| case_lancool_216_aio | ancillary | 235.00 × 491.70 × 481.40 | 84 | 23 | 24 | 0 |

## Findings by asset

### case_lancool_216

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\GLB\case_lancool_216_v07_r001.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\Blender\case_lancool_216_v07_r001.blend
- Frame: glTF Y-up, metres; verify mating orientation
- Review findings: No structural import warnings; visual and mating-frame acceptance pending.
- Movable nodes: case_side_panel, pcie_slot_cover_0, pcie_slot_cover_1, pcie_slot_cover_2, pcie_slot_cover_3, pcie_slot_cover_4, pcie_slot_cover_5, pcie_slot_cover_6, rear_exhaust_fan_blades_0, case_top_panel, case_bottom_filter, case_front_panel, front_160_166_fan_blades_0, front_160_332_fan_blades_0, standoff_mount_0, standoff_mount_1, standoff_mount_2, standoff_mount_3, standoff_mount_4, standoff_mount_5, standoff_mount_6, standoff_mount_7, standoff_mount_8, case_side_steel_panel.

### case_nr200p

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\case_nr200p_r004.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\case_nr200p_r004.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Internal tray, standoff and bracket coordinates photo-estimated; not clearance-certified. Top/front grille uses open parallel slots as a mobile approximation of fine perforated mesh. Inspection side panels intentionally hidden; independently editable. NR200P has no compatible board or PSU in this 22-product catalogue.
- Movable nodes: case_side_panel, pcie_slot_cover_0, pcie_slot_cover_1, pcie_slot_cover_2, case_top_panel, case_bottom_filter, top_120_-73_fan_blades_0, top_120_73_fan_blades_0, standoff_mount_0, standoff_mount_1, standoff_mount_2, standoff_mount_3, case_side_bracket, case_side_steel_panel.

### cooler_ax120

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\GLB\cooler_ax120_v07_r002.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\Blender\cooler_ax120_v07_r002.blend
- Frame: glTF Y-up, metres; verify mating orientation
- Review findings: No structural import warnings; visual and mating-frame acceptance pending.
- Movable nodes: TL_C12C_fan_blades_0, mounting_lga1700, mounting_am4, mounting_am5.

### cooler_laminar

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\cooler_laminar_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\cooler_laminar_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Heatpipe bends, fin pitch, bracket details estimated from product references. RM1 100 x 100 x 47 mm is the manufacturer maximum envelope. Cooler mounting offsets require platform-specific bracket variants; fit is not certified.
- Movable nodes: RM1_fan_blades_0.

### cooler_le520

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\GLB\cooler_le520_v07_r002.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\Blender\cooler_le520_v07_r002.blend
- Frame: glTF Y-up, metres; verify mating orientation
- Review findings: No structural import warnings; visual and mating-frame acceptance pending.
- Movable nodes: mounting_lga1700, mounting_am4, mounting_am5.

### cooler_u12s_redux

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\GLB\cooler_u12s_redux_v07_r002.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\Blender\cooler_u12s_redux_v07_r002.blend
- Frame: glTF Y-up, metres; verify mating orientation
- Review findings: No structural import warnings; visual and mating-frame acceptance pending.
- Movable nodes: NF_P12_redux_1700_fan_blades_0, mounting_lga1700, mounting_am4, mounting_am5.

### cpu_i5_14600k

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\cpu_i5_14600k_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\cpu_i5_14600k_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Underside contact topology is illustrative, not an electrical pin map. AM4/AM5 package footprint and all package thicknesses require mechanical drawing confirmation.
- Movable nodes: None declared.

### cpu_i9_14900k

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\cpu_i9_14900k_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\cpu_i9_14900k_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Underside contact topology is illustrative, not an electrical pin map. AM4/AM5 package footprint and all package thicknesses require mechanical drawing confirmation.
- Movable nodes: None declared.

### cpu_r5_5600x

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\cpu_r5_5600x_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\cpu_r5_5600x_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Underside contact topology is illustrative, not an electrical pin map. AM4/AM5 package footprint and all package thicknesses require mechanical drawing confirmation.
- Movable nodes: None declared.

### cpu_r7_7800x3d

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\cpu_r7_7800x3d_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\cpu_r7_7800x3d_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Underside contact topology is illustrative, not an electrical pin map. AM4/AM5 package footprint and all package thicknesses require mechanical drawing confirmation.
- Movable nodes: None declared.

### gpu_rtx4070s

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\gpu_rtx4070s_r004.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\gpu_rtx4070s_r004.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: FE frame contour, port spacing and power coordinates photo-estimated. RX7800XT reference height/thickness uses Sapphire reference-board specification, not an AIB custom cooler.
- Movable nodes: FE_flowthrough_-1_fan_blades_0, FE_flowthrough_1_fan_blades_0.

### gpu_rtx4090

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\gpu_rtx4090_r004.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\gpu_rtx4090_r004.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: FE frame contour, port spacing and power coordinates photo-estimated. RX7800XT reference height/thickness uses Sapphire reference-board specification, not an AIB custom cooler.
- Movable nodes: FE_flowthrough_-1_fan_blades_0, FE_flowthrough_1_fan_blades_0.

### gpu_rx7800xt

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\gpu_rx7800xt_r004.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\gpu_rx7800xt_r004.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: FE frame contour, port spacing and power coordinates photo-estimated. RX7800XT reference height/thickness uses Sapphire reference-board specification, not an AIB custom cooler.
- Movable nodes: gpu_front_-10_fan_blades_0, gpu_front_127_fan_blades_0.

### mb_asus_b650a

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\mb_asus_b650a_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\mb_asus_b650a_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Socket, fastener and header coordinates estimated from layout photographs; not tolerance-certified. M.2 heatsinks intentionally hidden for access; enable after installation. SMD population, routing and socket electrical contacts illustrative.
- Movable nodes: cpu_load_plate_pivot, cpu_retention_lever_pivot, dimm_A1_lower_latch, dimm_A1_latch, dimm_A2_lower_latch, dimm_A2_latch, dimm_B1_lower_latch, dimm_B1_latch, dimm_B2_lower_latch, dimm_B2_latch, pcie_latch, pcie_latch_2, m2_cover_0, m2_cover_1, m2_cover_2.

### mb_gigabyte_b550m

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\mb_gigabyte_b550m_r004.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\mb_gigabyte_b550m_r004.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Socket, fastener and header coordinates estimated from layout photographs; not tolerance-certified. M.2 heatsinks intentionally hidden for access; enable after installation. SMD population, routing and socket electrical contacts illustrative.
- Movable nodes: cpu_retention_lever_pivot, dimm_A1_lower_latch, dimm_A1_latch, dimm_A2_lower_latch, dimm_A2_latch, dimm_B1_lower_latch, dimm_B1_latch, dimm_B2_lower_latch, dimm_B2_latch, pcie_latch, pcie_latch_2.

### mb_msi_z790p

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\mb_msi_z790p_r004.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\mb_msi_z790p_r004.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Socket, fastener and header coordinates estimated from layout photographs; not tolerance-certified. M.2 heatsinks intentionally hidden for access; enable after installation. SMD population, routing and socket electrical contacts illustrative.
- Movable nodes: cpu_load_plate_pivot, cpu_retention_lever_pivot, dimm_A1_lower_latch, dimm_A1_latch, dimm_A2_lower_latch, dimm_A2_latch, dimm_B1_lower_latch, dimm_B1_latch, dimm_B2_lower_latch, dimm_B2_latch, pcie_latch, pcie_latch_2, pcie_latch_3, m2_cover_0, m2_cover_1, m2_cover_2, m2_cover_3.

### psu_focus1000

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\psu_focus1000_r004.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\psu_focus1000_r004.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Reference generation explicitly selected; RM850x images in document show conflicting generations. Modular pin positions and grille details approximate; not an electrical wiring diagram. Fan grille projects approximately 1.6 mm beyond nominal chassis.
- Movable nodes: psu_fan_fan_blades_0.

### psu_rm650e

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\psu_rm650e_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\psu_rm650e_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Reference generation explicitly selected; RM850x images in document show conflicting generations. Modular pin positions and grille details approximate; not an electrical wiring diagram. Fan grille projects approximately 1.6 mm beyond nominal chassis.
- Movable nodes: psu_fan_fan_blades_0.

### psu_rm850x

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\psu_rm850x_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\psu_rm850x_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Reference generation explicitly selected; RM850x images in document show conflicting generations. Modular pin positions and grille details approximate; not an electrical wiring diagram. Fan grille projects approximately 1.6 mm beyond nominal chassis.
- Movable nodes: psu_fan_fan_blades_0.

### ram_corsair_ddr5

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\ram_corsair_ddr5_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\ram_corsair_ddr5_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Key position estimated; DDR4 and DDR5 deliberately distinct but requires standards drawing confirmation. Contact layout illustrative; contact count reduced around notch. Heatspreader details are authored approximations, no copied photo projection.
- Movable nodes: None declared.

### ram_kingston_ddr4

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\ram_kingston_ddr4_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\ram_kingston_ddr4_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Key position estimated; DDR4 and DDR5 deliberately distinct but requires standards drawing confirmation. Contact layout illustrative; contact count reduced around notch. Heatspreader details are authored approximations, no copied photo projection.
- Movable nodes: None declared.

### ssd_990pro

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\ssd_990pro_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\ssd_990pro_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Mounting bore and key dimensions based on M.2 form-factor estimate; confirm against connector drawing. Label typesetting simplified; underside SMD population illustrative.
- Movable nodes: None declared.

### ssd_sn770

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\GLB\ssd_sn770_r003.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Fidelity_20261023_r001\Blender\ssd_sn770_r003.blend
- Frame: Z reflected; X outward, Y up, Z rearward; origins/dimensions preserved
- Review findings: Mounting bore and key dimensions based on M.2 form-factor estimate; confirm against connector drawing. Label typesetting simplified; underside SMD population illustrative.
- Movable nodes: None declared.

### cooler_le520_radiator

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\GLB\cooler_le520_radiator_v07_r002.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\Blender\cooler_le520_radiator_v07_r002.blend
- Frame: glTF Y-up, metres; verify mating orientation
- Review findings: No structural import warnings; visual and mating-frame acceptance pending.
- Movable nodes: radiator_fan_0_fan_blades_0, radiator_fan_1_fan_blades_0.

### case_lancool_216_aio

- GLB: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\GLB\case_lancool_216_aio_v07_r001.glb
- Editable source: G:\Game Development\PC-Assembly AR\PC_Assembly_3D_Library\Refinement_Revisions\AR_Stability_Cooling_v07_20261023_r001\Blender\case_lancool_216_aio_v07_r001.blend
- Frame: glTF Y-up, metres; verify mating orientation
- Review findings: No structural import warnings; visual and mating-frame acceptance pending.
- Movable nodes: case_side_panel, pcie_slot_cover_0, pcie_slot_cover_1, pcie_slot_cover_2, pcie_slot_cover_3, pcie_slot_cover_4, pcie_slot_cover_5, pcie_slot_cover_6, rear_exhaust_fan_blades_0, case_top_panel, case_bottom_filter, case_front_panel, front_160_166_fan_blades_0, front_160_332_fan_blades_0, standoff_mount_0, standoff_mount_1, standoff_mount_2, standoff_mount_3, standoff_mount_4, standoff_mount_5, standoff_mount_6, standoff_mount_7, standoff_mount_8, case_side_steel_panel.

## Assemblies, dependencies and unresolved work

The complete cooler_le520_complete assembly is a separate non-runtime-packaged Blender/GLB review asset in v0.7 (assemblies section), not an active catalogue product. It was not imported automatically. The active cooler_le520 is the pump/block; cooler_le520_radiator is its separate supporting mesh. Runtime-generated hoses from Android are not contained in these components and were not ported. A web-specific hose/assembly solution needs explicit validation before installation. case_lancool_216_aio is the lower water-cooling motherboard / upper-rear-module variant; keep its anchors distinct from the air case.

No external GLB image/buffer dependencies were found. Embedded-image presence was checked; absence of images alone is not an error because material-only procedural assets are valid. No source re-export was necessary. Declared missing anchors/movable nodes are reported above. Node existence does not certify pivot correctness.

Before Phase 2: visually approve each candidate; validate CPU/socket, DIMM, M.2, PCIe, PSU and case mating transforms; verify pivot axes and parent-local/world conversion; review hidden covers and separate fasteners; establish web-specific compatibility data and collision clearances. NR200P has no verified ITX/SFX catalogue path or top 240 mm AIO mount. Alternative-board AIO routes and bend radii remain unverified. Do not import Android thermal policy as physical performance data.

## Validation

Importer completed with manifest hashes and copied-file hashes verified. Further build/browser results are recorded in README.md. No full assembly gameplay was implemented.

Final validation: TypeScript and Vite production build pass; 4 importer rejection tests pass. All 25 models loaded and measured in Chrome (browser-validation.json). Anchor toggles and model switching passed the fresh-session console check with no errors; a Three.Clock dependency deprecation warning remains. Vite warns about the lazy renderer chunk size. No visual/manufacturing signoff is inferred from successful loading.

## Motherboard reconstruction follow-up — 27 October 2026

Four separate r002 board revisions replace the generic web copies. The original library delivery and r001 history remain preserved. See [the motherboard audit](docs/MOTHERBOARD_REPLICA_AUDIT.md) for sources, actual geometry/texture methods and the remaining difference between visual reconstruction and an exact manufacturing replica.


## Functional rig integration — 28 October 2026

The workspace motion overhaul adds six separate `_motion_r001` web-project copies: ASUS B650-A cap/Q-Latches, AX120 and NH-U12S redux serviceable fans/mount screws, RM1 push-pins, LE520 block mounting fasteners and radiator case screws. Runtime metadata overlays them after matching the selected baseline hash. No fidelity candidate was promoted and `assets-src/web-delivery.json` remains unchanged. Original-library hashes were rechecked (50 GLB/Blender files unchanged).

The current implementation, references, recordings and explicit remaining rig/clearance limits are documented in [WORKSPACE_MOTION_OVERHAUL.md](docs/WORKSPACE_MOTION_OVERHAUL.md). Earlier Phase 1 findings above describe the original import and should not be read as the current gameplay/rig inventory. Binding existence is validated across all 36 runtime GLBs; it does not certify manufacturing accuracy or collision-free travel.
