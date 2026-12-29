# Changelog

## Unreleased

- Place individual CNC ZBF6 labels broad engraved face down on the bed, rotating each actual canted plane to the build surface. Preserve the original snap geometry and installed holder mapping.

- Default the 32 individual CNC labels to the owner's provisional upper/0° holder
  mapping. Preserve canonical IDs, 20° faces and shortened AC engravings; export
  3MF and offline CAD inspection previews with the plate package. Physical fit
  remains unverified.
- Add experimental opposing 20° ZBF6 face variants and explicit text rotation.
  Hold CNC plate generation until installed holder assignments are resolved;
  provide separate two-high inspection coupons without changing the source STEP.
- Shorten the eight CNC AC label engravings to AC-L/R identifiers while retaining canonical component IDs and stack assignments.
- Measure engraving depth from the face without the former 0.015 mm inward allowance. Add a separate F01 / AC-L1 two-high coupon and validated manufacturing package.

## 0.6.0 (prototype)
- Add DR-009 dual-leg device identification markers at nominal 5.2, 6.2 and 8.2 mm pitches.
- Parameterize face, leg spacing, insertion depth, roots, ramps, barbs and optional engraving; validate gap, envelope and two shoulders in source and STEP.
- Provisional interface, no physical fit, retention, fatigue or electrical rating claims. Existing DR identifiers unchanged.

## 0.5.0 (prototype)
- Hardened pitch profile validation, unique variant names, both unilateral orientations, full STEP envelope regression and viewer mechanism selection for all six labeled outputs.
- Corrected README model inventory to 18; added unit tests and explicit measurement-dependent clearance exclusions.
- DR-005 unilateral top-facing label flange; unchanged DR-003 single-side mechanism.
- Configurable projection, side, thickness and length; validate added material and preserved base.
- Blank label surface; installed clearance and physical fit unverified.

## 0.4.0 (prototype)
- DR-003 and DR-005 use one exterior press lever and one passive fixed hook; two independent seating springs remain.
- Added a single-side topology coupon. All prior studies are preserved as comparison controls.
- Sampled nominal opening, pivot, tangential slide, withdrawal and spring relaxation; external access ray checked against part only.
- Viewer shows the single actuator, passive pivot and actual sampled release states.
- Physical accessibility, fit, spring recovery and force qualification remain pending.

## 0.3.0 (prototype)
- Three planar topology coupons with mirrored jaws, independent flange seating springs, rounded beam paths, release surfaces and travel-limit shoulders.
- DR-003 and DR-005 use the opposed-lever study; legacy coupons and clamp components preserved.
- Nominal top-hat rail, prescribed opening and withdrawal sweeps, pad contact and interference checks.
- Offline viewer: actual generated state polygons with separate spring/rail colors, full-width mobile selector.
- Not a force equilibrium, FEA, fatigue or physical fit result.

## 0.2.0 (prototype)
- DR-003 and DR-005 now use a monolithic 2.4 mm YZ rail profile with two retention shoulders, a ramp and rounded compliant relief slot; previous 12 mm / 16 mm axial envelopes no longer apply.
- Three fit coupons; static exported STEP thickness, shoulder and slot checks; idealized strain estimates only.
- DR-001, DR-004 and the legacy label insert retain existing geometry. DR-005 loses its recessed deck and uses an in-plane label tab instead.
- Offline viewer adds a YZ profile view; preview generation includes all nine models.
- Physical rail measurements, insertion-path and fatigue qualification remain pending.

## 0.1.0
- Initial bracket, removable jaw, divider, label carrier, labeled divider and insert.
- JSON parameter authority, CadQuery generator, STEP/STL/3MF round-trip checks and self-contained preview.
- FreeCAD STEP import macro; not yet tested in FreeCAD.
- Hardware measurements and bench qualification pending.

- DR-005 pitch-derived flange variants: 5.2, 6.2, 8.2, 10.2 and 17.5 mm; default 6.2 mm, 0.3 mm edge clearance.
