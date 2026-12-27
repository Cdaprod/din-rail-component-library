# CNC cabinet group identification

Use 12 mm tape as a provisional fit in the DR-004 13 x 42 mm recessed deck. DR-005 instead has a 42 x 8 mm in-plane tab; use narrower side-facing markings without increasing the rail-axis footprint. Verify actual tape width. Proposed groups: PSU-A 24V MOTOR (480 W), PSU-B 24V CTRL (75 W), 5V LOGIC, X AXIS, Y AXIS, Z AXIS, LIMITS, PROBE, VFD CTRL, SAFETY, PE. Identify independent DC return groups according to the finalized schematic. Labels describe functional groups, not conductor colors or permission to connect them. PE labeling must not replace approved protective-earth markings and bonding hardware.

## Individual device markers (DR-009)
Use the [snap-in marker family](snap-in-markers.md) for removable device-level identification, distinct from rail-mounted group markers. Example short IDs: X, Y, Z, K1, QF1, 24V. Verify the holder interface and use rated commercial markers for final electrical installations.


## Owner-supplied ZBF6 stack labels

The [ZBF6-0808710 manufacturing generator](zbf6-manufacturing.md) is a
separate geometry family from DR-009. It preserves the user-supplied original
STEP snap-leg profile (losslessly archived with SHA-256), adds embossing,
optional top/bottom cant, and distributed body **and both leg** breakaway
bridges for side-standing printing. It accepts CSV/JSON manifests from
[Cabinet Studio](https://github.com/Cdaprod/project-CNC-machine/blob/feature/cabinet-studio-zbf6-label-export/cabinet-studio/docs/LABEL-MANUFACTURING.md),
then exports one named STEP assembly, an STL, build-plate SVG and
manufacturing report. Geometry is experimental, not physically fit-verified.
