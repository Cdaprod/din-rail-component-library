# Mechanism studies — V0.4 preferred release topology

All free-state printable profiles are 2.4 mm along X. Y is transverse to TH35; Z is outward. The rail reference has idealized square bends, nominal 35 x 7.5 mm envelope, 1 mm lip and assumed 25 mm web width. Measure the actual rail before use.

| Study | Latch topology | Release input |
| --- | --- | --- |
| Dual cantilever | Mirrored low-root upright flexures | Outward toe shoulder |
| Folded flexure | Mirrored horizontal-to-vertical folded beams | Outward toe shoulder |
| Opposed lever (bilateral control) | Short low hinge with upper/lower moment arms | Both inward upper shoulders |
| Single-side lever (preferred) | One active low hinge and one rigid passive hook | One wide external press surface |

Each has independent flange-top seating pads on rounded beam paths, lateral guide faces on the moving jaws, undercut retention shoulders, insertion ramp, and body-backed limiting shoulders. The pad free geometry overlaps each flange top by 0.3 mm; prescribed seated geometry removes that overlap. Actual equilibrium, residual preload, lever force, stop engagement under real bending, material strain and cycle life are **not established**. The rail-contact analysis reports exact nominal planar intersections at discrete samples; it is not a continuous swept-volume proof. Stops are candidate limiting surfaces; their measured endpoint gaps are reported, not guaranteed mechanical stops. A/B shoulders require direct outward actuation; C is the true counter-lever concept. Rounded path buffers are geometric transitions, not stress-optimized roots.

The exported printable shapes are undeformed, NOT the prescribed seated shapes. Existing V0.2 fit coupons are controls. The viewer overlays the actual generated state polygons; the free state deliberately displays preload interference, the rail approaches in Z with both jaws prescribed open, pads lift, jaws close, and release reverses the sequence. Simultaneous manual actuation between adjacent blocks and accessibility are not established. No load claims.

Bench protocol: measure the loose unpowered rail, print coupons flat in the YZ plane, inspect root geometry and slot toolpaths, measure insertion force, seated movement, hook engagement, actuation force and permanent set. Compare A/B/C and the legacy coupons; use calipers and a force gauge, repeat cycles, document material and print settings. Stop if cracked or permanently deformed. Do not install as rated end insulation, separation, equipment retention or electrical protection. Retain commercial rated hardware.

## V0.4 asymmetric single-side release

The default DR-003 and DR-005 profiles and new DR-003-mechanism-single-side-lever coupon use one exterior press face (1.2 mm inset from the divider edge). The passive hook does not open. Press toward the center, then tilt the divider relative to the rail around the passive hook, slide along the tilted flange, and withdraw. The viewer shows the inverse rail motion in part coordinates: 15 degree prescribed lever opening, 10 degree tilt, 2 mm transverse tangent slide and 10 mm withdrawal. The seating pads are prescribed to remain displaced through withdrawal and relax off the rail. The reverse geometric path is a candidate installation sequence, not a verified automatic snap-on trajectory.

The one-sided actuation ray is clear of the divider itself throughout sampled lever motion. Actual tool/finger access between neighboring terminal blocks, pivot clearance inside an enclosure, press force, elastic hinge behavior and natural spring relaxation remain unverified. The passive hook is fixed by design; do not pry it open. Flip the part orientation to put the release on the accessible edge, subject to actual surrounding clearances. V0.3 bilateral studies and V0.2 coupons are retained for comparison, not recommended for installation. Print only free-state geometry and test only on a loose unpowered rail.
