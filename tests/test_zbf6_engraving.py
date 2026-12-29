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
import cnc_proposed_labels as cnc
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt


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

    def test_ac_engraving_mapping_preserves_identity_and_stack(self):
        manifest = zbf6.read_manifest(
            ROOT / "examples/cnc-6040-proposed-component-labels-2high.json")
        expected = {
            **{f"TBAC-L{i}": f"AC-L{i}" for i in range(1, 4)},
            **{f"TBAC-R{i}": f"AC-R{i}" for i in range(1, 6)},
        }
        self.assertEqual(cnc.ENGRAVED_TEXT, expected)
        for r in manifest["labels"]:
            if r["component"] not in expected:
                continue
            self.assertEqual(r["label"], expected[r["component"]])
            self.assertEqual(r["terminal"], "UNMAPPED")
            self.assertEqual(r["stack"], "AC-UP" if "-L" in r["component"] else "AC-DN")
            generated = cnc.row(r["component"], r["component"], r["stack"], r["position"])
            self.assertEqual(generated, r)
        self.assertEqual(sum(r["component"] in expected for r in manifest["labels"]), 8)
        self.assertEqual(cnc.row("OTHER", "OTHER", "S", 1)["label"], "OTHER")
        self.assertEqual(cnc.row("TBAC-L1", "CUSTOM", "S", 1)["label"], "CUSTOM")

    def test_actual_cavity_depth_and_backing(self):
        cfg = dict(zbf6.DEFAULTS, text_mode="engraved", text_depth_mm=.4)
        for name in ("F01", "AC-L1", "AC-R5"):
            with self.subTest(label=name):
                solid = zbf6.label_solid(self.source, name, "top", cfg)
                floors = [f for f in solid.Faces()
                          if f.normalAt().x < -.999 and abs(f.Center().x - .4) < 1e-5]
                self.assertTrue(floors)
                face = floors[0]
                vertices, triangles = face.tessellate(.01)
                a, b, c = (vertices[j] for j in triangles[0])
                point = (a + b + c).multiply(1 / 3)
                inter = IntCurvesFace_ShapeIntersector()
                inter.Load(solid.wrapped, 1e-6)
                inter.Perform(gp_Lin(gp_Pnt(-.01, point.y, point.z),
                                     gp_Dir(1, 0, 0)), 0, 2)
                xs = sorted({round(inter.Pnt(i).X(), 6)
                             for i in range(1, inter.NbPnt() + 1)})
                self.assertAlmostEqual(xs[0], .4, places=5)
                self.assertGreaterEqual(xs[1] - xs[0], .19999)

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
