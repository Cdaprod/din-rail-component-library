# SPDX-License-Identifier: MIT
import json
import pathlib
import sys
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from marker_tags import variants, dimensions, model, marker_models
P=json.loads((ROOT/'cad/parameters.json').read_text())

class MarkerTests(unittest.TestCase):
    def test_presets_and_single_solids(self):
        self.assertEqual(variants(P),{'DR-009-P52':5.2,'DR-009-P62':6.2,'DR-009-P82':8.2})
        for name,shape in marker_models(P).items():
            d=dimensions(P,variants(P)[name])
            s=shape.val()
            self.assertTrue(s.isValid(),name)
            self.assertEqual(len(s.Solids()),1,name)
            self.assertAlmostEqual(s.BoundingBox().xlen,d['width'],places=5)
            self.assertAlmostEqual(s.BoundingBox().zlen,d['clip_depth']+d['plate_thickness'],places=5)
    def test_bad_parameters(self):
        for update in ({'marker_clip_spacing':.5},{'marker_clip_width':6},
                       {'marker_ramp_length':3},{'marker_barb_height':4},
                       {'marker_text_depth':.5},{'marker_length':float('nan')}):
            with self.subTest(update=update),self.assertRaises(ValueError):
                dimensions(dict(P,**update),5.2)
        for update in ({'marker_pitches':[5.2,5.2,6.2]},{'marker_pitches':[5.21,6.2]},
                       {'marker_pitch':7.1}):
            with self.subTest(update=update),self.assertRaises(ValueError):
                variants(dict(P,**update))
    def test_optional_engraving(self):
        blank=model(P,6.2).val()
        text=model(dict(P,marker_text='K1'),6.2).val()
        self.assertTrue(text.isValid())
        self.assertEqual(len(text.Solids()),1)
        self.assertLess(text.Volume(),blank.Volume())
        with self.assertRaises(ValueError):
            model(dict(P,marker_text='too long to fit inside the face'),6.2)

if __name__=='__main__':
    unittest.main()
