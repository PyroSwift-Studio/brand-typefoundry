"""Observable Fold control build contract; not a full repertoire claim."""
from pathlib import Path
import tempfile
import unittest

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from test_build import ROOT, build

SOURCE = ROOT / "sources/Fold-Display.ufo"
STEM = "PyroSwiftFoldDisplay-Regular"
CONTROL = " HOnoaesgrtPRSWYy01Il.,:;!?-'"


class ControlTest(unittest.TestCase):
    def test_control_is_original_regular_font_with_reproducible_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for out in (a, b):
                result = build(SOURCE, out)
                self.assertEqual(result.returncode, 0, result.stderr)
            rasters = []
            for ext in ("ttf", "woff2"):
                p = a / (STEM + "." + ext)
                self.assertEqual(p.read_bytes(), (b / p.name).read_bytes())
                with TTFont(p) as font:
                    cmap = font.getBestCmap()
                    self.assertTrue(set(map(ord, CONTROL)) <= set(cmap))
                    self.assertEqual(font["head"].unitsPerEm, 1000)
                    self.assertEqual(font["OS/2"].sCapHeight, 700)
                    self.assertEqual(font["OS/2"].sxHeight, 520)
                    self.assertEqual(font["OS/2"].usWeightClass, 400)
                    self.assertEqual(font["OS/2"].fsSelection & 0x61, 0x40)
                    self.assertEqual(font["name"].getDebugName(1), "PyroSwift Fold Display")
                    self.assertEqual(font["name"].getDebugName(2), "Regular")
                    self.assertIsNone(font["name"].getDebugName(13))
                    self.assertEqual(font["hmtx"][cmap[ord("0")]][0], font["hmtx"][cmap[ord("1")]][0])
                    for char in CONTROL[1:]:
                        name = cmap[ord(char)]
                        glyph = font["glyf"][name]
                        advance, lsb = font["hmtx"][name]
                        self.assertGreater(glyph.numberOfContours, 0, char)
                        self.assertGreaterEqual(lsb, 0, char)
                        self.assertGreaterEqual(advance - glyph.xMax, 0, char)
                        self.assertGreaterEqual(glyph.yMin, -220, char)
                        self.assertLessEqual(glyph.yMax, 800, char)
                    self.assertIn("GPOS", font)
                f = ImageFont.truetype(str(p), 100)
                im = Image.new("L", (1800, 170), 255)
                ImageDraw.Draw(im).text((20, 100), CONTROL, font=f, anchor="ls", fill=0)
                self.assertGreater(im.histogram()[0], 5000)
                rasters.append(im.tobytes())
            self.assertEqual(rasters[0], rasters[1])

    def test_closed_separate_rings_and_counter_winding(self):
        from outline_contract import outline_errors
        with tempfile.TemporaryDirectory() as tmp:
            result = build(SOURCE, Path(tmp))
            self.assertEqual(result.returncode, 0, result.stderr)
            with TTFont(Path(tmp) / (STEM + ".ttf")) as font:
                errors = [error for name in font.getGlyphOrder() for error in outline_errors(font, name)]
                self.assertEqual(errors, [])

    def test_outline_check_flags_overlapping_ink(self):
        import copy
        import shutil
        import xml.etree.ElementTree as ET

        from outline_contract import outline_errors

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            source = tmp / "broken.ufo"
            shutil.copytree(SOURCE, source)
            path = source / "glyphs/O_.glif"
            tree = ET.parse(path)
            outline = tree.getroot().find("outline")
            outline.append(copy.deepcopy(outline.find("contour")))
            tree.write(path, encoding="utf-8", xml_declaration=True)
            out = tmp / "out"
            result = build(source, out)
            self.assertEqual(result.returncode, 0, result.stderr)
            with TTFont(out / (STEM + ".ttf")) as font:
                self.assertTrue(any("crossing or touching contours" in error
                                    for error in outline_errors(font, "O")))

    def test_harfbuzz_optical_pairs(self):
        import shutil
        import subprocess
        import json

        hb = shutil.which("hb-shape")
        if not hb:
            self.skipTest("hb-shape unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = build(SOURCE, out)
            self.assertEqual(result.returncode, 0, result.stderr)

            def shape(pair, ext, enabled):
                p = subprocess.run([hb, str(out / (STEM+"."+ext)), pair,
                                    "--features=kern="+str(enabled), "--output-format=json"],
                                   check=True, text=True, capture_output=True)
                return json.loads(p.stdout)
            for ext in ("ttf", "woff2"):
                for pair, delta in (("Ya", -72), ("Yo", -72), ("Wa", -43), ("Py", -24)):
                    # Some hb builds lack WOFF2 support, but ours must shape the
                    # equivalent WOFF2 too when the engine supports that container.
                    if ext == "woff2":
                        # hb-shape's sfnt loader is not a WOFF2 decoder. Load and
                        # decode via FontTools, then shape the resulting sfnt.
                        with TTFont(out / (STEM+".woff2")) as compressed:
                            compressed.flavor = None
                            compressed.save(out / (STEM+".decoded.ttf"))
                        actual_ext = "decoded.ttf"
                    else:
                        actual_ext = ext
                    on, off = shape(pair, actual_ext, 1), shape(pair, actual_ext, 0)
                    self.assertEqual([g["g"] for g in on], [g["g"] for g in off])
                    self.assertEqual(sum(g["ax"] for g in on)-sum(g["ax"] for g in off), delta)
