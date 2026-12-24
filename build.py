"""Compile an original UFO into a static TrueType and WOFF2 pair."""
import argparse
from pathlib import Path
from types import SimpleNamespace

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.pointPen import PointToSegmentPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ufoLib import UFOReader

# A fixed TrueType timestamp (2026-01-01 UTC), never wall-clock time.
TIMESTAMP = 3850070400


def build(source, out):
    with UFOReader(source) as ufo:
        info = SimpleNamespace()
        ufo.readInfo(info)
        glyphs = ufo.getGlyphSet()
        order = ufo.readLib()["public.glyphOrder"]
        if not order or order[0] != ".notdef" or len(order) != len(set(order)) or set(order) != set(glyphs.keys()):
            raise ValueError("public.glyphOrder must list every glyph once, starting with .notdef")
        cmap, outlines, metrics = {}, {}, {}
        for name in order:
            data = SimpleNamespace()
            pen = TTGlyphPen(None)
            glyphs.readGlyph(name, data, PointToSegmentPen(Cu2QuPen(pen, 1.0)))
            glyph = pen.glyph()
            glyph.recalcBounds(None)
            codes = getattr(data, "unicodes", [])
            if glyph.numberOfContours == 0 and not (codes and set(codes) <= {0x20, 0xA0}):
                raise ValueError(f"{name}: empty visible outline")
            if data.width <= 0 or data.width != int(data.width):
                raise ValueError(f"{name}: positive integer advance required")
            for code in codes:
                if code in cmap:
                    raise ValueError(f"Duplicate Unicode U+{code:04X}")
                cmap[code] = name
            outlines[name] = glyph
            metrics[name] = (int(data.width), getattr(glyph, "xMin", 0))
        fb = FontBuilder(info.unitsPerEm, isTTF=True)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(outlines)
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=info.ascender, descent=info.descender)
        version = f"{info.versionMajor}.{info.versionMinor:03d}"
        fb.setupNameTable({
            "familyName": info.familyName,
            "styleName": info.styleName,
            "fullName": f"{info.familyName} {info.styleName}",
            "psName": info.postscriptFontName,
            "uniqueFontIdentifier": f"{info.postscriptFontName};{version};Experimental",
            "version": f"Version {version}",
            "manufacturer": "PyroSwift Studio",
            "description": "Experimental original glyph outlines; local design review only. No distribution or commercial license asserted.",
        })
        fb.setupOS2(sTypoAscender=info.ascender, sTypoDescender=info.descender,
                    usWinAscent=info.ascender, usWinDescent=-info.descender,
                    sTypoLineGap=0, fsSelection=0x40, sCapHeight=info.capHeight, sxHeight=info.xHeight)
        fb.setupPost(keepGlyphNames=True)
        features = ufo.readFeatures()
        if features.strip():
            addOpenTypeFeaturesFromString(fb.font, features)
        fb.font["head"].created = TIMESTAMP
        fb.font["head"].modified = TIMESTAMP
        fb.font["head"].fontRevision = float(version)
        fb.font.recalcTimestamp = False
        out.mkdir(parents=True, exist_ok=True)
        stem = info.postscriptFontName
        fb.save(out / f"{stem}.ttf")
        fb.font.flavor = "woff2"
        fb.save(out / f"{stem}.woff2")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    build(args.source, args.out)
