# CNC-6040 proposed ZBF6 individual-label plates

**Production layout: one independent label per plate object.** No vertical stacks, inter-label contacts or two-high breakaway connections. The manifest "stack" field remains a logical category, not a physical stack.

Source: Cdaprod/project-CNC-machine PR #9 Proposed configuration (current local checkout), plus its separate unapproved Rail 1 AC candidate CSV.

| Batch | Labels | Independent STEP solids / STL shells | Status |
|---|---:|---:|---|
| Component IDs | 32 | 32 | Installed label direction and fit unverified |
| AC conductor candidates | 12 | 12 | Electrical terminal mapping unapproved |

The manifest preserves canonical component IDs. Physical engraving maps TBAC-L1..L3 to AC-L1..L3 and TBAC-R1..R5 to AC-R1..R5.

The original Onshape ZBF6 source STEP remains the snap-leg geometry authority (SHA-256 de2773881edc9d538ff788221ad7da9e83d1b86910e5cb6904268090c58abfb4). Geometry parameters: experimental 20-degree canted paint-fill faces, subtractive 0.40 mm recessed lettering, 5.20 mm label bodies, broad engraved face down on the build plate, four virtual columns, 8 mm column spacing. Slicer-generated support is not embedded; integrated between-label bridges are disabled.

## Reproducible build

The current manufacturing placement rotates each canted engraved face onto the build plate, with the snap legs facing upward. The face is placed flat on the bed, not on the narrow side. This is independent of installed holder orientation.

The owner provisionally assigns all 32 component IDs to the upper holder with
0° text rotation. This convention is persisted in
`examples/cnc-zbf6-provisional-upper-holder-map.json`; physical fit and installed
reading direction remain unverified. The 20° face and 0.40 mm engraving are
manufacturing parameters, not proof of fit. The eight TBAC IDs retain their
canonical keys and engrave AC-L1..L3 / AC-R1..R5.

## Reproducible build

```sh
python scripts/package_cnc_zbf6.py --cnc ../project-CNC-machine --output /tmp/cnc-zbf6-individual
```

Use `--orientation-map /path/to/map.json` to override the default. Every included
canonical ID must have an explicit `orientation` (`top` or `bottom`) and
`text_rotation_degrees` (0 or 180). Add `--include-ac-candidates` only for the
separate unapproved conductor batch, with its own complete mapping. The default
map covers the 32 component labels only.

The package validates exactly one valid STEP solid and separate watertight STL shell per label, non-overlapping XY plate footprints, SHA-256 digests and ZIP integrity. The source revision and inventory hashes are recorded. No physical plate solid is included.

Historical two-high coupons and older ZIPs are **not current production plate outputs**.

CAD validity does not establish physical fit, printed paint-fill legibility, support sufficiency, electrical continuity, snap retention or 3D-print qualification. Inspect in OrcaSlicer before any physical print.

## Historical side-standing release

This earlier package and its G-code are superseded by the broad-face-down build.

Source library revision `f8dfd22`; Cabinet Studio source
`64f4a08b69b9a26e2159b42d4d1de06ce6e2460e`. Package:
`exports/CNC-ZBF6-Individual-f8dfd22-PROVISIONAL.zip`.

- ZIP SHA-256: `069442cd15999b7e421f80c3b5c16dddf92e49288111e7e15ac99b70d1e098f2`
- STL SHA-256: `13c50127e8eb55f4d24a9f33624cb5ba6d3160829ba4f248bc5303f183f68145`
- Validation: 32 valid STEP solids, 32 watertight STL shells, no overlapping
  XY footprints; 3MF object count and volume checked against STL.
- Print Bay G-code SHA-256:
  `98908044b1359ce6a8fabe22cba34cf9a48206c6672dc96924b1578bb375868b`.
  Precision Bridges V4, 0.08 mm, Arachne, no generated supports. Orca reports
  floating regions; review the toolpaths before any print. The archive receipt
  confirmed source registration and linked G-code without a printer command.
- Upper/0° is provisional. Physical holder fit and reading direction remain
  unverified. No physical print was initiated.

## Broad-face-down candidate

This supersedes the side-standing candidate for manufacturing review. Source
`0c322a7`, Cabinet Studio `64f4a08`. The engraved canted face is placed
against the bed; snap legs face upward. Each of the 32 exported shells has
23.14–25.36 mm² of planar bed contact. No geometry was mirrored or stacked.

- Package: `exports/CNC-ZBF6-Broad-Face-Down-0c322a7-PROVISIONAL.zip`
- ZIP SHA-256: `4b14a5048132680d84ebdb1006b8e4733300d08a1413adbc4c8de1a3ef1d6f50`
- STL SHA-256: `e8a4f848ea973577e50f88040609b3e82ce655316994c1b34a00a360d40b11ab`
- G-code SHA-256: `9e3393339caa3fe18c7b3ebf8d19566dddf13a5ac627ed41daa52353ee791b8f`
- OrcaSlicer Precision Bridges V4, 0.08 mm Arachne, supports off. Estimated
  1h 27m 29s and 2.09 g PLA. No floating-region warning in the gateway slice.
- Live Print Bay readback confirmed the linked source and G-code in
  `archived_review_required` state. Upper-holder fit and reading direction
  remain provisional. Inspect lettering on the bed-facing first layers before
  printing; no printer command was sent.
