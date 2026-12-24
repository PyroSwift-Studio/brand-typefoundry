# T03 — Fold Display control decision

**GO for extension, not adoption.** Fold is an upright, moderately extended
Regular cut whose calm shape is the identity: the complete O, broad vertical
H, flattened shoulder rhythm and selectively planar terminals. The original
coordinate construction is in the canonical [editable UFO](../../sources/Fold-Display.ufo).
Each GLIF is an independently drawn closed line/cubic contour. No existing
font or generated plate was imported, traced or vectorized. The [research
alternatives](../../design/inspiration/README.md) remain separate from font proof.

## Exact design control

UPM 1,000; baseline 0; cap 700; x-height 520; ascender 800; descender -220.
Round cap extrema -12/712, round lowercase -10/530. H verticals 94 and
horizontal 85; n verticals 91, o sides 93 and top/bottom 80. Use optical
compensation rather than identical nominal widths everywhere: rounded O
has a 96-unit lateral stroke and 88-unit top/bottom; W/Y diagonals are
balanced by apparent color rather than matching horizontal thickness.
Internal curves remain calm and open. The e has a 77-unit bar; a's
double-storey counter is broad; the single-storey g has a separate open
lower hook. The capital R leg joins the controlled bowl with a decisive
diagonal; the t starts its ascender terminal with a 26-unit rise across
91 units; the y heel has a restrained terminal plane of 14 units horizontally
over 79 vertically. These local gestures are not a global shear or stencil.
The first visual pass had excess trailing whitespace on a; reducing its
advance from 575 to 535 restores word rhythm without compressing the outline.
A crossbar I, hooked l, flagged/footed 1, dotted narrower 0 and calm wider
O separate common ambiguous characters. 0 and 1 have equal 650-unit advances.

| Glyph | advance | left | right |
| --- | ---: | ---: | ---: |
| H |720|70|70|
| O |770|52|52|
| n |590|62|63|
| o |610|43|43|
| a |535|45|57|
| e |590|43|42|
| s |520|36|44|
| g |610|43|52|
| r |395|62|40|
| t |385|27|34|
| P |660|70|35|
| R |690|70|40|
| S |660|38|49|
| W |1020|26|26|
| Y |690|22|22|
| y |565|23|26|
| 0 |650|55|55|
| 1 |650|137|118|
| I |365|48|48|
| l |275|72|37|
| space |260|0|260|

These are actual binary hmtx/bounds values, not letterform hypotheses.

## Actual proof

![Fold control strip](control.png)

FreeType 2.13.3 + Pillow 11.3.0 grayscale actual pixels, basic layout (no
GPOS). The label and baseline guides are not part of the font. The row
copy deliberately uses only the current cmap. Inspected at the original
size: counters are open, H/O/n/o has even visual texture; a/e/s/g readable,
cap S has a more substantial lower bowl, and the zero dot remains visible
in the 24/32px row. The 16px row is an exploratory raster, not a display
recommendation or small-text certification. Initial missing-glyph box in
a scratch sketch was removed by using covered copy; unsupported
characters still need a production-approved fallback.

GPOS testing uses HarfBuzz CLI 15.2.0, not Pillow's unavailable RAQM engine:

![Kern on](kern-on.png)
![Kern off](kern-off.png)

Observed advances at 1,000 units:
Ya 618+535 vs 690+535; Yo 618+610 vs 690+610;
Wa 977+535 vs 1020+535; Py 636+565 vs 660+565. The negative kern values
remove the natural diagonal/round and bowl/diagonal whitespace rather than
altering contours. The control feature also includes Ye, Wo, Pa, Ry, oy,
Sy, rt. Further pairs await their glyphs (e.g. AV, VA, To, Ty, Sw, ft).

Reproduce with the pinned environment:

```sh
python build.py sources/Fold-Display.ufo --out build/control
python -m unittest discover -s tests -v
python proofs/t03/render.py build/control/PyroSwiftFoldDisplay-Regular.ttf build/control/control.png
hb-view build/control/PyroSwiftFoldDisplay-Regular.ttf 'Ya Ya Yo Yo Wa Wa Py Py' --font-size=80 --features=kern=1 --output-file=build/control/kern-on.png
hb-view build/control/PyroSwiftFoldDisplay-Regular.ttf 'Ya Ya Yo Yo Wa Wa Py Py' --font-size=80 --features=kern=0 --output-file=build/control/kern-off.png
```

Apple Silicon, CPython 3.9.6, fontTools 4.60.2, Brotli 1.1.0, Pillow 11.3.0.
Independent builds byte-identical; fontTools opens both; FreeType raster
equivalent of both formats; HarfBuzz shapes TTF and SFNT decoded from WOFF2
(not direct HarfBuzz WOFF2 loading). Actual OS/2 weight 400, fsSelection
0x40 (Regular), fsType 4 (preview/print embedding flag, **not** a license
grant), version 0.002. Artifact SHA-256:

| Format | SHA-256 |
| --- | --- |
| TTF | e5fdd4784a6f03ab102119843361006f26772e7c7c141ae465efbc07502a0ca9 |
| WOFF2 | c4b83a14c9e1a2195b91d62975ffa806b9564d5326c6231c7be5f89661d9bcb9 |

Sampled quadratic boundary check (16 parameter steps per curve) verifies
no contour crossings/touches, no repeated vertices and alternating nested
winding; duplicate contour negative fixture proves the test detects an
overlapping ring. This is a sampling guard, not exact analytic
intersection certification. Existing build rejection for empty visible
glyph also passes. No browser, CoreText, reader study or press proof here.

## Extension handoff and limits

Fold Display's existing GLIFs are authoritative, not the earlier tracer.
Extend the same UFO by creating standalone closed contours in GLIF format
2, update `glyphs/contents.plist` and `lib.plist` public.glyphOrder, assign
Unicode once per codepoint, preserve .notdef first, use clockwise outer
ink and opposite counter winding at each nesting level, and add kerning
only where the visual pair warrants it. Keep exact current controls unless
a documented optical refinement requires a change. Use existing build.py;
the test's outline contract can be reused for the complete repertoire.
Do not fabricate unsupported ASCII or extra symbols; T04 must extend to
the specified 95+18 and verify all ten figures at advance 650.

Field Text is a separate optical cut. Quiet Systems/Aperture provide
the structural hypothesis: x-height 550–570, independently narrower
glyph widths where sensible, fuller open apertures and calm terminals,
double-storey g instead of Fold's single-storey g, independently designed
ambiguous-character distinctions, a real 12–18px comparison against the
approved Inter. Never take Fold contour transforms as its source.
Production text remains Inter; current studio typography unchanged.
