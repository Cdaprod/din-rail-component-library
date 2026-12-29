# CNC-6040 proposed ZBF6 individual-label plates

**Production layout: one independent label per plate object.** No vertical stacks, inter-label contacts or two-high breakaway connections. The manifest "stack" field remains a logical category, not a physical stack.

Source: Cdaprod/project-CNC-machine PR #9 Proposed configuration (current local checkout), plus its separate unapproved Rail 1 AC candidate CSV.

| Batch | Labels | Independent STEP solids / STL shells | Status |
|---|---:|---:|---|
| Component IDs | 32 | 32 | Installed label direction and fit unverified |
| AC conductor candidates | 12 | 12 | Electrical terminal mapping unapproved |

The manifest preserves canonical component IDs. Physical engraving maps TBAC-L1..L3 to AC-L1..L3 and TBAC-R1..R5 to AC-R1..R5.

The original Onshape ZBF6 source STEP remains the snap-leg geometry authority (SHA-256 de2773881edc9d538ff788221ad7da9e83d1b86910e5cb6904268090c58abfb4). Geometry parameters: experimental 20-degree canted paint-fill faces, subtractive 0.40 mm recessed lettering, 5.20 mm label bodies, side-standing orientation, four virtual columns, 8 mm column spacing. Slicer-generated support is not embedded; integrated between-label bridges are disabled.

## Reproducible build

The Proposed project does not yet assign actual installed upper/lower holder orientation and 0/180-degree reading rotation per label. The source manifests correctly leave these as unresolved and block fabrication rather than guessing.

Supply a verified JSON map keyed by canonical component ID, with entries in this format (illustrative examples only, not approved mappings):

```json
{
  "F01": {"orientation": "top", "text_rotation_degrees": 0},
  "TBAC-L1": {"orientation": "bottom", "text_rotation_degrees": 180}
}
```

Every included label must have an entry. Then run:

```sh
python scripts/package_cnc_zbf6.py --cnc ../project-CNC-machine --orientation-map /path/to/verified-holder-map.json --output /tmp/cnc-zbf6-individual
```

Add --include-ac-candidates only if the separate unapproved AC conductor candidate plate is needed and that batch's holder orientations are also resolved. The simpler scripts/build_cnc_labels.py generates STEP and STL without ZIP packaging.

The package validates exactly one valid STEP solid and separate watertight STL shell per label, non-overlapping XY plate footprints, SHA-256 digests and ZIP integrity. The source revision and inventory hashes are recorded. No physical plate solid is included.

Historical two-high coupons and older ZIPs are **not current production plate outputs**.

CAD validity does not establish physical fit, printed paint-fill legibility, support sufficiency, electrical continuity, snap retention or 3D-print qualification. Inspect in OrcaSlicer before any physical print.
