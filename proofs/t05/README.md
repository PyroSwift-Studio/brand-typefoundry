# T05 — Field Text optical cut

**GO for experimental artifact review; NO-GO for production adoption.**
The approved studio text font remains Inter. The independently drawn
[Field Text UFO](../../sources/Field-Text.ufo) is a static Regular candidate
for technical labels, publishing and numeric interfaces. Its source is 114
editable standalone GLIFs (.notdef plus 113 distinct mapped glyphs: 95
printable ASCII and 18 specified extras; space and NBSP intentionally blank).
It is not a mechanically resized or transformed Fold and does not borrow
outlines from another font or a generated sketch. Quiet Systems and Aperture
informed its strategy but not its vector geometry.

## Optical decisions

UPM 1,000, cap 700, x-height 560, baseline 0, ascent 800, descent -240;
round overshoot 10. Field dispenses with the display cut's selective facets
and uses flatter weight contrast and quieter, open terminals. H stem 88 and
crossbar 80, O side 90 and top/bottom 80, n stem 87, o sides 89 and top/bottom
79. The e bar is 77 units, with a clear lower-right opening; a is
double-storey with a broad counter and the g is double-storey with a
distinct lower loop and ear. The deeper descenders (g -234, y -230)
require the -240 metric rather than Fold's -220. No hinting program was
added: low-DPI results are evidence for this raster engine, not guarantees.

| Glyph | Advance | LSB | RSB |
|---|---:|---:|---:|
| H | 685 | 75 | 75 |
| O | 730 | 40 | 40 |
| n | 575 | 70 | 70 |
| o | 570 | 38 | 38 |
| a | 600 | 55 | 55 |
| e | 565 | 40 | 43 |
| s | 520 | 40 | 35 |
| g | 580 | 29 | 35 |
| r | 365 | 70 | 24 |
| t | 370 | 24 | 30 |
| P | 612 | 75 | 43 |
| R | 635 | 75 | 32 |
| S | 620 | 43 | 49 |
| W | 930 | 20 | 20 |
| Y | 640 | 20 | 20 |
| y | 540 | 19 | 19 |
| 0 | 590 | 53 | 53 |
| 1 | 590 | 110 | 96 |
| I | 330 | 44 | 44 |
| l | 276 | 73 | 36 |
| space/NBSP | 250 | 0 | 250 |

These are the actual hmtx and glyph bounds. The narrower caps and broader
lowercase a relative to Fold, independent open e and double-storey g,
non-faceted t and curved y, narrower tabular figures (590), hooked l, barred
I and distinct flagged/footed 1 are intentional design choices. The dotted
0 is 484 units wide in ink versus O's 650; the center dot was enlarged
from radius 53 to 63 units after the first small raster review. All ten
digits have equal advances by default, with no numeral kerning.

## Actual rendered review

[Repertoire proof](repertoire.png) is a 65px raster of the original font.
[1× comparison](comparison-1x.png) (1020 × 1263) and
[2× comparison](comparison-2x.png) (2040 × 2526) render both fonts from
actual TrueType files with Pillow 11.3.0 / FreeType 2.13.3. Equal 400
Regular nominal weights, identical copy and manually fixed line breaks,
equal 465px allotted line lengths, common 22px leading and fixed numeric
column positions. Render at 12/14/16/18 physical pixels for 1× and
24/28/32/36 for 2×; images are not resampled. Compare the 2× at equivalent
nominal physical size, not as twice-enlarged typography. FreeType BASIC
layout has no GPOS (RAQM unavailable); HarfBuzz shapes the actual font in
the separate contract below. The comparator is not Inter's alternate
optical variable cut, nor a claim about its whole family. Only rendered
specimen pixels are in these proofs.

Baseline: [Inter v4.1 official release](https://github.com/rsms/inter/releases/tag/v4.1),
static Inter-Regular.ttf, internal Version 4.001;git-9221beed3. Archive
SHA-256 `9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e`;
TTF SHA-256 `40d692fce188e4471e2b3cba937be967878f631ad3ebbbdcd587687c7ebe0c82`.
The comparator file was kept in a private local temporary directory and is
not included, embedded or used in the construction. It is loaded only by
the rendering script; this requires the reader to provide their own exact
local comparator.

Actual basic-layout advances, in nominal px (Field / Inter) for the two
long comparable lines:

| px | Build completed... 1× | Paragraph first line 1× | Build completed... 2× | Paragraph first line 2× |
|---:|---:|---:|---:|---:|
| 12 | 280 / 276 | 285 / 291 | 273.5 / 285 | 286 / 294 |
| 14 | 323 / 326 | 344 / 340 | 319 / 330 | 332.5 / 343.5 |
| 16 | 354 / 380 | 376 / 391 | 357.5 / 378 | 369 / 392.5 |
| 18 | 420 / 423 | 438 / 447 | 410.5 / 424 | 426.5 / 440.5 |

[Measurement JSON](measurements.json) records all seven line lengths by
size and density including currencies, punctuation and ambiguous-character
row. Basic raster per-glyph rounding explains why density-normalized
advances differ between 1× and 2×; don't infer a general packing ratio.

Manual visual review, not recruited readers or a timed legibility test:
Field's rhythm is credible at 14–18px; the higher x-height and open e/c
create generous lowercase texture. At 12px the text is visible, sometimes
lighter/less even than Inter in 1×; the lower g loop becomes compact.
The enlarged center dot is visible, but subdued, at 12px 1× and clear
at 2×. The I/l/1 and O/0 distinctions are more explicit with Field in this
particular default-character sample. The table aligns with its tabular
figures, and currencies remain separate and distinguishable in the
rendered row; the crossbars in ¥ and € are dense at 12px. These are visual
observations under specific conditions, not evidence of superior or
non-inferior reader performance. Inter remains recommended. Further
optical review should vary spacing/line leading, small-size hinting and
longer reading, and use a counterbalanced real-reader protocol.

## Verified artifact interface

Apple Silicon, CPython 3.9.6, FontTools 4.60.2, Brotli 1.1.0, Pillow
11.3.0, FreeType 2.13.3, HarfBuzz CLI 15.2.0. Reopened TTF and WOFF2
from two independent builds are byte-identical per format, have identical
cmap/hmtx and actual grayscale raster at four sizes; all mapped glyphs
have valid advances, nonnegative sidebearings and in-metric bounds, and
both pass the sampled quadratic contour crossing, nesting and winding
contract. Duplicate Unicode negative fixture fails at build and produces
no output; the prior empty-outline and duplicated-ring negative tests
also pass. Five ambiguous characters produce distinct actual rasters
at all eight tested physical sizes (distinct pixels are not reader
recognition). OS/2 weight 400, fsSelection 64, fsType 4 (preview/print
embedding flag, **not** a license), version 0.001. Actual HarfBuzz GPOS
advance deltas kern-on vs off: AV/VA -58, To -52, Ty -44, Wa -33,
Yo -67, Py -25, Sw/ft -14 units. The same tests verify both TTF and SFNT
decoded from WOFF2 (not direct HarfBuzz WOFF2 loading). All digits shape
at 590 units; an unsupported character resolves to .notdef. Native
CoreText/browser/physical-device/press/reader checks remain pending.

Exact build SHA-256:

| Format | SHA-256 |
|---|---|
| TTF | 92b79d83793dfbf9a078b69b4caa6bec9490eeda1cafabd679f0623198021f0e |
| WOFF2 | daf50f2acdb80a68352bcb9c489c438a27886cb837987535d25b5e1f289188ac |

Reproduce in the pinned project environment (no system font installation):

```sh
python build.py sources/Field-Text.ufo --out build/field
python -m unittest discover -s tests -p test_field.py -v
python proofs/t05/render.py build/field/PyroSwiftFieldText-Regular.ttf /path/to/Inter-Regular.ttf build/field/proof
```

No font binary, public distribution permission, licensing grant or
production identity change is part of this experiment.
