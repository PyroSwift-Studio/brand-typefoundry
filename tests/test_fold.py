"""Complete Fold artifact contract through the public build seam."""
from pathlib import Path
import tempfile
import unittest

from fontTools.ttLib import TTFont
from test_build import ROOT, build

SOURCE = ROOT / "sources/Fold-Display.ufo"
STEM = "PyroSwiftFoldDisplay-Regular"
CODES = set(range(32, 127)) | {0xA0, 0xA3, 0xA5, 0xB0, 0xB7, 0xD7, 0xF7,
                              0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D,
                              0x2022, 0x2026, 0x20AC, 0x2212, 0x2192}

class FoldTest(unittest.TestCase):
    def test_complete_repertoire(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = build(SOURCE, out)
            self.assertEqual(result.returncode, 0, result.stderr)
            with TTFont(out / (STEM + ".ttf")) as font:
                self.assertEqual(set(font.getBestCmap()), CODES)
                self.assertEqual(len(font.getGlyphOrder()), 114)

    def test_reopened_artifacts_have_same_metrics_and_rasters(self):
        from PIL import ImageFont
        from outline_contract import outline_errors

        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for out in (a, b):
                result = build(SOURCE, out)
                self.assertEqual(result.returncode, 0, result.stderr)
            masks = []
            metrics = []
            for ext in ("ttf", "woff2"):
                path = a / (STEM + "." + ext)
                self.assertEqual(path.read_bytes(), (b / path.name).read_bytes())
                with TTFont(path) as font:
                    cmap = font.getBestCmap()
                    self.assertEqual(set(cmap), CODES)
                    self.assertEqual(len(font.getGlyphOrder()), 114)
                    self.assertEqual(font.getGlyphOrder()[0], ".notdef")
                    self.assertEqual(font["name"].getDebugName(5), "Version 0.003")
                    self.assertEqual(font["hhea"].ascent, 800)
                    self.assertEqual(font["hhea"].descent, -220)
                    self.assertEqual(font["OS/2"].usWeightClass, 400)
                    self.assertEqual(font["OS/2"].fsType, 4)
                    self.assertEqual([font["hmtx"][cmap[ord(c)]][0]
                                      for c in "0123456789"], [650] * 10)
                    self.assertEqual([font["hmtx"][cmap[c]][0] for c in (32,160)],
                                     [260,260])
                    blank = {c for c,g in cmap.items() if not font["glyf"][g].numberOfContours}
                    self.assertEqual(blank, {32,160})
                    for name in font.getGlyphOrder():
                        glyph = font["glyf"][name]
                        advance, lsb = font["hmtx"][name]
                        self.assertTrue(0 < advance <= 1200, name)
                        if glyph.numberOfContours:
                            self.assertGreaterEqual(lsb, 0, name)
                            self.assertGreaterEqual(advance-glyph.xMax, 0, name)
                            self.assertGreaterEqual(glyph.yMin, -220, name)
                            self.assertLessEqual(glyph.yMax, 800, name)
                        self.assertEqual(list(outline_errors(font,name)), [])
                    metrics.append(font["hmtx"].metrics)
                ext_masks = {}
                for size in (24,32,48,96):
                    face = ImageFont.truetype(str(path),size,layout_engine=ImageFont.Layout.BASIC)
                    for c in sorted(CODES):
                        mask = face.getmask(chr(c))
                        self.assertEqual(mask.getbbox() is None, c in (32,160), hex(c))
                        ext_masks[size,c] = (mask.size, bytes(mask))
                    for chars in ("Il1","O0","+−×÷"):
                        self.assertEqual(len({ext_masks[size,ord(c)] for c in chars}), len(chars))
                masks.append(ext_masks)
            self.assertEqual(metrics[0], metrics[1])
            self.assertEqual(masks[0], masks[1])

    def test_harfbuzz_pair_positioning_and_figures(self):
        import json
        import shutil
        import subprocess

        hb = shutil.which("hb-shape")
        if not hb:
            self.skipTest("hb-shape unavailable")
        pairs = {"AV":-75, "VA":-75, "To":-70, "Ty":-57, "Wa":-43,
                 "Yo":-72, "Py":-24, "Sw":-12, "ft":8}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = build(SOURCE,out)
            self.assertEqual(result.returncode,0,result.stderr)
            decoded = out / "decoded.ttf"
            with TTFont(out / (STEM + ".woff2")) as font:
                font.flavor = None
                font.save(decoded)
            shapes = []
            for path in (out / (STEM+".ttf"),decoded):
                def shape(s,enabled):
                    return json.loads(subprocess.check_output(
                        [hb,str(path),s,"--features=kern="+str(enabled),
                         "--output-format=json"],text=True))
                results = []
                for pair, delta in pairs.items():
                    on,off = shape(pair,1),shape(pair,0)
                    self.assertEqual([g["g"] for g in on],[g["g"] for g in off])
                    self.assertEqual(sum(g["ax"] for g in on)-sum(g["ax"] for g in off),delta)
                    results.extend((on,off))
                self.assertEqual([g["ax"] for g in shape("0192837465",1)],[650]*10)
                self.assertEqual(shape("A\u00a0V",1)[1]["ax"],260)
                shapes.append(results)
            self.assertEqual(shapes[0],shapes[1])

    def test_duplicate_unicode_is_rejected_before_outputs(self):
        import shutil
        import xml.etree.ElementTree as ET
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = tmp/"duplicate.ufo"
            shutil.copytree(SOURCE,source)
            path = source/"glyphs/A_.glif"
            tree = ET.parse(path)
            tree.getroot().find("unicode").set("hex","0048")
            tree.write(path,encoding="utf-8",xml_declaration=True)
            result = build(source,tmp/"out")
            self.assertNotEqual(result.returncode,0)
            self.assertIn("Duplicate Unicode U+0048",result.stderr)
            self.assertFalse((tmp/"out").exists())
