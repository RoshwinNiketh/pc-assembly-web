# Hardware research and compatibility decisions

Research performed 26 October 2026. Manufacturer specifications control compatibility; appearance references control visible layout. Product revisions are explicit. All web edits are separate copies. Drawings do not publish every internal coordinate, so photo-derived anchors and simplified connector interiors remain estimates.

## Sources and resulting rules

| Product / reference | Applied findings |
|---|---|
| [LANCOOL 216](https://lian-li.com/product/lancool-216/) | ATX/micro-ATX/ITX support, 180.5 mm CPU cooler height, 392 mm GPU length; separate air/water configuration. Retain perforated shroud separately from floor filter. |
| [Original NR200P](https://www.coolermaster.com/en-global/products/masterbox-nr200p.html) | Original model, not V2/MAX. Factory ITX/DTX and SFX/SFX-L layout. Glass-side lesson uses 153 mm cooler allowance; no unverified top LE520 installation or ATX adapter. |
| [B550I AORUS PRO AX rev. 1.0](https://www.gigabyte.com/Motherboard/B550I-AORUS-PRO-AX-rev-10/sp) | New 170 × 170 mm ITX board, AM4, two DDR4 slots, front/back M.2. Official product photograph retained in references for layout review. |
| [Corsair SF750 CP-9020284](https://www.corsair.com/us/en/p/psu/cp-9020284-na/sf-series-sf750-fully-modular-80-plus-platinum-sfx-power-supply-cp-9020284-na) | New SFX PSU. Type-5 cable family must stay with this PSU; cables are not electrically interchangeable with Type-4 or Seasonic sets. |
| [ASUS B650-A](https://rog.asus.com/us/motherboards/rog-strix/rog-strix-b650-a-gaming-wifi-model/spec/) | AM5, DDR5, ATX. Nominal PCB 305 × 244 mm; accessories can extend the complete model bounds. |
| [MSI PRO Z790-P WIFI](https://www.msi.com/Motherboard/PRO-Z790-P-WIFI/Specification) | LGA1700, DDR5 variant, 12th–14th generation support subject to BIOS. Avoid confusing with the separately sold DDR4 board. |
| [B550M DS3H revisions 1.0–1.3](https://www.gigabyte.com/Motherboard/B550M-DS3H-rev-10-11-12-13/sp) | AM4, DDR4, 244 × 244 mm micro-ATX; cannot fit the factory NR200P ITX lesson. |
| [NH-U12S redux](https://www.noctua.at/en/products/nh-u12s-redux/specifications) | 158 × 125 × 71 mm body/fan, 78 mm cooler mounting pitch, supported socket kits and pre-applied NT-H1. Body envelope is distinct from optional bracket extents. |
| [Assassin X 120 Refined SE](https://www.thermalright.com/product/assassin-x-120-refined-se/) | 148 mm height, 120 × 46 mm heatsink and 25 mm fan; AM4/AM5/LGA1700 support with the correct kit. Official blueprint is in references. |
| [Intel RM1 and boxed CPU list](https://www.intel.com/content/www/us/en/support/articles/000089190/processors/intel-core-processors.html) | RM1 is a boxed 65 W-class solution, not the K-CPU cooler. Added i5-14400 package variant because Intel explicitly lists that pairing. No unrestricted-load temperature claim is made. |
| [DeepCool LE520 2024](https://www.deepcool.com/products/Cooling/cpuliquidcoolers/LE520-240mm-Liquid-CPU-Cooler-1851-1700-AM5/2024/16608.shtml) | 240 mm AIO; pump, radiator and fan assembly are distinct components. Manufacturer radiator body is 282 × 120 × 27 mm; fans, fittings and screws enlarge exported bounds. Web hose curves are illustrative, not a constant-length deformable hose simulation. |
| [RTX 4070 SUPER FE](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4070-family/) | 244 mm card body, 650 W system guidance, 16-pin cable or supported adapter. Preserve extra cable-bend clearance; bracket/accessory bounds exceed body dimensions. |
| [RTX 4090 FE](https://www.nvidia.com/en-us/geforce/graphics-cards/40-series/rtx-4090/) | 304 × 137 mm body, three-slot card and appropriate power supply. NR200P cable/side-panel clearance is not validated and is blocked. |
| [RX 7800 XT reference](https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7800-xt.html) | Reference product identity; two PCIe 8-pin power endpoints and 700 W system guidance. Do not substitute an AIB card's dimensions. |
| [Corsair CMH32GX5M2B6000C30](https://www.corsair.com/us/en/p/memory/cmh32gx5m2b6000c30/vengeance-rgb-32gb-2x16gb-ddr5-dram-6000mt-s-c30-memory-kit-black-cmh32gx5m2b6000c30) | Kit is 2 × 16 GB; each selectable module is 16 GB. Lesson uses default JEDEC behavior, not guaranteed XMP/QVL overclocking. |
| [Kingston KF432C16BBK2/16 datasheet](https://www.kingston.com/dataSheets/KF432C16BBK2_16.pdf) | Kit is 2 × 8 GB DDR4; module labels and memory totals use 8 GB per stick. |
| [Samsung 990 PRO 2 TB](https://www.samsung.com/uk/memory-storage/nvme-ssd/990-pro-2tb-nvme-pcie-gen-4-mz-v9p2t0bw/) / [SN770 brief](https://documents.sandisk.com/content/dam/asset-library/en_us/assets/public/western-digital/product/internal-drives/wd-black-ssd/product-brief-wd-black-sn770-nvme-ssd.pdf) | Bare M.2 2280 models. Retained source geometry; no heatsink SKU substitution. Small source thickness/accessory differences remain documented rather than silently changing keys or mounting anchors. |

## Compatibility versus lesson assumptions

The lesson assumes an already updated CPU-supporting BIOS and baseline memory settings. It does not simulate flashing firmware, electrical pin maps, actual stress testing or temperatures. The i9 + LE520 requires an explicit cooling-limit acknowledgement; it is not declared certified for unrestricted load.

Cart conflicts block import. Installation additionally checks orientation, slot occupancy and physical prerequisites. Errors count deliberate failed attempts, not render frames or pointer movement. The application never resizes a motherboard to make an incompatible cooler fit.

## Geometry acceptance

`assets-src/reports/accuracy-checks.json` records measured nominal PCB outlines (0.5 mm modeling tolerance) and cooler core envelopes (2 mm visual-model tolerance). Those tolerances are acceptance criteria for this visualization, not manufacturing clearances. All 36 editable sources reopened; GLB round trips and hashes were checked. Mounting frame locations, enclosed PSU components, cable interiors, inaccessible case brackets and hose routes remain authored estimates.
