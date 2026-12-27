# SPDX-License-Identifier: MIT
"""Regression for the owner-supplied ZBF6 STEP and label manufacturing CLI."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import zbf6_labels as zbf6


class ZBF6GeometryTests(unittest.TestCase):
    def setUp(self):
        self.source = ROOT / "scripts" / "ZBF6-0808710-original.step.gz.b64"
        self.example = ROOT / "examples" / "zbf6-labels.json"

    def test_owner_original_is_exact(self):
        self.assertEqual(
            hashlib.sha256(zbf6.source_bytes(self.source)).hexdigest(),
            "de2773881edc9d538ff788221ad7da9e83d1b86910e5cb6904268090c58abfb4")

    def test_parse_rejects_duplicate_position(self):
        data = json.loads(self.example.read_text())
        data["labels"].append(dict(data["labels"][0]))
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "duplicate.json"
            source.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                zbf6.read_manifest(source)

    def test_csv_and_json_record_semantics(self):
        d = zbf6.read_manifest(self.example)
        self.assertEqual(len(d["labels"]), 4)
        self.assertEqual(d["manufacturing"]["body_width_mm"], 5.2)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "labels.csv"
            source.write_text(
                "component,terminal,label,model,orientation,stack,position\n"
                "F01,1,F01,ZBF6-0808710,top,FUSES,1\n")
            parsed = zbf6.read_manifest(source)
            self.assertEqual(parsed["labels"][0]["label"], "F01")

    def test_step_roundtrip_and_contacts(self):
        data = zbf6.read_manifest(self.example)
        with tempfile.TemporaryDirectory() as tmp:
            report = zbf6.generate(data, self.source, Path(tmp))
            self.assertEqual(report["label_count"], 4)
            self.assertEqual(report["stack_count"], 2)
            self.assertEqual(report["step_solid_count"], 2)
            self.assertTrue(report["geometry_valid"])
            self.assertFalse(report["printed_verified"])
            for name in ("cabinet-labels.step", "cabinet-labels.stl",
                         "build-plate.svg", "manufacturing-report.json"):
                self.assertGreater((Path(tmp) / name).stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
