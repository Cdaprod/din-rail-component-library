# DR-009 — snap-in device identification markers

This is a provisional two-leg snap-in marker inspired by a removable white relay identification tag. It mounts into a device's marker recess, not the DIN rail. No manufacturer compatibility or real-world dimensions have been verified.

| Parameter | Initial value (mm) |
|---|---:|
| marker_pitches | 5.2 / 6.2 / 8.2 |
| marker_edge_clearance | 0.3 |
| marker_length | 10 |
| marker_plate_thickness | 0.8 |
| marker_clip_spacing (center to center) | 5.0 |
| marker_clip_depth (below face) | 2.5 |
| marker_leg_thickness | 0.8 |
| marker_root_thickness | 1.1 |
| marker_clip_width (across pitch) | 3.2 |
| marker_barb_height (outward) | 0.35 |
| marker_ramp_length | 1.0 |
| marker_text_size / marker_text_depth | 2.2 / 0.25 |

Face width = pitch minus clearance: 4.9, 5.9, 7.9 mm. Both opposed legs have insertion ramps, retention shoulders, widened roots and an open compliance gap. The nominal root gap is 3.9 mm; barb span is 6.5 mm. The published variants share the provisional clip interface. A different pitch does not imply a compatible socket.

## Customize

Edit the marker_* values in cad/parameters.json and regenerate with the normal build commands. Optional marker_text is blank by default; set a short identifier to engrave along the long axis. Reduce text size if the generator rejects the face margins; actual font and FDM legibility vary. The same text is applied to all regenerated pitch variants.

## Measure, print and validate

1. On a loose unpowered device, measure original face width/length/thickness, leg center spacing, leg width/thickness, insertion depth, barb overhang and the mating recess opening/undercut depth. Measure rather than assume manufacturer pitch determines the clip.
2. Print a blank coupon first. In the CAD coordinate system the face points +Z; rotate 180 degrees to place the blank face on the build plate. Use a small nozzle or fine line width if available; inspect the 0.8 mm legs for two continuous extrusion paths. PETG is a provisional fit-test material; layer orientation and tiny roots can still fail.
3. Check seating, access and gentle removal on the loose device. Reject cracking, whitening, permanent deformation or interference. Static digital geometry does not establish insertion force, endurance or retention. Do not install unqualified printed parts as insulation, safety markings or electrical barriers; use manufacturer-rated markers in the energized cabinet.

STEP/STL/3MF and the offline viewer are generated artifacts. FreeCAD imports STEP reference solids; the JSON/CadQuery source is the parametric authority.

The nominal 6.2 mm pitch is the first fit-test candidate, not an identification of the relay in the reference photo.
