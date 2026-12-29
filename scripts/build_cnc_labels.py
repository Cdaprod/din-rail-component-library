#!/usr/bin/env python3
"""Generate individual unstacked CNC label plates from a local Cabinet Studio checkout."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ORIENTATION_MAP = ROOT / "examples/cnc-zbf6-provisional-upper-holder-map.json"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cnc", type=Path, default=ROOT.parent / "project-CNC-machine")
    p.add_argument("--output", type=Path, default=ROOT / "exports" / "cnc-label-plates")
    p.add_argument("--include-ac-candidates", action="store_true")
    p.add_argument("--orientation-map", type=Path, default=DEFAULT_ORIENTATION_MAP,
                   help="JSON mapping canonical IDs to holder direction and 0/180 text rotation")
    a = p.parse_args()
    cnc = a.cnc.resolve()
    studio = cnc / "cabinet-studio"
    project = studio / "projects/cnc-6040.json"
    candidates = studio / "manufacturing/rail1-ac-label-candidates.csv"
    output = a.output.resolve()
    if output.exists():
        p.error("Output already exists; choose a new --output directory")
    def git(path):
        return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
    provenance = {"cnc_commit": git(cnc), "library_commit": git(ROOT),
                  "project_sha256": hashlib.sha256(project.read_bytes()).hexdigest(),
                  "candidate_csv_sha256": hashlib.sha256(candidates.read_bytes()).hexdigest(),
                  "orientation_map_sha256": hashlib.sha256(a.orientation_map.read_bytes()).hexdigest(),
                  "holder_fit_verified": False}
    manifests = output / "manifests"
    subprocess.run([sys.executable, str(ROOT / "scripts/cnc_proposed_labels.py"),
                    "--project", str(project), "--candidates-csv", str(candidates),
                    "--output", str(manifests)], check=True)
    batches = [("components", "cnc-6040-proposed-component-labels-single.json")]
    if a.include_ac_candidates:
        batches.append(("AC-UNAPPROVED", "cnc-6040-proposed-ac-candidates-UNAPPROVED-single.json"))
    orientation_map = {}
    if a.orientation_map:
        orientation_map = json.loads(a.orientation_map.read_text(encoding="utf-8"))
        if not isinstance(orientation_map, dict):
            p.error("--orientation-map must be a JSON object keyed by canonical component ID")
    for name, manifest in batches:
        manifest_path = manifests / manifest
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        for label in data["labels"]:
            setting = orientation_map.get(label["component"])
            if setting is not None:
                if (not isinstance(setting, dict)
                        or setting.get("orientation") not in ("top", "bottom")
                        or setting.get("text_rotation_degrees") not in (0, 180)):
                    p.error("Invalid installed orientation for " + label["component"])
                label["orientation"] = setting["orientation"]
                label["text_rotation_degrees"] = setting["text_rotation_degrees"]
        unresolved = [label["component"] for label in data["labels"]
                      if label["orientation"] == "unresolved"
                      or "text_rotation_degrees" not in label]
        if unresolved:
            p.error("Unverified installed label orientation/rotation: "
                    + ", ".join(unresolved)
                    + ". Supply --orientation-map with the owner's holder assignments.")
        data.setdefault("provenance", {}).update({
            "holder_mapping_source": a.orientation_map.name,
            "holder_fit_verified": False,
        })
        manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        dest = output / name
        subprocess.run([sys.executable, str(ROOT / "scripts/zbf6_labels.py"), "generate",
                        "--input", str(manifests / manifest), "--output", str(dest),
                        "--max-stack", "1", "--support", "none"], check=True)
        for ext in ("step", "stl"):
            (dest / ("cabinet-labels." + ext)).rename(dest / (name + "-Plate." + ext))
    (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print("Generated plates:", output)
    print("Review fit, orientation and slicer toolpaths before printing.")

if __name__ == "__main__":
    main()
