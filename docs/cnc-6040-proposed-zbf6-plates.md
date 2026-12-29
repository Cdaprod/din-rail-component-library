# CNC-6040 proposed ZBF6 plate sets (2026-12-28)

**Current hold:** the prior flat `986dccf` bundle is historical. The current
manifests specify experimental 20° faces but leave installed holder orientation
unresolved. Generation is blocked until each holder variant and text rotation
are supplied. Review the separate canted coupons and
[orientation contract](zbf6-manufacturing.md#experimental-20-installed-variants)
before preparing a full plate. Do not use the historical commands below to
produce a canted plate without resolving that mapping.

**Source authority:** [CNC Cabinet Studio PR #9](https://github.com/Cdaprod/project-CNC-machine/pull/9), proposed project `cabinet-studio/projects/cnc-6040.json` at head `64f4a08b69b9a26e2159b42d4d1de06ce6e2460e`. Rail 1 candidates come from `cabinet-studio/manufacturing/rail1-ac-label-candidates.csv`.

Two deliberately separate proposed batches:

| Batch | Physical label count | Breakaway stacks | Source |
|---|---:|---:|---|
| Proposed component identities | 32 | 18 | F01–F07, SIG1–SIG8, TB01–TB06, KR01–KR03, TBAC-L1–L3, TBAC-R1–R5 |
| **UNAPPROVED** Rail 1 conductor candidates | 12 | 6 | AC candidate CSV; physical slot unresolved |

No assembly contains more than **two labels vertically**. The side-standing design preserves the existing owner-supplied ZBF6 snap-leg STEP, 5.20 mm body, 0.40 mm separation, existing integrated breakaway bridges, 8 mm XY stack spacing and 4-column virtual plate arrangement. Labels contain **eight or fewer characters**.

The script `scripts/cnc_proposed_labels.py` re-derives manifests from an updated locally checked-out Cabinet Studio project and its AC candidate CSV. Generate the resulting manifest pairs in a local checkout:

```sh
python scripts/cnc_proposed_labels.py \
  --project ../project-CNC-machine/cabinet-studio/projects/cnc-6040.json \
  --candidates-csv ../project-CNC-machine/cabinet-studio/manufacturing/rail1-ac-label-candidates.csv \
  --output /tmp/cnc-label-manifests
python scripts/zbf6_labels.py generate \
  --input /tmp/cnc-label-manifests/cnc-6040-proposed-component-labels-2high.json \
  --output /tmp/cnc-zbf6-components
python scripts/zbf6_labels.py generate \
  --input /tmp/cnc-label-manifests/cnc-6040-proposed-ac-candidates-UNAPPROVED-2high.json \
  --output /tmp/cnc-zbf6-ac-candidates
```

CadQuery/OpenCASCADE is required according to the library's requirements. These commands generate the named STEP assembly, printable STL and manufacturing report for each batch. **No physical plate solid** is included in the STEP/STL; printable objects are independently placed at Z=0.

Important exclusions:
- Studio physical terminal landing and installed label orientation are **unverified**. Current manifests use `UNMAPPED` and `unresolved`.
- Actual ZBF6 clip compatibility and text legibility are unverified.
- The 12 Rail 1 AC candidate texts are **not approved physical wiring labels**; do not install them until the appropriate terminal assignment and electrical review are complete.
- Do not infer wire connectivity or energization permission from generated text.
- OrcaSlicer toolpaths and the 0.4 mm separation micro-bridges must be inspected. Physical printing and fit require separate approval.

The source Onshape STEP digest remains `de2773881edc9d538ff788221ad7da9e83d1b86910e5cb6904268090c58abfb4`, matching the existing library source archive.

## Paint-fill cavity correction

The current manifests now set `text_mode: engraved` and `text_depth_mm: 0.40`. The library generator subtracts text glyph solids from the central labeling face, leaving recessed paint-fill cavities rather than raised relief. The source STEP has a nominal 0.60 mm central wall, so the 0.40 mm recess leaves approximately 0.20 mm of material behind the cavity. The Boolean cutter extends outside the face for reliability; it does not add penetration to the configured depth. Geometry validation does not establish 0.4 mm nozzle lettering legibility. Verify the actual text toolpaths and fit in OrcaSlicer before printing.

## Short AC engraving and qualification coupon

The eight canonical IDs `TBAC-L1`–`TBAC-L3` and `TBAC-R1`–`TBAC-R5`
are engraved as `AC-L1`–`AC-L3` and `AC-R1`–`AC-R5`. Only the
physical text changes. Component IDs, terminal associations, stack positions
and source provenance remain unchanged. The mapping is applied by
`scripts/cnc_proposed_labels.py` and is reflected in the checked-in manifest.

Generate the complete plate and a separate two-high F01 / AC-L1 coupon:

```sh
python scripts/package_cnc_zbf6.py --output /path/to/new-revision-directory
```

The output directory must not exist. The adjacent ZIP includes STEP, STL,
3MF, self-contained orthographic previews, input manifests, sampled depth and
backing checks, provenance and SHA-256 sums. Its provenance records the
checkout revision; generate from a clean committed checkout for release.
The coupon changes only its own stack assignment. It is not an approved
print or evidence of terminal fit, paint filling or breakaway strength.
Inspect OrcaSlicer toolpaths and obtain separate physical approval.

The release bundle `exports/CNC-ZBF6-Engraved-986dccf.zip` was generated
from `986dccf23366fa9525614f6e45731eb55ef71ad2`. Its SHA-256 is
`858167b9c42de3bf99c81397787f3cd1ba61bece0e66ad0cee6454bc4e6e0e5a`.
The plate STL SHA-256 is
`b0064e822a77b3044aa6b3551444e33e8ee218a05f90532e51c96c84f541070a`;
the coupon STL SHA-256 is
`37d3fad3677df1598535624fcc48446506eac8de4b9516d22d7af2e77915034b`.
Local validation sampled 129 plate glyph floors and eight coupon floors at
0.40 mm depth. The plate contains 32 labels in 18 independent solids; the
coupon contains one two-high solid. STEP and mesh validation and the
round-trip 3MF volume comparison passed. These checks do not establish
physical legibility or snap retention.

The packaged STEP and STL plate sets were regenerated and validated locally, with separate AC candidates remaining unapproved for physical installation. Regenerate later batches with `scripts/build_cnc_labels.py` against the intended CNC Proposed project checkout.
