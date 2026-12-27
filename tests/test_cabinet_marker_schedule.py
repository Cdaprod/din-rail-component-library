# SPDX-License-Identifier: MIT
"""Dependency-light tests for Cabinet Studio manufacturing schedule and placement."""
import copy
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from cabinet_marker_schedule import resolve
from cabinet_marker_packing import pack


def fixture():
    return {
        "components": [
            {"id": "F01", "kind": "fuse", "status": "installed",
             "pins": [{"id": "IN"}, {"id": "OUT"}]},
            {"id": "TB01", "kind": "terminal", "status": "installed",
             "pins": [{"id": p} for p in ("U.in", "L.in", "U.out", "L.out")]},
            {"id": "SIG1", "kind": "terminal", "status": "installed",
             "pins": [{"id": p} for p in ("SIG.in", "0V.in", "SIG.out", "0V.out")]},
            {"id": "F05", "kind": "fuse", "status": "installed",
             "pins": [{"id": "IN"}, {"id": "OUT"}]},
        ],
        "connections": [{"id": "W001", "status": "planned"}],
    }


class MarkerScheduleTests(unittest.TestCase):
    def test_order_is_deterministic_and_source_untouched(self):
        project = fixture()
        before = copy.deepcopy(project)
        a = resolve(project)
        b = resolve(project)
        self.assertEqual(a, b)
        self.assertEqual(project, before)
        self.assertEqual(a["marker_count"], 11)

    def test_fuse_top_site_and_unknown_family(self):
        project = fixture()
        project["components"] = [project["components"][0], project["components"][3]]
        order = resolve(project)
        self.assertEqual(order["marker_count"], 3)
        self.assertEqual([r["site"] for r in order["rows"]], ["input", "output", "top"])
        self.assertEqual(order["unclassified_terminal_like_components"], ["F05"])
        self.assertIsNone(order["rows"][2]["terminal_id"])
        self.assertEqual(order["rows"][2]["text"], "F01")\n        self.assertEqual(order["rows"][0]["text"], "F01I")\n        self.assertEqual(order["rows"][0]["full_terminal_ref"], "F01:IN")

    def test_known_double_level(self):
        project = fixture()
        project["components"] = [project["components"][1]]
        order = resolve(project)
        self.assertEqual(order["marker_count"], 4)\n        self.assertTrue(all(len(r["text"]) <= 4 for r in order["rows"]))
        self.assertEqual([r["terminal_id"] for r in order["rows"]],
                         ["U.in", "L.in", "U.out", "L.out"])

    def test_sig_pin_aliases_match_physical_sites(self):
        project = fixture()
        project["components"] = [project["components"][2]]
        rows = resolve(project)["rows"]
        self.assertEqual([r["terminal_id"] for r in rows],
                         ["SIG.in", "0V.in", "SIG.out", "0V.out"])

    def test_unqualified_geometry_blocked(self):
        project = fixture()
        project["components"] = [project["components"][0]]
        order = resolve(project)
        p = pack(order, {}, bed_x=200, bed_y=200)
        self.assertEqual(p["blocked_count"], 3)
        self.assertEqual(p["strip_count"], 0)

    def test_packing_requires_approved_side_down_profile(self):
        project = fixture()
        project["components"] = [project["components"][0]]
        order = resolve(project)
        spec = {"phoenix-pt4-hesi": {
            "qualification": "measured_and_approved",
            "print_orientation": "side_down",
            "footprint_mm": [15.0, 7.0],
        }}
        plan = pack(order, spec, bed_x=32, bed_y=20, gap=2.0)
        self.assertEqual(plan["planned_label_count"], 3)
        self.assertEqual(plan["strip_count"], 2)
        self.assertTrue(all(s["geometry_status"] ==
                            "placement_only_bridges_not_generated" for s in plan["strips"]))


if __name__ == "__main__":
    unittest.main()
