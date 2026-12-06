# SPDX-License-Identifier: MIT
import copy
import json
import pathlib
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from label_pads import pitches,dimensions

P=json.loads((pathlib.Path(__file__).resolve().parents[1]/"cad/parameters.json").read_text())

class LabelGeometryParameters(unittest.TestCase):
    def test_pitch_schedule(self):
        expected={"DR-005-P52":4.9,"DR-005-P62":5.9,
                  "DR-005-P82":7.9,"DR-005-P102":9.9,"DR-005-P175":17.2}
        actual=pitches(P)
        self.assertEqual(len(actual),6)
        for name,projection in expected.items():
            self.assertAlmostEqual(dimensions(P,actual[name])["projection"],projection)

    def test_unilateral_bounds_and_flush_opposite_side(self):
        half=P["partition_thickness"]/2
        for side in (-1,1):
            config=dict(P,group_flange_side=side)
            for pitch in pitches(config).values():
                d=dimensions(config,pitch)
                self.assertAlmostEqual(d["x0"] if side==1 else d["x1"],side*half)
                self.assertAlmostEqual(d["x1"]-d["x0"],pitch-config["group_edge_clearance"])

    def test_reject_duplicate_pitch_codes(self):
        bad=dict(P,group_terminal_pitches=[5.2,5.2])
        with self.assertRaises(ValueError): pitches(bad)

    def test_reject_unrepresentable_pitch_codes(self):
        bad=dict(P,group_terminal_pitches=[5.21,6.2],group_terminal_pitch=6.2)
        with self.assertRaises(ValueError): pitches(bad)

    def test_reject_missing_default(self):
        bad=dict(P,group_terminal_pitch=9.2)
        with self.assertRaises(ValueError): pitches(bad)

    def test_reject_illegal_dimensions(self):
        for updates in (dict(group_edge_clearance=6.2),
                        dict(group_flange_side=0),
                        dict(group_flange_length=100),
                        dict(group_flange_thickness=50)):
            bad=dict(P,**updates)
            with self.assertRaises(ValueError):
                dimensions(bad,6.2)

if __name__=="__main__": unittest.main()
