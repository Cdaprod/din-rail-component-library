#!/usr/bin/env python3
"""Generate individual unstacked CNC label plates from a local Cabinet Studio checkout."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cnc", type=Path, default=ROOT.parent / "project-CNC-machine")
    p.add_argument("--output", type=Path, default=ROOT / "exports" / "cnc-label-plates")
    p.add_argument("--include-ac-candidates", action="store_true")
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
                  "candidate_csv_sha256": hashlib.sha256(candidates.read_bytes()).hexdigest()}
    manifests = output / "manifests"
    subprocess.run([sys.executable, str(ROOT / "scripts/cnc_proposed_labels.py"),
                    "--project", str(project), "--candidates-csv", str(candidates),
                    "--output", str(manifests)], check=True)
    batches = [("components", "cnc-6040-proposed-component-labels-single.json")]
    if a.include_ac_candidates:
        batches.append(("AC-UNAPPROVED", "cnc-6040-proposed-ac-candidates-UNAPPROVED-single.json"))
    for name, manifest in batches:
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
