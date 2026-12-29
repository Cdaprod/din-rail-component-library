# SPDX-License-Identifier: MIT
"""Canted face BREP and unresolved installation regressions."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import zbf6_labels as zbf6
import qualify_canted_zbf6 as qualify
import cnc_proposed_labels as cnc


class CantedZBF6Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = zbf6.source_profile(qualify.SOURCE, 5.2)
        cls.cfg = dict(zbf6.DEFAULTS, face_cant_degrees=20, max_stack=2)

    def test_opposing_face_normals_and_perpendicular_recess(self):
        results = []
        for orientation, rotation in (("top", 0), ("bottom", 180)):
            with self.subTest(orientation=orientation):
                _, result = qualify.inspect(self.source, "AC-L1", orientation, self.cfg, rotation)
                self.assertAlmostEqual(result["face_cant_degrees"], 20)
                self.assertAlmostEqual(result["normal_depth_mm"][0], .4)
                self.assertGreater(result["sampled_backing_mm"][0], .19)
                self.assertAlmostEqual(result["original_material_removed_mm3"], 0)
                results.append(result["face_normal"][2])
        self.assertLess(results[0] * results[1], 0)

    def test_unresolved_installation_cannot_generate(self):
        self.assertEqual(cnc.row("TBAC-L1", "TBAC-L1", "AC-UP", 1)["orientation"], "unresolved")
        data = zbf6.read_manifest(ROOT / "examples/cnc-6040-proposed-component-labels-single.json")
        data["labels"][0]["orientation"] = "unresolved"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "unapproved"
            with self.assertRaisesRegex(ValueError, "Resolve installed orientation"):
                zbf6.generate(data, qualify.SOURCE, out)
            self.assertFalse(out.exists())

    def test_coupon_reading_frames_are_explicit(self):
        data = zbf6.read_manifest(qualify.MANIFEST)
        self.assertEqual(data["manufacturing"]["face_cant_degrees"], 20)
        self.assertFalse(data["provenance"]["installation_mapping_verified"])
        for row in data["labels"]:
            self.assertEqual(row["text_rotation_degrees"], 0 if row["orientation"] == "top" else 180)
        self.assertTrue(all(len(rows) == 2 for _, rows in zbf6.groups(data)))

    def test_canted_generation_requires_explicit_text_rotation(self):
        data = zbf6.read_manifest(qualify.MANIFEST)
        del data["labels"][0]["text_rotation_degrees"]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "unapproved"
            with self.assertRaisesRegex(ValueError, "Specify installed text rotation"):
                zbf6.generate(data, qualify.SOURCE, out)
            self.assertFalse(out.exists())

    def test_broad_face_down_places_canted_engraving_plane_on_bed(self):
        cfg = dict(self.cfg, print_orientation="broad-face-down", max_stack=1,
                   support_strategy="none", text_mode="engraved", text_depth_mm=.4)
        for orientation in ("top", "bottom"):
            with self.subTest(orientation=orientation):
                row = {"label": "AC-L1", "orientation": orientation, "text_rotation_degrees": 0}
                part = zbf6.stack_geometry([row], self.source, cfg)
                bed = part.BoundingBox().zmin
                contact = sum(f.Area() for f in part.Faces()
                              if f.geomType() == "PLANE" and f.normalAt().z < -.99999
                              and abs(f.Center().z - bed) < 1e-5)
                self.assertGreater(contact, 20)
                self.assertTrue(part.isValid())


if __name__ == "__main__":
    unittest.main()
