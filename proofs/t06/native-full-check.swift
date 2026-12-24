// Process-local CoreText acceptance; no installation, font registry change or window.
import Foundation
import CoreText
import CoreGraphics
let argv = CommandLine.arguments
precondition(argv.count == 3, "usage: swift native-full-check.swift path/to/font.ttf PostScriptName")
let url=URL(fileURLWithPath: argv[1]) as CFURL
var err: Unmanaged<CFError>?
guard CTFontManagerRegisterFontsForURL(url, .process, &err) else {
    print("REGISTER_FAIL")
    exit(1)
}
let font = CTFontCreateWithName(argv[2] as CFString, 16, nil)
let name = CTFontCopyPostScriptName(font) as String
precondition(name == argv[2], "fallback font loaded")
let codes = Array(32...126) + [0xA0,0xA3,0xA5,0xB0,0xB7,0xD7,0xF7,0x2013,0x2014,0x2018,0x2019,0x201C,0x201D,0x2022,0x2026,0x20AC,0x2212,0x2192]
let chars = codes.map { UniChar($0) }
var glyphs=[CGGlyph](repeating:0,count:chars.count)
precondition(CTFontGetGlyphsForCharacters(font, chars, &glyphs, chars.count), "required cmap failed")
precondition(glyphs.allSatisfy { $0 != 0 }, "zero glyph")
let complete = String(utf16CodeUnits:chars,count:chars.count)
for text in ["PyroSwift Studio. Precision in motion.", "I l 1 O 0 | 0123456789 | £¥€ −42.0% • →", complete] {
 let attr = NSAttributedString(string:text,attributes:[NSAttributedString.Key(kCTFontAttributeName as String):font])
 let line=CTLineCreateWithAttributedString(attr)
 var ascent: CGFloat=0, descent: CGFloat=0, leading: CGFloat=0
 let width=CTLineGetTypographicBounds(line,&ascent,&descent,&leading)
 precondition(width > 0)
 let runs=CTLineGetGlyphRuns(line) as! [CTRun]
 for run in runs {
  let attributes=CTRunGetAttributes(run) as NSDictionary
  let runFont=attributes[kCTFontAttributeName as String] as! CTFont
  precondition(CTFontCopyPostScriptName(runFont) as String == name, "fallback run")
 }
 print("CoreText 16pt: \(text.utf16.count) UTF-16 units, \(runs.count) native run(s), width \(String(format:"%.3f",width)), ascent \(String(format:"%.3f",ascent)), descent \(String(format:"%.3f",descent))")
}
print("Process-local native registration and \(chars.count)/\(chars.count) required glyph mappings PASS: \(name)")
