# T01 — tracer proof

The PNG is actual Pillow 11.3.0 / FreeType 2.13.3 raster output from the
generated TTF at 180px and 64px; no externally sourced glyphs. The source
was drawn from an original coordinate construction: a controlled H terminal,
calm O counter with overshoot, a whitespace advance and simple .notdef box.
These are technical tracer glyphs rather than an approved visual direction.

![Actual FreeType tracer render](tracer-freetype.png)

Mac arm64, CPython 3.9.6, FontTools 4.60.2, Brotli 1.1.0. Two independent builds
matched byte-for-byte:

| Format | SHA-256 |
| --- | --- |
| TTF | 6036110af4e67efc41f81a3572264c6256c20c981a8e2c58b39c2c033e17d138 |
| WOFF2 | ab426a79e24b7e191fe67ff53ceb5775fb2a856ffae28ae774beb0398e058d5c |

Both binaries reopened with FontTools and rendered with Pillow/FreeType.
HarfBuzz CLI 15.2.0 shaped TTF `HO OHO`:
`[H=0+710|O=1+750|space=2+250|O=3+750|H=4+710|O=5+750]`.
Direct HarfBuzz CLI loading of WOFF2 failed; FreeType rendered WOFF2 directly.
Pillow's optional HarfBuzz feature is unavailable in the pinned wheel.
No native CoreText, Font Bakery, browser, print or other-device certification;
no kerning or complete repertoire exists at this tracer stage.

These hashes record the original T01 builder. T03 explicitly sets the OS/2
Regular bit for every cut; after that metadata-only change the tracer TTF
is `da57a0d9b3feefa1484f83683c9265a7686f7950dbd92f9a51e45257a382c5c3`
and WOFF2 is `6eb29f5734ec0009e521d26ef9a7a7708f98340a7a572cfc54c8dd6d57cf4761`.
The tracer outline source and raster are unchanged.
