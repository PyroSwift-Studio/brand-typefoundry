"""Contract tests through the build CLI and actual font artifacts."""
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET
import sys
import tempfile
import unittest

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sources/Fold-Tracer.ufo"
STEM = "PyroSwiftFoldTracer-Regular"


def build(source, out):
    return subprocess.run(
        [sys.executable, str(ROOT / "build.py"), str(source), "--out", str(out)],
        capture_output=True, text=True,
    )


class BuildTest(unittest.TestCase):
    def test_broken_visible_glyph_source_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "broken.ufo"
            shutil.copytree(SOURCE, source)
            path = source / "glyphs/H_.glif"
            tree = ET.parse(path)
            root = tree.getroot()
            root.remove(root.find("outline"))
            tree.write(path, encoding="utf-8", xml_declaration=True)
            result = build(source, Path(tmp) / "out")
            self.assertNotEqual(result.returncode, 0, "Empty visible glyph was accepted")
            self.assertIn("H: empty visible outline", result.stderr)
            self.assertFalse((Path(tmp) / "out").exists())

    def test_rebuilds_and_renders_equivalent_tracer(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for out in (a, b):
                result = build(SOURCE, out)
                self.assertEqual(result.returncode, 0, result.stderr)
            images = []
            for ext in ("ttf", "woff2"):
                first, second = a / (STEM + "." + ext), b / (STEM + "." + ext)
                self.assertEqual(first.read_bytes(), second.read_bytes())
                with TTFont(first) as font:
                    self.assertEqual(font["head"].created, 3850070400)
                    self.assertEqual(font["head"].modified, 3850070400)
                    self.assertEqual(font["glyf"]["H"].numberOfContours, 1)
                    self.assertEqual(font["glyf"]["O"].numberOfContours, 2)
                f = ImageFont.truetype(str(first), 100)
                self.assertAlmostEqual(f.getlength("HO OHO"), 392.0, places=1)
                image = Image.new("L", (450, 130), 255)
                ImageDraw.Draw(image).text((15, 10), "HO OHO", font=f, fill=0)
                # Interior counters remain blank and ink exists on both sides.
                self.assertEqual(image.getpixel((15 + 71 + 37, 10 + 45)), 255)
                self.assertGreater(image.histogram()[0], 1000)
                images.append(image.tobytes())
            self.assertEqual(images[0], images[1])

    def test_original_tracer_builds_both_loadable_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = build(SOURCE, out)
            self.assertEqual(result.returncode, 0, result.stderr)
            for ext in ("ttf", "woff2"):
                with TTFont(out / (STEM + "." + ext)) as font:
                    self.assertEqual(font.getBestCmap(), {32: "space", 72: "H", 79: "O"})
                    self.assertEqual(font["head"].unitsPerEm, 1000)
                    self.assertEqual(font["hmtx"].metrics, {
                        ".notdef": (600, 65), "space": (250, 0), "H": (710, 70), "O": (750, 55),
                    })
                    self.assertEqual(font["hhea"].ascent, 800)
                    self.assertEqual(font["hhea"].descent, -200)
                    self.assertEqual(font["name"].getDebugName(1), "PyroSwift Fold Tracer")
                    self.assertEqual(font["name"].getDebugName(2), "Regular")
                    self.assertEqual(font["name"].getDebugName(5), "Version 0.001")
                    self.assertIn("Experimental", font["name"].getDebugName(10))
                    self.assertIsNone(font["name"].getDebugName(13))


if __name__ == "__main__":
    unittest.main()
