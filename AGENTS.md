# Development contract

- Hardware authority: `cad/parameters.json` and `scripts/generate.py`, `scripts/mechanisms.py` and `cad/profiles/mechanisms.json`; never hand-edit derived exports.
- Regenerate and validate STEP/STL/3MF and HTML previews with every geometry change.
- Preserve stable DR identifiers; record dimensional and compatibility changes in CHANGELOG.
- Never claim real fit, mechanical retention or electrical safety certification from digital validation.
- Keep HTML viewer self-contained and document its offline usage.
- Preserve license notices and distinguish prototype from planned parts.
- Native FreeCAD parametric migration is a future milestone; do not describe imported STEP objects as parametric.
