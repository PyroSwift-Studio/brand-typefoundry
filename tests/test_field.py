"""Field Text artifact contract, through CLI, SFNT readers and actual shaping."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from test_build import ROOT, build
from outline_contract import outline_errors

SOURCE = ROOT / "sources/Field-Text.ufo"
STEM = "PyroSwiftFieldText-Regular"
CODES = set(range(32, 127)) | {0xA0,0xA3,0xA5,0xB0,0xB7,0xD7,0xF7,0x2013,0x2014,0x2018,0x2019,0x201C,0x201D,0x2022,0x2026,0x20AC,0x2212,0x2192}

class FieldTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.out = Path(cls.temp.name)
        for sub in ("a", "b"):
            result = build(SOURCE, cls.out/sub)
            if result.returncode:
                raise AssertionError(result.stderr)

    def test_exact_repertoire_and_reproducible_formats(self):
        images = []
        for ext in ("ttf","woff2"):
            path = self.out/"a"/(STEM+"."+ext)
            self.assertEqual(path.read_bytes(), (self.out/"b"/path.name).read_bytes())
            with TTFont(path) as font:
                cmap = font.getBestCmap()
                self.assertEqual(set(cmap), CODES)
                self.assertEqual(len(font.getGlyphOrder()), 114)
                self.assertEqual(font.getGlyphOrder()[0], ".notdef")
                self.assertEqual(font["head"].unitsPerEm, 1000)
                self.assertEqual(font["OS/2"].sCapHeight, 700)
                self.assertEqual(font["OS/2"].sxHeight, 560)
                self.assertEqual(font["OS/2"].usWeightClass, 400)
                self.assertEqual(font["hhea"].ascent, 800)
                self.assertEqual(font["hhea"].descent, -240)
                self.assertEqual(font["name"].getDebugName(1), "PyroSwift Field Text")
                self.assertEqual(font["name"].getDebugName(2), "Regular")
                self.assertEqual(font["name"].getDebugName(5), "Version 0.001")
                self.assertIn("Experimental",font["name"].getDebugName(10))
                self.assertIsNone(font["name"].getDebugName(13))
                self.assertEqual({font["hmtx"][cmap[ord(c)]][0] for c in "0123456789"}, {590})
                for code, name in cmap.items():
                    g=font["glyf"][name]
                    width, left=font["hmtx"][name]
                    self.assertGreater(width, 0)
                    if code in (32,160):
                        self.assertEqual(g.numberOfContours,0)
                        self.assertEqual(width,250)
                        continue
                    self.assertGreater(g.numberOfContours,0,chr(code))
                    self.assertGreaterEqual(left,0,chr(code))
                    self.assertGreaterEqual(width-g.xMax,0,chr(code))
                    self.assertGreaterEqual(g.yMin,-240,chr(code))
                    self.assertLessEqual(g.yMax,800,chr(code))
                self.assertEqual([e for n in font.getGlyphOrder() for e in outline_errors(font,n)],[])
            im=Image.new("L",(1200,180),255)
            for i,size in enumerate((12,14,16,18)):
                f=ImageFont.truetype(str(path),size)
                ImageDraw.Draw(im).text((5,25+i*40),"I l 1 O 0  g a e  Build completed. 1234567890",font=f,fill=0)
            images.append(im.tobytes())
        self.assertEqual(*images)

    def test_real_harfbuzz_shaping(self):
        hb = shutil.which("hb-shape")
        if not hb:
            self.skipTest("hb-shape unavailable")
        base = self.out/"a"
        compressed = TTFont(base/(STEM+".woff2"))
        compressed.flavor = None
        compressed.save(base/"decoded.ttf")
        compressed.close()
        for path in (base/(STEM+".ttf"),base/"decoded.ttf"):
            def shape(text, kern):
                result=subprocess.run([hb,str(path),text,"--features=kern="+str(kern),
                                       "--output-format=json"],check=True,capture_output=True,text=True)
                return json.loads(result.stdout)
            for pair,delta in (("AV",-58),("VA",-58),("To",-52),("Ty",-44),("Wa",-33),
                               ("Yo",-67),("Py",-25),("Sw",-14),("ft",-14)):
                on,off=shape(pair,1),shape(pair,0)
                self.assertEqual([x["g"] for x in on],[x["g"] for x in off])
                self.assertEqual(sum(x["ax"] for x in on)-sum(x["ax"] for x in off),delta)
            self.assertEqual([x["ax"] for x in shape("0123456789",1)],[590]*10)
            self.assertEqual(len({x["g"] for x in shape("Il1O0",1)}),5)
            self.assertEqual(shape("漢",1)[0]["g"],".notdef")

    def test_reject_duplicate_codepoint(self):
        import xml.etree.ElementTree as ET
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"broken.ufo"
            shutil.copytree(SOURCE,src)
            file=src/"glyphs/zero.glif"
            tree=ET.parse(file)
            tree.getroot().find("unicode").set("hex","0031")
            tree.write(file,encoding="utf-8",xml_declaration=True)
            output=Path(tmp)/"out"
            result=build(src,output)
            self.assertNotEqual(result.returncode,0)
            self.assertIn("Duplicate Unicode U+0031",result.stderr)
            self.assertFalse(output.exists())

    def test_compressed_metrics_match_and_ambiguous_rasters_differ(self):
        base=self.out/"a"
        with TTFont(base/(STEM+".ttf")) as t, TTFont(base/(STEM+".woff2")) as w:
            self.assertEqual(t["hmtx"].metrics,w["hmtx"].metrics)
            self.assertEqual(t.getBestCmap(),w.getBestCmap())
        for size in (12,14,16,18,24,28,32,36):
            f=ImageFont.truetype(str(base/(STEM+".ttf")),size)
            samples=[]
            for c in "Il1O0":
                m=Image.new("L",(size*2,size*2),255)
                ImageDraw.Draw(m).text((2,size),c,font=f,fill=0,anchor="ls")
                samples.append(m.tobytes())
            self.assertEqual(len(set(samples)),5,size)
