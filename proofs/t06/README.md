# T06 — Working specimen and integrated proof

**GO for experimental owner review; NO-GO for production replacement or Field adoption.** Fold is the title-signature candidate, not a proven recognition winner. Field's unhinted 12px 1x raster can appear lighter and the lower g loop/currency crossbars dense; 14–18px has credible rhythm but does not establish reader superiority. The present Space Grotesk / Inter / JetBrains Mono and brand v2.1 remain unchanged.

## Review portfolio

- [Single-page offline HTML](index.html): actual captured proof pixels, headings, descriptions, exact comparison downloads, nominal advance table, magnified crop and full normal/reverse repertoire strips. No embedded font bytes. The HTML text surrounding the proof plates is selectable; proof glyphs are baked pixels.
- [Ten-page printable PDF](PyroSwift-Typefoundry.pdf): original monochrome editorial sequence at 1500 × 2121 pixels/180 dpi (A4-like aspect), flattened raster pages; no installable font resources. It is not a tagged or press-certified PDF. Use HTML descriptions and source when nonvisual access is required.
- [Cover](pages/01.png), [structure](pages/02.png), [character map](pages/03.png), [spacing](pages/04.png), [Field control](pages/05.png), [editorial](pages/06.png), [tooling](pages/07.png), [world](pages/08.png), [inspiration](pages/09.png), [decision](pages/10.png).
- [Field 1x original](../t05/comparison-1x.png) and [2x original](../t05/comparison-2x.png): both original captured comparator PNGs, not a distributed reference font. The PDF's comparator is only a preview at print scale; the HTML downloads preserve the exact pixel files. The magnifier is separately labeled (nearest-neighbor crop of 1x, not a 2x density measurement).
- [Full source/artifact receipt](receipt.json), [blank five-reader protocol](study.md), [browser receipt](browser-check.jsonl), [native receipt](native-check.txt). Prior source/build details, contour limits and measurements remain in [Fold T04](../t04/README.md) and [Field T05](../t05/README.md).

The three logo-off role specimens are fictional editorial, build monitor and world-release compositions. Their numeric and state labels are illustrative, not benchmark results. Six generated monochrome research plates are separately identified as non-font concept material, not the outlines or measured typographic evidence (see [inspiration research](../../design/inspiration/README.md)). Fold's local R/y/t gesture and calm round counters carry a recognition hypothesis without invoking the brand mark, color, or a generated letter. No actual reader has been tested, and no direct Space Grotesk recognition control has been measured yet.

## Reproduce

Use the repository's pinned Python environment, Apple Silicon or another compatible host. Only actual final TTFs render the plates. The generation rejects a mismatching final TTF or WOFF2 rather than silently drawing a different cut. The source revision in receipt.json is the existing **font-source stack** commit 1cd55e9f68ad80071ba5cb3b01cf36dee1ea47e4, not the later portfolio commit; source digests identify the two UFO trees independently.

~~~sh
python build.py sources/Fold-Display.ufo --out build/final/fold
python build.py sources/Field-Text.ufo --out build/final/field
python -m unittest discover -s tests -v
python proofs/t06/portfolio.py build/final build/portfolio --source-revision 1cd55e9f68ad80071ba5cb3b01cf36dee1ea47e4
swift proofs/t06/native-full-check.swift build/final/fold/PyroSwiftFoldDisplay-Regular.ttf PyroSwiftFoldDisplay-Regular
swift proofs/t06/native-full-check.swift build/final/field/PyroSwiftFieldText-Regular.ttf PyroSwiftFieldText-Regular
~~~

For an owner-authorized local review only (never commit or publicly distribute the result):

~~~sh
python proofs/t06/portfolio.py build/final build/private-portfolio --source-revision 1cd55e9f68ad80071ba5cb3b01cf36dee1ea47e4 --private
node proofs/t06/browser-check.mjs /path/to/chrome build/portfolio/index.html build/private-portfolio/index.html
~~~

The private single-page HTML embeds only the two experimental WOFF2 exports, provides a live size ladder, and uses the exact same captured pages; the reference Inter is captured pixels only. Both HTML lanes are self-contained and enforce a restrictive data-only image/font CSP. All 32 independent exact-pixel strips (Fold 24/32/48/96; Field 12/14/16/18, each 1x, 2x, normal and reverse) are built without resampling and embedded as original-download images. PDF is baked from the same ten PNG plates; neither PDF includes font programs. The private HTML and four actual font files are not included in this repository. Never infer a commercial license from the OS/2 fsType flag. The owner bundle verification command is python proofs/t06/verify-package.py proofs/t06/index.html /path/to/owner-review.zip; it validates the public/owner payload boundary and complete ZIP manifest.

## Observed evidence and limitations

- Python 3.9.6, FontTools 4.60.2, Brotli 1.1.0, Pillow 11.3.0 / FreeType 2.13.3, HarfBuzz CLI 15.2.0; final exact artifact hashes matched the two prior receipts. All 15 existing repository tests passed (full repertoire, deterministic per-format builds, metrics and outlines, raster equivalence, real HarfBuzz shaping and negative fixtures). Contour intersection test samples curves, not an analytic certification. Basic FreeType pages do not apply GPOS; the separate on/off raster pair is HarfBuzz at identical image scale.
- macOS CoreText process-local registration of the two exact TTFs: each 113/113 required glyphs mapped, all three strings formed one real native run, no fallback. Registration changes no installed fonts; WOFF2 is tested directly by Chromium rather than CoreText.
- Chrome 159.0.8154.113 on macOS, Node 22.23.2, disposable offline headless profile: public had zero FontFaces, owner-private had two loaded FontFaces and distinct measured canvas widths with all 113 required characters. Both galleries expanded at 375/1280 viewport with no horizontal overflow, 45 images complete, no HTTP(S) requests. The public FontFaceSet.check() result is not proof of a loaded face; face count is zero and widths match the fallback.
- PyMuPDF 1.26.5 reopened ten PDF pages and rendered each for visual inspection. Zero font resources, one baked image per page. Generated plate text checks cmap and page bounds; manually inspected final pages, including full character and receipt rows. Image previews on the HTML scale to viewport; downloads preserve exact source pixels. HTML has structural landmarks, alt text and visible descriptions; formal accessibility/screen-reader audit remains pending.
- Not measured: real-reader task/recognition outcomes, cross-platform shaping beyond the available engines, actual physical-device or press output, screen-reader behavior, broad Latin/CJK, font naming and trademark clearance, commercial/public rights, and third-party font audit-suite certification. Unsupported glyphs require an approved external fallback. TTF/WOFF2 local artifacts remain experimental, not an approved production install or public release.
