"""Produce grayscale control proof from the built binary, at actual pixel sizes."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROWS = [
    ("96 px / H O n o rhythm", 96, "HO HOnonono"),
    ("104 px / counters, aperture, terminals", 104, "a e s g r t"),
    ("100 px / round, stem and diagonal color", 100, "P R S W Y y"),
    ("100 px / character distinction", 100, "I l 1 O 0"),
    ("84 px / word rhythm", 84, "Pyro. Stay on target."),
    ("60 px / punctuation and numerals", 60, "Year 1010; no. 1-0?"),
    ("32 px / specimen", 32, "Pyro. Stay on target. Year 1010; no."),
    ("24 px / specimen", 24, "Pyro. Stay on target. Year 1010; no."),
    ("16 px / specimen", 16, "Pyro. Stay on target. Year 1010; no."),
]


def render(font_path, out):
    image = Image.new("L", (1600, 1160), 255)
    draw = ImageDraw.Draw(image)
    label = ImageFont.load_default(size=19)
    draw.text((44, 22), "PYROSWIFT TYPEFOUNDRY / FOLD DISPLAY REGULAR / CONTROL 0.002", font=label, fill=0)
    draw.text((44, 48), "Actual TrueType outline proof / grayscale / 1:1 pixel sizes / basic raster layout (no GPOS)", font=label, fill=60)
    y = 90
    for title, size, copy in ROWS:
        draw.text((44, y), title, font=label, fill=90)
        baseline = y + 24 + size
        draw.line((44, baseline, 1556, baseline), fill=232)
        font = ImageFont.truetype(str(font_path), size, layout_engine=ImageFont.Layout.BASIC)
        draw.text((44, baseline), copy, font=font, anchor="ls", fill=0)
        y += size + 49
    image.save(out, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    render(args.font, args.out)
