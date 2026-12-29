# SPDX-License-Identifier: MIT
"""Paint-fill engraving regression on the owner-provided ZBF6 STEP."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import zbf6_labels as zbf6


class EngravedZBF6Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = zbf6.source_profile(
            ROOT / "scripts/ZBF6-0808710-original.step.gz.b64", 5.20)

    def test_paint_fill_cavity_removes_material(self):
        config = dict(zbf6.DEFAULTS, text_mode="engraved", text_depth_mm=.40)
        solid = zbf6.label_solid(self.source, "F01", "top", config)
        self.assertTrue(solid.isValid())
        self.assertEqual(len(solid.Solids()), 1)
        self.assertLess(solid.Volume(), self.source.Volume() - .02)
        # Deepest tool cut remains within the 0.6 mm nominal central wall.
        self.assertGreaterEqual(solid.BoundingBox().xmin, -.0001)

    def test_legacy_embossing_remains_opt_in(self):
        config = dict(zbf6.DEFAULTS, text_mode="embossed")
        raised = zbf6.label_solid(self.source, "F01", "top", config)
        self.assertGreater(raised.Volume(), self.source.Volume())
        self.assertLess(raised.BoundingBox().xmin, -.01)

    def test_engraving_on_long_identifiers(self):
        cfg = dict(zbf6.DEFAULTS, text_mode="engraved", text_depth_mm=.40)
        for name in ("TBAC-L1", "TBAC-R5", "SIG8", "VFD-N"):
            with self.subTest(label=name):
                solid = zbf6.label_solid(self.source, name, "top", cfg)
                self.assertEqual(len(solid.Solids()), 1)
                self.assertLess(solid.Volume(), self.source.Volume() - .02)

    def test_manifest_declares_engraving_and_two_high(self):
        for filename in ("cnc-6040-proposed-component-labels-2high.json",
                         "cnc-6040-proposed-ac-candidates-UNAPPROVED-2high.json"):
            with self.subTest(manifest=filename):
                data = zbf6.read_manifest(ROOT / "examples" / filename)
                self.assertEqual(data["manufacturing"]["text_mode"], "engraved")
                self.assertAlmostEqual(data["manufacturing"]["text_depth_mm"], .4)
                self.assertEqual(data["manufacturing"]["max_stack"], 2)
                self.assertTrue(all(len(rows) <= 2 for _, rows in zbf6.groups(data)))


if __name__ == "__main__":
    unittest.main()
