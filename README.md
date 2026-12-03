# DIN Rail Component Library

Parametric DIN rail mechanical accessories, terminal-block section dividers and interchangeable label carriers for CNC cabinets and other control enclosures.

![Actual generated component geometry](previews/components.png)

**V0.1.0 · mechanical fit prototype · millimetres**

## Start here

Open `index.html` in a browser to inspect all six embedded models offline. Import STEP into FreeCAD for inspection or STL / 3MF into OrcaSlicer. No slicer settings are embedded in the 3MF files. The prototype assumes nominal TH35-7.5 rail with a 1 mm lip; measure before printing.

| ID | Component | Status |
|---|---|---|
| DR-001 | End bracket and separate screw-actuated jaw | CAD prototype |
| DR-002 | Manufacturer-specific end cover reference | Deferred: exact block needed; use rated commercial cover |
| DR-003 | Section divider, uses DR-001 jaw | CAD prototype |
| DR-004 | Raised label carrier, uses DR-001 jaw | CAD prototype |
| DR-005 | Labeled group divider + removable insert, uses DR-001 jaw | CAD prototype |
| DR-006 | PCB mounting adapter | Planned: Doesbot hole pattern required |
| DR-007 | Cable guide | Planned |
| DR-008 | Universal device adapter | Planned |

## Build from source

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate.py
python scripts/validate.py
python scripts/preview.py
```

`cad/parameters.json` and `scripts/generate.py` are the single parametric hardware authority. Edit values, regenerate every export and inspect reports. FreeCAD import: execute `cad/import_library.FCMacro` from the GUI and select this folder; this creates one FCStd document with a parameter spreadsheet and arranged STEP solids. Spreadsheet cells in the imported document are reference-only; they do not drive the imported solids. Native parametric FreeCAD design is a future milestone.

## Safety

Not electrically certified, load-rated or fire-rated. Printed components are supplemental organizers only; do not use as sole retention of safety-critical devices, protective earth connections, creepage/clearance barriers or terminal end insulation. Retain manufacturer-rated end stops, insulating covers and separators. Prototype on a loose unpowered rail before installation. Do not work on an energized cabinet. See [assembly](docs/assembly.md), [printing](docs/printing.md) and [cabinet labels](docs/cabinet-labeling.md).

## Licensing

Hardware CERN-OHL-P-2.0; general tooling MIT; documentation CC-BY-4.0. See [LICENSE](LICENSE) and [LICENSES](LICENSES/). Hardware generator and embedded meshes remain under hardware license. Copyright 2026 Cdaprod, proposed for adoption by repository owner.
