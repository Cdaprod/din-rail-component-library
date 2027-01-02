# SPDX-License-Identifier: MIT
"""Deterministic conservative plan for side-printed detachable marker strips.

A planned strip is not a printable or fit-qualified solid. Mechanical envelopes,
bridge parameters and printer constraints must be explicitly measured/provided.
"""
from __future__ import annotations

import math


def pack(order: dict, profiles: dict, *, bed_x: float, bed_y: float, gap: float = 2.0) -> dict:
    """Pack independently qualified same-profile labels in side-down rows.

    This packer does not create bridges or trust unqualified hardware dimensions.
    It refuses a profile without an explicitly accepted side-down footprint.
    """
    if not all(math.isfinite(v) and v > 0 for v in [bed_x, bed_y, gap]):
        raise ValueError("Bed dimensions and gap must be positive finite values")
    strips = []
    blocked = []
    grouped = {}
    for row in order["rows"]:
        grouped.setdefault(row["family"], []).append(row)
    for family in sorted(grouped):
        spec = profiles.get(family)
        if not spec or spec.get("qualification") != "measured_and_approved":
            blocked.extend({"component_id": r["component_id"], "site": r["site"],
                            "reason": "measured_and_approved profile required"} for r in grouped[family])
            continue
        if spec.get("print_orientation") != "side_down":
            raise ValueError(f"{family}: explicit side_down orientation required")
        w, h = spec["footprint_mm"]
        if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in (w, h)):
            raise ValueError(f"{family}: invalid footprint")
        # Leave bed boundaries and inter-strip space; actual frangible bridge
        # placement requires a separately validated geometry generator.
        if w > bed_x:
            raise ValueError(f"{family}: rotated footprint exceeds bed X")
        ncol = math.floor((bed_y + gap) / (h + gap))
        if ncol < 1:
            raise ValueError(f"{family}: no marker fits supplied print bed")
        remaining = grouped[family]
        for idx in range(0, len(remaining), ncol):
            block = remaining[idx:idx+ncol]
            strips.append({
                "id": f"{family}-row-{idx//ncol+1:03d}",
                "family": family,
                "print_orientation": "side_down",
                "labels": [
                    {"component_id": r["component_id"], "site": r["site"],
                     "text": r["text"], "x_mm": 0.0, "y_mm": round(j*(h+gap), 4)}
                    for j, r in enumerate(block)
                ],
                "geometry_status": "placement_only_bridges_not_generated",
                "bounds_mm": [w, round(len(block)*h+(len(block)-1)*gap, 4)],
            })
    return {
        "format": "marker-strip-layout/v1",
        "source_project_sha256": order["project_sha256"],
        "print_bed_mm": [bed_x, bed_y],
        "strip_count": len(strips),
        "planned_label_count": sum(len(s["labels"]) for s in strips),
        "blocked_count": len(blocked),
        "blocked": blocked,
        "strips": strips,
        "warning": "No CAD strip solids or frangible bridges are generated; do not slice as a printable artifact.",
    }
