<!-- cdaprod:branding:start -->
<p align="center">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo.svg#gh-light-mode-only" alt="Cdaprod/" width="80%">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo-dark.svg#gh-dark-mode-only" alt="Cdaprod/" width="80%">
</p>
<!-- cdaprod:branding:end -->

# DIN Rail Component Library

Parametric DIN rail mechanical accessories, terminal-block section dividers and interchangeable label carriers for CNC cabinets and other control enclosures.

![Actual generated component geometry](previews/components.png)

**V0.6.0 · mechanical fit prototype · millimetres**

## Start here

Open `index.html` in a browser to inspect all twenty-one embedded models offline. Import STEP into FreeCAD for inspection or STL / 3MF into OrcaSlicer. No slicer settings are embedded in the 3MF files. The prototype assumes nominal TH35-7.5 rail with a 1 mm lip; measure before printing.

| ID | Component | Status |
|---|---|---|
| DR-001 | End bracket and separate screw-actuated jaw | CAD prototype |
| DR-002 | Manufacturer-specific end cover reference | Deferred: exact block needed; use rated commercial cover |
| DR-003 | 2.4 mm single-side release divider + four mechanism studies + three legacy coupons | CAD prototype |
| DR-004 | Raised label carrier, uses DR-001 jaw | CAD prototype |
| DR-005 | 2.4 mm single-side release group divider with unilateral top-facing label flange; legacy insert for DR-004 | CAD prototype |
| DR-006 | PCB mounting adapter | Planned: Doesbot hole pattern required |
| DR-007 | Cable guide | Planned |
| DR-008 | Universal device adapter | Planned |
| DR-009 | Dual-leg snap-in device identification markers, P52/P62/P82 | CAD prototype; fit unverified |

## Thin partitions

DR-003 and DR-005 use the single-side lever: a broad exterior press face opens only the active hook; the fixed passive hook supports a tilt-and-slide release. The three bilateral V0.3 topology coupons and three V0.2 coupons remain experimental controls, not preferred mechanisms. Use the Mechanism button for actual generated planar geometry, nominal rail overlay, prescribed insertion, seating and release states. These are kinematic displacement studies, not force solutions. See [mechanism studies](docs/mechanisms.md).

## Build from source

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate.py
python scripts/validate.py
python scripts/preview.py
```

`cad/parameters.json`, `scripts/generate.py` and `scripts/compliant.py`, `scripts/mechanisms.py` and `cad/profiles/mechanisms.json`, plus `scripts/marker_tags.py` are the single parametric hardware authority. Edit values, regenerate every export and inspect reports. FreeCAD import: execute `cad/import_library.FCMacro` from the GUI and select this folder; this creates one FCStd document with a parameter spreadsheet and arranged STEP solids. Spreadsheet cells in the imported document are reference-only; they do not drive the imported solids. Native parametric FreeCAD design is a future milestone.

## Safety

Not electrically certified, load-rated or fire-rated. Printed components are supplemental organizers only; do not use as sole retention of safety-critical devices, protective earth connections, creepage/clearance barriers or terminal end insulation. Retain manufacturer-rated end stops, insulating covers and separators. Prototype on a loose unpowered rail before installation. Do not work on an energized cabinet. See [assembly](docs/assembly.md), [printing](docs/printing.md) and [cabinet labels](docs/cabinet-labeling.md).

## Licensing

Hardware CERN-OHL-P-2.0; general tooling MIT; documentation CC-BY-4.0. See [LICENSE](LICENSE) and [LICENSES](LICENSES/). Hardware generator and embedded meshes remain under hardware license. Copyright 2026 Cdaprod, proposed for adoption by repository owner.

## V0.5 unilateral group marker
DR-005 adds a 5.9 mm default one-sided top-facing label flange to the unchanged 2.4 mm DR-003 profile. The opposite face stays flush. Print on the flush face; the flange builds in subsequent layers. Mechanism mode shows the unchanged planar mounting profile, not the axial flange. Label surface is blank for adhesive or separately printed wording; integral raised lettering is not included. Verify neighboring device and removal clearance on a loose unpowered rail.

### Pitch-constrained group markers
Default DR-005 targets a nominal 6.2 mm neighboring block. Variants P52, P62, P82, P102 and P175 target 5.2, 6.2, 8.2, 10.2 and 17.5 mm pitches. Projection equals pitch minus 0.3 mm edge clearance, measured outward from the divider's +X or -X face. The 2.4 mm divider itself is not part of the projection. All share the unchanged DR-003 base. These are nominal widths, not verified hardware compatibility; check vertical clearance, wire/screw access, fuse opening and removal sweep on loose unpowered rail. Label faces remain blank.

### Model validation and mobile viewer
The label flange is a separate top-layer union with the existing single-side release body; no mounting-arm changes are permitted. Label variants share the same YZ kinematic study but display their actual pitch-dependent 3D meshes. Run `python -m unittest discover -s tests -p 'test_*.py'` plus generator, geometry validator and preview before merging changes. The nominal pitch controls horizontal alignment only; terminal housing height, screwdriver/fuse access and realistic release travel still require individual measurements. Do not treat the lip as rated electrical insulation or a means of holding the next component.

## V0.6 device-mounted markers
DR-009 is a separate family of small replacement label tags, with two opposed ramped retaining legs and a central compliance gap. See [DR-009 dimensions and fit protocol](docs/snap-in-markers.md). All published presets are blank, provisional models; pitch is not a claim of brand compatibility.

## CNC cabinet label plates

**One independent label per plate object — not vertically stacked.**
The CNC Proposed workflow retains canonical component IDs, engraved paint-fill
lettering, the original ZBF6 snap-leg geometry and separate AC candidates.

Experimental 20° face variants require an explicit verified top/bottom installed
holder orientation and text rotation for each component before manufacturing.
The generator refuses unresolved mapping rather than guessing.

With both repositories checked out alongside one another, supply a verified
per-component JSON mapping and run:

```sh
python scripts/package_cnc_zbf6.py \
  --cnc ../project-CNC-machine \
  --orientation-map /path/to/verified-holder-map.json \
  --output exports/cnc-zbf6-individual-release
```

The default output contains 32 individual component labels. Add
`--include-ac-candidates` only to generate the separate, unapproved
12-label AC conductor batch. The workflow validates one STEP solid and one
watertight STL shell per label, verifies ZIP checksums and records source hashes.
It does not slice, deploy or print.

See [individual CNC labels](docs/cnc-6040-proposed-zbf6-plates.md).
