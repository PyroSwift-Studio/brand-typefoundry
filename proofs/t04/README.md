# T04 — Fold Display Regular 0.003

**Complete specified repertoire; experimental review only.** This is the
same optical cut as the 0.002 [control](../t03/README.md). All 30 existing
control GLIFs are preserved byte for byte. The old control receipt describes
historical 0.002 binaries; these hashes describe 0.003.

## Original design

The [UFO](../../sources/Fold-Display.ufo) contains 114 glyphs:
113 uniquely mapped characters (95 printable ASCII plus 18 specified extras)
and .notdef. Both spaces have a 260-unit advance; only those two glyphs
are intentionally empty. All decimal figures are 650 units wide by default,
without requiring a feature. There is no claim of broad Latin-script
language coverage.

Cap height 700, x-height 520, baseline 0, ascent 800, descent -220, UPM
1,000. The control H/n stem rhythm continues into E, B, D, h, m; the O/o
counterforms govern the round D, Q, C and lowercase bowl family. The C and
G have open diagonal apertures, Q has a continuous tail, f an open shoulder,
M and W maintain a wide silhouette. Descenders are explicitly drawn at -205
(p/q) and -207 (j). Figures have regular color and uniform advance, with
a wide open 4, flagged and footed 1, and dotted narrower 0. I retains
crossbars; l retains its hook. Mathematical operators use an optically
middle placement distinct from text-period height. Brackets, braces and
parentheses extend above and below the lowercase line.

Each added glyph was authored from original explicit line/cubic paths,
including standalone opposite-wound counters, not from any raster,
existing font, or font generator's letterforms; the final editable GLIFs
are canonical. The first 96px repertoire render exposed a too-thin
ampersand tail; the final outline widens its diagonal terminal and
rebalances the lower counter. The left quote was refined from a slash-like
shape into a distinct block with a diagonal lead-in.

## Actual visual proof

- [Full repertoire at 96px](repertoire.png), including both space types.
- [24/32px complete repertoire](small.png) and [reverse](small-reverse.png),
  including a separate ampersand, at-sign, braces, asterisk, bracket and arithmetic row.
- [24/32/48/96px editorial, title and numeric copy](specimen.png)
  and [reverse](reverse.png).
- [GPOS on at 96px](kern-1.png) and [GPOS off at 96px](kern-0.png).

The grayscale FreeType rasters use basic layout without GPOS. They show
the actual binary with same-font labels and baseline guides, not fallback
glyphs or AI lettering. Every visible character is in the exact cmap. In
the inspected final strips, rounded bowls and verticals maintain relatively
even texture, S and B retain lower-bowl weight and 0's dot remains visible
at 24px; q and j remain legible inside bracketed copy. Full repertoire
sampling includes distinct math operators in both polarities. The 24px
curly quotation marks are compact and the pound's foot comparatively
narrow; these remain candidate refinements if the later common-copy review
warrants them, not claims of certified reading performance.

HarfBuzz actual sum of advances with and without kern (TTF and SFNT
decoded from WOFF2) gives these exact deltas at 1,000 UPM:

| Pair | On minus off |
|---|---:|
| AV | -75 |
| VA | -75 |
| To | -70 |
| Ty | -57 |
| Wa | -43 |
| Yo | -72 |
| Py | -24 |
| Sw | -12 |
| ft | +8 |

The diagonal triangles of AV/VA, T's overhanging bar and round/diagonal
pairs benefit from reductions. Sw has a modest adjustment; ft instead
opens slightly to maintain separation of two closely positioned crossbars.
No digit kerning changes the equal-advance figures. The representative
raster confirms real placement changes.

## Build and evidence

Apple Silicon, CPython 3.9.6, FontTools 4.60.2, Brotli 1.1.0, Pillow
11.3.0 with FreeType 2.13.3 (RAQM unavailable), HarfBuzz 15.2.0.

    python build.py sources/Fold-Display.ufo --out build/fold
    python -m unittest discover -s tests -v
    python proofs/t04/render.py build/fold/PyroSwiftFoldDisplay-Regular.ttf build/fold
    for i in 0 1; do
      hb-view build/fold/PyroSwiftFoldDisplay-Regular.ttf 'AV VA To Ty Wa Yo Py Sw ft' --font-size=96 --features=kern=$i --output-file=build/fold/kern-$i.png
    done

All 11 tests passed at the completion checkpoint. Tests read actual
binaries, check exact unique repertoire and no unexpected empty glyphs,
hmtx and bounds, names/version, em/height/Regular metadata, and identical
individual FreeType glyph masks across formats at 24/32/48/96px.
The sampled quadratic contour checker verifies crossings/touches and
nested winding with 16 parameter subdivisions; its duplicate-contour
negative fixture is preserved. This is not an analytic proof of all
Bezier intersections. The duplicate-Unicode negative fixture rejects a
bad source before output creation; existing empty-visible negative
fixture and control tests remain intact. No font installed in the system
is used. HarfBuzz verifies actual feature enabled vs disabled and the
equivalent decoded WOFF2 SFNT; the CLI does not directly decode WOFF2.

Independent output directories are byte-identical. Reopened artifact
hashes:

| Format | Bytes | SHA-256 |
|---|---:|---|
| TTF | 10208 | 1882f8d769e0cdf33503752556d0826ed8a99a254e7ef617bb5e70734a36b2a9 |
| WOFF2 | 5108 | e5a3f54beb5b932e1f2e4808c2d764016a2f94fef37c30025c54dd841dfc0e64 |

Authoritative UFO digest:
ea7eda8d8e59e42a254d1d7a2f7cbfa97f171139a41bb7a0c4d063b56739057b.
It is SHA-256 of the concatenation, in lexicographical relative-path
order, of UTF-8 relative path + NUL + raw 32-byte SHA-256 file digest for
each regular file in the UFO. No font binaries are committed.

The OS/2 Regular flag is 0x40, weight 400, fsType 4 (preview/print embedding
bit, not a license grant). Browser, full CoreText repertoire, other
operating systems, physical device, print, and human-reader lanes are
pending. No adoption decision, production replacement, legal clearance,
commercial or redistribution license is asserted. Unsupported characters
require an external approved fallback.
