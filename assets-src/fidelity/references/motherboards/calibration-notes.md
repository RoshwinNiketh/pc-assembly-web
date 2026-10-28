# Motherboard r004 calibration evidence

These are nominal interface corrections and constrained visual estimates. They do not establish exact-product CAD fidelity.

The unchanged Intel **ATX Specification 2.2** is saved as `intel-atx22.pdf`, including its full information/disclaimer page. It was retrieved from [this public mirror of Intel's specification](https://analytika.sk/fileadmin/user_upload/developer_specs_atx2_2.PDF). Figures 3–5 provide the datum relationships used by `motherboard-calibration.py`:

- PCB rear edge: 0.400 inches from the datum; connector face: 0.445 inches. Their difference is 1.143 mm beyond the PCB edge.
- Chassis aperture plane: 0.483 inches from the datum, or 2.1082 mm beyond the PCB edge.
- Opening: 158.75 × 44.45 mm. The lower edge lies 3.81 mm below the PCB top. With the model's PCB top at +0.8 mm, aperture bounds are −3.01 to +41.44 mm.
- With the 12-inch board coordinate convention, its longitudinal start is `(12 − 0.650 − 5.196 − 6.250) × 25.4 = −2.4384 mm`. Individual modern shield lips/clearances still require product-specific checks.

The [Protocase enclosure guide](https://www.protocase.com/resources/how-to-design-for-motherboards/How-to-Design-Enclosures-for-Motherboard.pdf) independently explains the rear PCB/chassis offset and why the remaining board edges need clearance. Its recommended 6.35 mm clearance is **not** the I/O connector overhang.

The ASUS cap correction estimates an inverse relief projection. It constrains the traced cap's extreme upper corner to the PCB top and its rear return to −1.65 mm. This removes the large photographic overhang; it does not solve camera intrinsics or measure hidden surfaces. Other feature placements and mating anchors remain under review.

USB3 headers use the 2 mm pitch, nineteen contacts and 22.85 × 7 mm outer profile described by Intel's [USB 3.0 Internal Connector and Cable Specification](https://www.intel.sg/content/dam/doc/technical-specification/usb3-internal-connector-cable-specification.pdf), figure 3-1. The indexed primary PDF was accessible through web research. Direct downloads from both intel.sg and intel.com returned HTTP 403; no downloaded PDF is claimed. Key-notch detail and vendor moulding remain reconstructed. Layout/orientation was checked against the locally saved ASUS page 1-2, MSI page 25, and Gigabyte page 4 diagrams. B550I F_U32 placement is proportional to the manual diagram and is explicitly estimated.

Reference classification correction: the older `assets-src/references/motherboards/b550m-back.png` and `b550i-back.png` downloads show angled **component-side** views. Preserve these files and their hashes, but do not use their names as proof of underside coverage. The newer UNIKO B550I teardown photographs in this folder genuinely show the reverse and bare reverse. Full equivalent underside evidence remains missing for the other boards.

Known installation work: verify B550I F_PANEL and fan-header anchors, all socket/package mating frames, RAM contact heights/key positions and case standoff/PCI alignment. The retained named anchors passing a consistency check does not prove their physical location is correct.
