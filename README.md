# PyroSwift Typefoundry — experimental

An independent type design experiment. Fold Tracer proves the pipeline with
four original glyphs. Fold Display 0.003 now covers the specified printable ASCII and 18 extra
codepoints (not a production release). See the [historical control
decision](proofs/t03/README.md) and [complete Fold proof](proofs/t04/README.md). Field Text 0.001 is an independently drawn companion for local review, not an Inter replacement. See the [Field comparison](proofs/t05/README.md) and [integrated specimen portfolio](proofs/t06/README.md).

## Build and verify

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py sources/Fold-Tracer.ufo --out build/tracer
.venv/bin/python build.py sources/Fold-Display.ufo --out build/fold
.venv/bin/python build.py sources/Field-Text.ufo --out build/field
.venv/bin/python -m unittest discover -s tests -v
```

The pinned environment was tested with CPython 3.9.6 on Apple Silicon.
Use any compatible Python environment isolated to this project; no global
install is necessary. Test and build require Brotli for WOFF2 and Pillow
for actual FreeType proof. Build outputs are ignored; do not distribute them
without owner authorization. See [tracer receipt](proofs/t01/README.md).

## Source and interface

`build.py <source.ufo> --out <directory>` builds `postscriptFontName.ttf`
and `postscriptFontName.woff2`. Each cut supplies a UFO 3 directory:
`fontinfo.plist` defines family/style/PostScript name/version, UPM,
ascender/descender/cap height/x-height; `lib.plist` defines
`public.glyphOrder` (complete, unique, .notdef first); each GLIF defines
original outlines, advance, Unicode mappings. Optional `features.fea`
compiles with FontTools. Use closed, non-overlapping standalone contours
(lines, quadratic or cubic curves); composite/component glyphs are not
supported by this minimal builder. Cubic conversion tolerance is one unit.
Baseline is y=0. Tracer metrics: UPM 1,000, cap 700, x-height 520 (reference,
no lowercase yet), ascent 800, descent -200, round cap overshoot 12 units.
Later optical cuts carry their own metrics, outlines and feature pairs.

This is an experimental local design review; the names and outlines are
working originals (no third-party font or AI raster tracing). No public
redistribution, commercial-use license, or trademark clearance is asserted.
Unsupported codepoints require a fallback font outside this experiment.
Do not install as the studio's production typeface. Current Space Grotesk,
Inter, JetBrains Mono and v2.1 brand identity are unchanged.
