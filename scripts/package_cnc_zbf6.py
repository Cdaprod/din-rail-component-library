#!/usr/bin/env python3
"""Build and package independently placed CNC ZBF6 label plates, no vertical stacks."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import cadquery as cq
import trimesh

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_single_plate(folder: Path, expected_count: int) -> dict:
    """Ensure independent manufacturable solids, not connected two-high strips."""
    step_path = folder / "cabinet-labels.step"
    stl_path = folder / "cabinet-labels.stl"
    report = json.loads((folder / "manufacturing-report.json").read_text())
    if report["label_count"] != expected_count:
        raise ValueError("Label count differs from manufacturing manifest")
    if report["stack_count"] != expected_count:
        raise ValueError("Unexpected stacked label in the manufacturing report")
    if any(len(item["labels"]) != 1 or item["solid_count"] != 1
           for item in report["stacks"]):
        raise ValueError("A plate contains a multi-label strip")
    solids = cq.importers.importStep(str(step_path)).solids().vals()
    if len(solids) != expected_count or not all(s.isValid() for s in solids):
        raise ValueError("STEP must contain exactly one valid solid per label")
    mesh = trimesh.load_mesh(stl_path)
    if not mesh.is_watertight or not mesh.is_winding_consistent:
        raise ValueError("STL must be watertight with consistent winding")
    pieces = mesh.split(only_watertight=False)
    if len(pieces) != expected_count:
        raise ValueError("STL must contain exactly one separate shell per label")
    if not all(piece.is_watertight for piece in pieces):
        raise ValueError("STL contains an open label shell")
    boxes = [part.BoundingBox() for part in solids]
    for i, a in enumerate(boxes):
        for b in boxes[i+1:]:
            overlap_x = min(a.xmax, b.xmax) - max(a.xmin, b.xmin)
            overlap_y = min(a.ymax, b.ymax) - max(a.ymin, b.ymin)
            if overlap_x > 1e-4 and overlap_y > 1e-4:
                raise ValueError("Label footprints overlap in XY on the virtual plate")
    return {
        "label_count": expected_count,
        "step_solid_count": len(solids),
        "stl_shell_count": len(pieces),
        "all_stl_shells_watertight": True,
        "maximum_labels_per_part": 1,
        "integrated_between_label_bridges": False,
        "fit_verified": False,
        "slicer_verified": False,
        "physical_print_verified": False,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cnc", type=Path, default=ROOT.parent / "project-CNC-machine")
    p.add_argument("--output", type=Path, required=True,
                   help="New output directory, with a matching ZIP produced alongside it")
    p.add_argument("--include-ac-candidates", action="store_true")
    p.add_argument("--orientation-map", type=Path, required=True,
                   help="Verified canonical-ID holder direction and text rotation JSON")
    args = p.parse_args()
    target = args.output.resolve()
    if target.exists() or target.with_suffix(".zip").exists():
        p.error("Output directory or corresponding ZIP already exists")
    cmd = [sys.executable, str(ROOT / "scripts/build_cnc_labels.py"),
           "--cnc", str(args.cnc), "--output", str(target)]
    if args.include_ac_candidates:
        cmd.append("--include-ac-candidates")
    cmd.extend(["--orientation-map", str(args.orientation_map)])
    subprocess.run(cmd, check=True)
    batches = [("components", "cnc-6040-proposed-component-labels-single.json")]
    if args.include_ac_candidates:
        batches.append(("AC-UNAPPROVED", "cnc-6040-proposed-ac-candidates-UNAPPROVED-single.json"))
    evidence = {}
    for folder_name, manifest_name in batches:
        manifest = json.loads((target / "manifests" / manifest_name).read_text())
        cfg = manifest["manufacturing"]
        if cfg["max_stack"] != 1 or cfg["support_strategy"] != "none":
            raise ValueError("Manufacturing config must forbid label stacking")
        folder = target / folder_name
        # Wrapper renames CAD outputs to a recognizable batch name.
        for ext in ("step", "stl"):
            renamed = folder / (folder_name + "-Plate." + ext)
            standard = folder / ("cabinet-labels." + ext)
            if not renamed.exists():
                raise ValueError(f"Missing {renamed}")
            renamed.rename(standard)
        try:
            evidence[folder_name] = verify_single_plate(folder, len(manifest["labels"]))
        finally:
            for ext in ("step", "stl"):
                (folder / ("cabinet-labels." + ext)).rename(
                    folder / (folder_name + "-Plate." + ext))
    (target / "validation.json").write_text(json.dumps(evidence, indent=2) + "\n")
    files = sorted(f for f in target.rglob("*") if f.is_file())
    (target / "SHA256SUMS").write_text("".join(
        f"{sha256(f)}  {f.relative_to(target).as_posix()}\n" for f in files))
    archive_path = target.with_suffix(".zip")
    with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6) as archive:
        for file in sorted(target.rglob("*")):
            if file.is_file():
                archive.write(file, file.relative_to(target).as_posix())
    with zipfile.ZipFile(archive_path) as archive:
        if archive.testzip():
            raise ValueError("Package ZIP failed integrity check")
        for line in (target / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ", 1)
            if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError("ZIP checksum mismatch for " + name)
    print(json.dumps({"zip": str(archive_path),
                      "sha256": sha256(archive_path), "validation": evidence}, indent=2))


if __name__ == "__main__":
    main()
