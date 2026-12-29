#!/usr/bin/env python3
"""Derive ZBF6 manifests from the CNC Cabinet Studio proposed project and Rail 1 candidates.

This is a manufacturing *proposal*, not a wiring or physical-landing authority.
The existing scripts/zbf6_labels.py generates the actual STEP/STL assemblies.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

GEOMETRY = {
    "model": "ZBF6-0808710",
    "body_width_mm": 5.20,
    "gap_mm": 0.40,
    "max_stack": 2,
    "plate_spacing_mm": 8.0,
    "plate_columns": 4,
    "support_strategy": "integrated",
    "face_cant_degrees": 20,
    "print_orientation": "side-standing",
    "text_height_mm": 2.2,
    "text_relief_mm": 0.18,
    "text_mode": "engraved",
    "text_depth_mm": 0.40,
}
# Same category selection as Cabinet Studio, extended to include the 8
# proposed AC terminal blocks. Planned/unknown entries are deliberately
# retained as candidates and must be reviewed before installation.
CATEGORIES = (
    (re.compile(r"^F\d{2}$"), "FUSES"),
    (re.compile(r"^SIG\d{1,2}$"), "SIGNALS"),
    (re.compile(r"^TB\d{2}$"), "TERMINALS"),
    (re.compile(r"^KR\d{2}$"), "RELAYS"),
    (re.compile(r"^TBAC-L\d+$"), "AC-UP"),
    (re.compile(r"^TBAC-R\d+$"), "AC-DN"),
)

# Physical engraving only. Component IDs and stack assignments remain canonical.
ENGRAVED_TEXT = {
    **{f"TBAC-L{i}": f"AC-L{i}" for i in range(1, 4)},
    **{f"TBAC-R{i}": f"AC-R{i}" for i in range(1, 6)},
}

def row(component: str, text: str, stack: str, position: int) -> dict:
    if text == component:
        text = ENGRAVED_TEXT.get(component, text)
    if not (1 <= len(text) <= 8):
        raise ValueError(f"Unsupported physical label text: {text!r}")
    return {
        "component": component, "terminal": "UNMAPPED", "label": text,
        "model": "ZBF6-0808710", "orientation": "unresolved",
        "stack": stack, "position": position,
    }

def generate(project: dict, candidates: list[dict]) -> tuple[dict, dict, dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    inventory = []
    for component in project["components"]:
        if component["status"] == "removed":
            continue
        for pattern, stack in CATEGORIES:
            if pattern.fullmatch(component["id"]):
                grouped[stack].append(component)
                inventory.append({
                    "id": component["id"], "status": component["status"],
                    "stack": stack, "physical_terminal": None,
                    "orientation_verified": False,
                    "zbf6_holder_fit_verified": False,
                })
                break
    # Deterministic physical sequence: same order as the proposed Studio inventory.
    component_labels = [
        row(component["id"], component["id"], stack, position)
        for stack, components in grouped.items()
        for position, component in enumerate(components, 1)
    ]
    candidate_groups: dict[str, list[dict]] = defaultdict(list)
    for candidate in candidates:
        bank = candidate["bank"]
        if bank not in {"TBAC-L", "TBAC-R"}:
            raise ValueError("Unexpected Rail 1 candidate bank: " + bank)
        stack = "AC-IN" if bank == "TBAC-L" else "AC-OUT"
        if candidate["physical_terminal"] or "unapproved" not in candidate["status"]:
            raise ValueError("Candidate approval/landing state changed; inspect before regenerating")
        candidate_groups[stack].append(candidate)
    candidate_labels = [
        row(c["id"], c["candidate_label"], stack, i)
        for stack, group in candidate_groups.items()
        for i, c in enumerate(group, 1)
    ]
    provenance = {
        "source_repo": "Cdaprod/project-CNC-machine",
        "view": "Proposed", "source_project": "cabinet-studio/projects/cnc-6040.json",
        "electrical_verification": False, "physical_slot_mapping_verified": False,
        "face_orientation_verified": False,
    }
    def manifest(labels, kind):
        return {"schema_version": 1, "manufacturing": dict(GEOMETRY),
                "provenance": dict(provenance, batch=kind), "labels": labels}
    return (
        manifest(component_labels, "component-identity"),
        manifest(candidate_labels, "ac-unapproved"),
        {"project": project.get("name"), "component_inventory": inventory,
         "ac_candidates": candidates,
         "warnings": ["Do not install AC conductor candidates until the owner verifies exact physical landings.",
                      "All ZBF6 fit and top/bottom orientation are provisional.",
                      "Reconcile these results against any newer proposed Cabinet Studio project state."]},
    )

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--candidates-csv", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    project = json.loads(a.project.read_text(encoding="utf-8"))
    with a.candidates_csv.open(newline="", encoding="utf-8") as fh:
        candidates = list(csv.DictReader(fh))
    comp, ac, review = generate(project, candidates)
    a.output.mkdir(parents=True, exist_ok=True)
    for name, obj in [
        ("cnc-6040-proposed-component-labels-2high.json", comp),
        ("cnc-6040-proposed-ac-candidates-UNAPPROVED-2high.json", ac),
        ("manufacturing-review.json", review),
    ]:
        (a.output / name).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"component_labels": len(comp["labels"]),
                      "ac_candidate_labels": len(ac["labels"]), "max_stack": 2}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
