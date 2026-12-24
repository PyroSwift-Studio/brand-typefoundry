"""Render Fold's actual export at 1:1 nominal pixel sizes; no fallback."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROWS = [
    ("Uppercase", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ("Lowercase", "abcdefghijklmnopqrstuvwxyz"),
    ("Figures and distinctions", "0123456789  Il1 O0"),
    ("ASCII punctuation", "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"),
    ("Extra characters", "\u00a0£¥°·×÷–—‘’“”•…€−→"),
]
COPY = ["PyroSwift. Build what moves.",
        "Voyage: a world beyond the horizon.",
        "Version 0.003 — 1,204.56 × 32",
        "Il1 O0  0123456789  £¥€  →"]
def render(path, out):
    with TTFont(path) as font:
        covered = font.getBestCmap()
    for _, line in ROWS:
        assert all(ord(c) in covered for c in line)
    for line in COPY:
        assert all(ord(c) in covered for c in line)
    title = ImageFont.truetype(str(path), 20, layout_engine=ImageFont.Layout.BASIC)
    im = Image.new("L", (2100, 1110), 255)
    d = ImageDraw.Draw(im)
    d.text((40, 30), "FOLD DISPLAY / ALL PRINTABLE GLYPHS / 96px", font=title, fill=0)
    y = 190
    for label, line in ROWS:
        f = ImageFont.truetype(str(path), 96, layout_engine=ImageFont.Layout.BASIC)
        d.text((40, y-115), label, font=title, fill=60)
        d.line((40,y,2060,y), fill=230)
        d.text((40, y), line, font=f, fill=0, anchor="ls")
        # A sufficiently tall row for descenders, no cropping.
        assert d.textbbox((40,y),line,font=f,anchor="ls")[2] < 2100
        y += 180
    d.text((40, y-15), "Space: | |   NBSP: |\u00a0|", font=title, fill=0)
    im.save(out / "repertoire.png")
    for reverse in (False, True):
        bg, ink = (0,255) if reverse else (255,0)
        im = Image.new("L", (2100, 1600), bg)
        d = ImageDraw.Draw(im)
        y=40
        d.text((40,y), "FOLD DISPLAY / BASIC FREETYPE LAYOUT (NO GPOS)",font=title,fill=ink)
        y+=60
        for size in (24,32,48,96):
            f = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.BASIC)
            d.text((40,y),f"{size}px",font=title,fill=ink)
            y+=35
            for line in COPY:
                d.text((40,y),line,font=f,fill=ink,anchor="lt")
                box=d.textbbox((40,y),line,font=f,anchor="lt")
                assert box[2]<2100
                y+=size+7
            y+=35
        im.crop((0,0,2100,y+15)).save(out / ("reverse.png" if reverse else "specimen.png"))
        compact = Image.new("L",(1300,610),bg)
        d = ImageDraw.Draw(compact)
        y=25
        for size in (24,32):
            f = ImageFont.truetype(str(path),size,layout_engine=ImageFont.Layout.BASIC)
            d.text((30,y),f"{size}px / complete repertoire",font=title,fill=ink)
            y+=35
            for _,line in ROWS:
                d.text((30,y),line,font=f,fill=ink,anchor="lt")
                y+=size+14
            d.text((30,y),"& @ {j} * [q]  + − × ÷",font=f,fill=ink,anchor="lt")
            y+=size+15
        compact.crop((0,0,1300,y)).save(out/("small-reverse.png" if reverse else "small.png"))
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    render(args.font,args.out)
