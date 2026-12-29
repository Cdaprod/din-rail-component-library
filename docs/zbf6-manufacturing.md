# ZBF6-0808710: parameterized, breakaway physical labels

Status: **CAD-reviewed / experimental; not print-, slicer-, mechanical-fit-, or electrical-qualified**.

This family is separate from the existing DR-009 generic dual-leg markers. The 5 mm
baseline is an owner-supplied STEP exported from Onshape using ISO 10303 AP242.
It is stored **losslessly** in
[scripts/ZBF6-0808710-original.step.gz.b64](../scripts/ZBF6-0808710-original.step.gz.b64).
Decode with `base64 -d | gzip -d` (macOS uses `base64 -D`); the generator
automatically decodes it temporarily and imports it through OpenCASCADE.
SHA-256 of the uncompressed original: `de2773881edc9d538ff788221ad7da9e83d1b86910e5cb6904268090c58abfb4`.
The original source file is 5.00 × 6.40 × 1.60 mm; the configured 5.20 mm
body width is created by extending the extrusion axis, **never** by scaling
snap-leg geometry. Its manufacturer compatibility is unverified.

## Usage

Install this repository's pinned Python dependencies from `requirements.txt`.
Generate all labels from a Cabinet Studio manufacturing JSON:

```sh
python scripts/zbf6_labels.py generate \
  --input examples/zbf6-labels.json \
  --output exports/zbf6-cabinet-labels
```

Or use an explicitly selected CSV manifest with the required columns:
`component,terminal,label,model,orientation,stack,position`.

```sh
python scripts/zbf6_labels.py generate \
  --input /path/to/cabinet-labels.csv --output /tmp/labels \
  --support integrated --max-stack 5 --gap 0.40 --plate-spacing 8
```

JSON uses `schema_version: 1`, `labels: [...]`, and `manufacturing: {...}`.
The machine-readable JSON carries dimensions and optional face-cant settings.
CSV carries label records only, so CLI/default geometry settings apply.

| Parameter | Default | Meaning |
|---|---:|---|
| body_width_mm | 5.20 | width along stack axis; source STEP is 5.00 |
| gap_mm | 0.40 | interface spacing |
| max_stack | 5 | maximum labels per connected strip |
| support_strategy | integrated | integrated / slicer / none |
| face_cant_degrees | 0 | 0–20° experimental; tilts the central face, preserving the source solid |
| print_orientation | side-standing | snap-leg profile lies in layer plane |
| text_height_mm | 2.2 | auto-shrinks longer labels |
| text_mode | engraved | `engraved` subtracts text pockets; `embossed` retains legacy raised option |
| text_depth_mm | 0.40 | depth of engraved paint-fill cavities; flat face nominal backing 0.60 mm |
| text_relief_mm | 0.18 | legacy embossed lettering relief only |
| plate_spacing_mm | 8 | spacing between independently printable stacks |
| plate_columns | 4 | virtual layout columns |

A stack is grouped by `stack` and ordered by contiguous 1-based `position`.
The generator splits groups at `max_stack`, preserving sequence.
Integrated support creates seven 0.38 mm center contacts and four 0.28 mm
leg-side micro-contacts at **each** 0.40 mm interface. Each contact overlaps
adjacent solids by 0.02 mm to yield one solid per connected stack. Slicer/none
create separate individual labels, and slicer support must then be enabled
in the slicer; the CAD file does not create an OrcaSlicer project or support
settings.

### Experimental 20° installed variants

The archived owner STEP is the flat snap-leg authority. The generator adds
a canted central face to that source; it does not rotate or scale the legs.
For `top` and `bottom`, the face normals have opposite Z components in the
side-standing print frame. The added face projects up to 2.073 mm forward
of the original face at 20°. Check holder and adjacent-component clearance:
preserving the source solid does not establish installed fit.

`orientation` is the intended installed holder variant (`top`, `bottom`
or `unresolved`), independent of `print_orientation`. Canted generation
requires an explicit per-label `text_rotation_degrees` of 0 or 180 in the
face plane. The experimental coupon assumes the lower holder rotates the
label 180° in that plane. This is a reading-frame hypothesis, not a measured
holder transform. The CNC manifests leave every holder assignment unresolved;
generation stops until those assignments and rotations are supplied. Canonical
IDs and AC abbreviations are unchanged.

Generate inspection coupons and self-contained CAD views:

```sh
python scripts/qualify_canted_zbf6.py --output /path/to/new-canted-review
```

The output includes separate upper/lower two-high STEP, STL and 3MF coupons,
`inspection.html` and `validation.json`. The report measures face normals,
perpendicular recess depth, sampled backing, original material preservation
and body separation. The inspection includes a side section, a section
overlaid with the original leg profile, and two-high views. The samples do not
establish physical retention, installed reading direction, clearance or
breakaway strength. Review the rendered variants and confirm holder mapping
before preparing any full plate or approving a physical print.

The review bundle `exports/CNC-ZBF6-Canted-b9816f5-REVIEW.zip` was
generated from source revision `b9816f536dd61504a03fcfb3bbba5ddf497cd8ea`.
SHA-256: `050ef80f125e89483c0b8ae512cb0e23f12588373e4f96ee9feb5784f235fa9d`.
It includes the input manifest, both CAD coupons, inspection view, sampled
measurements, checksums and local Orca slicing evidence. Both bodies have
0.40 mm measured separation before the integrated contacts are unioned.
Sampled perpendicular cavity depth is 0.40 mm; sampled backing is at least
1.330 mm in these canted coupons. The face adds substantial material forward
of the original plane; verify enclosure clearance before proceeding.

OrcaSlicer 2.5.0-rc sliced both at Precision V4 Bridges, 0.08 mm Arachne,
0.4 mm nozzle, external support disabled. Estimates: upper 9m32s, lower
9m03s, 0.26 g each. These are estimates, not print qualification. G-code
hashes and profile fingerprints are in the bundle; no printer was contacted.

Outputs in the requested directory:

- `cabinet-labels.step`: named STEP assembly, no physical build plate;
- `cabinet-labels.stl`: printable mesh, same side-standing orientation;
- `manufacturing-report.json`: source digest, dimensions, counts and BREP checks;
- `build-plate.svg`: exact ordering and text inventory, not a rendered toolpath.

## Integration and authority

[Cabinet Studio in project-CNC-machine](https://github.com/Cdaprod/project-CNC-machine/tree/feature/cabinet-studio-zbf6-label-export/cabinet-studio)
exports selected records and configuration through **Exports → ZBF6 label
manufacturing**. The application tracks which components should get a
physical tag. This library is the authority for CAD geometry, support
strategy, build-plate placement and manufacturing validation. No source
terminals or conductors are modified by exporting labels.

See [the Cabinet Studio integration guide](https://github.com/Cdaprod/project-CNC-machine/blob/feature/cabinet-studio-zbf6-label-export/cabinet-studio/docs/LABEL-MANUFACTURING.md).

## Review boundaries

A STEP BREP roundtrip and a mesh export do not establish printability, text
legibility, effective thin-wall extrusion, breakaway force, snap-in retention,
or actual manufacturer fit. Inspect OrcaSlicer toolpaths for 0.28 mm contacts,
0.4 mm gaps, unsupported first layers above bridges, leg entry surfaces, and
canted label clearance. Prototype on an unpowered loose terminal holder
before any cabinet installation. Do not replace rated covers or separators.

### Paint-fill engraving

The default `text_mode: engraved` uses actual subtractive OpenCASCADE Boolean geometry, **not raised lettering**. At the nominal flat original face the 0.40 mm recess leaves approximately 0.20 mm of underlying wall. Inspect the STEP and OrcaSlicer toolpaths to ensure fine font strokes resolve at your nozzle width; long IDs auto-shrink and are not guaranteed legible. `text_mode: embossed` remains available for older manufacturing needs. Both top/bottom face orientation and fit require physical verification.
