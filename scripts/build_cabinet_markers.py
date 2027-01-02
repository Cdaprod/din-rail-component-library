# SPDX-License-Identifier: MIT
"""Build an auditable marker schedule and optional side-down placement plan."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from cabinet_marker_schedule import from_file
from cabinet_marker_packing import pack


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path, help="Cabinet Studio project JSON")
    ap.add_argument("--out", type=Path, required=True, help="Destination directory")
    ap.add_argument("--include-planned", action="store_true")
    ap.add_argument("--profiles", type=Path, help="Approved machine/profile parameters JSON")
    ap.add_argument("--bed-x", type=float)
    ap.add_argument("--bed-y", type=float)
    a = ap.parse_args(argv)
    schedule = from_file(a.project, include_planned=a.include_planned)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out/"marker-manifest.json").write_text(json.dumps(schedule, indent=2, ensure_ascii=False)+"\n")
    with (a.out/"marker-schedule.csv").open("w", newline="", encoding="utf-8") as file:
        fields = ["component_id", "family", "site", "terminal_id", "text", "full_terminal_ref",
                  "text_status", "component_status", "geometry_status", "print_status"]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(schedule["rows"])
    if a.profiles is not None:
        if a.bed_x is None or a.bed_y is None:
            ap.error("--bed-x and --bed-y are required with --profiles")
        profiles = json.loads(a.profiles.read_text(encoding="utf-8"))
        layout = pack(schedule, profiles, bed_x=a.bed_x, bed_y=a.bed_y)
        (a.out/"strip-plan.json").write_text(json.dumps(layout, indent=2)+"\n")
        print(f"Strips planned: {layout['strip_count']}; blocked: {layout['blocked_count']}")
    print(f"Terminal marker sites: {schedule['marker_count']}")
    print(f"Profile counts: {schedule['count_by_family']}")
    print("All geometry unqualified. No STEP/STL/3MF files have been produced.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
