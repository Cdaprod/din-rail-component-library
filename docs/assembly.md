# Assembly and fit

Rail axis X, rail flange width along Y, cabinet-outward direction Z. Z=0 is the nominal outward rail flange plane. Hook toe slides under one edge; the separate jaw approaches the opposite edge. The M3 clearance bore runs along Y. A measured compatible M3 heat-set insert is installed in the bracket's provisional 4.0 mm pilot hole (5 mm depth). Use a screw and washer sized to actual insert and jaw stack; verify it cannot bottom out or damage the insert. The jaw is not captive until fastened. No torque rating has been established.

1. Measure flange width, thickness, accessible underside, rail depth, block height/depth and label tape. Confirm room at the ends for fitting and screw access. Correct `cad/parameters.json` and regenerate if necessary.
2. Print DR-001 bracket and jaw first; install only on a loose unpowered rail. Verify hook clearance, jaw travel, contact, screw engagement, resistance to sliding and pull-off, and freedom from cracking. Do not overtighten.
3. Repeat the screw-clamp procedure with DR-004. Its label recess accepts the legacy DR-005-label-insert (slip-fit, not captive); use removable adhesive if desired. The deck faces the cabinet opening.
4. Verify access to terminals, screwdrivers and wiring, and clearance to enclosure door before fitting. Retain approved industrial end brackets for equipment restraint.

The nominal flange collision check is an idealized rectangular envelope, not a full rail profile or clamp force simulation. No physical testing has been performed.

## Legacy V0.2.0 fit coupons (single cantilever)
The original three DR-003-fit-* control coupons require no jaw or screw. Measure the real flange width, lip thickness, underside access and free space outside both edges. Start with baseline, soft and low-engagement coupons on a loose, unpowered rail. Engage the fixed hook first, then gently pivot the ramp toward the opposite flange. Do not force it; stop if it cracks, takes a permanent set or fails to return. Confirm both shoulders are beneath the flanges; inspect clearance and repeat installation/removal by gently deflecting the moving arm outward where accessible. Never lever against energized hardware. Record actual rail dimensions, material, coupon, insertion/removal behavior and cycle observations before printing full partitions. The coupon reproduces the lower mounting geometry; it does not establish load capacity or the installation envelope of a full-height plate. Fit is not guaranteed. Retain approved end stops and rated insulating covers. The label tab on DR-005 remains in the YZ plane: apply a thin side-facing label only where visible and clear of neighboring blocks.

The reported strain is 1.5 * beam thickness * assumed tip travel / free length squared for an ideal rectangular cantilever. It is not FEA, a material allowable, or proof of insertion clearance. Static rail collision uses only the nominal flange envelope, not the full real rail, rotation sweep, or adjacent hardware.

## Current V0.4.0 DR-003 / DR-005
The full dividers now use a single exterior release lever and fixed passive hook. See [mechanism studies](mechanisms.md) for the candidate tilt-and-slide motion. First print the single-side mechanism coupon and verify access and removal on a loose unpowered rail; do not pry the fixed hook. No physical insertion or release method has been qualified.
