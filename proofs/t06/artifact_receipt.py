"""The trusted repository receipt is the authority for this frozen experiment."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECEIPT = Path(__file__).with_name("receipt.json")
SOURCE_REVISION = "1cd55e9f68ad80071ba5cb3b01cf36dee1ea47e4"
CUTS = {
    "fold": ("Fold-Display.ufo", "PyroSwiftFoldDisplay-Regular", "PyroSwift Fold Display", "0.003"),
    "field": ("Field-Text.ufo", "PyroSwiftFieldText-Regular", "PyroSwift Field Text", "0.001"),
}
CODES = set(range(32, 127)) | {0xA0,0xA3,0xA5,0xB0,0xB7,0xD7,0xF7,0x2013,0x2014,0x2018,0x2019,0x201C,0x201D,0x2022,0x2026,0x20AC,0x2212,0x2192}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_hash(path):
    return sha(b''.join(p.relative_to(path).as_posix().encode()+b'\0'+bytes.fromhex(sha(p.read_bytes()))
                        for p in sorted(path.rglob('*')) if p.is_file()))


def trusted_receipt():
    receipt = json.loads(RECEIPT.read_text())
    require(receipt["source_revision"] == SOURCE_REVISION, "Trusted receipt must identify the frozen font-source revision")
    require(set(receipt["cuts"]) == set(CUTS), "Trusted receipt must identify both canonical cuts")
    return receipt


def check_source(cut, path, receipt):
    require(source_hash(path) == receipt["cuts"][cut]["ufo_sha256"],
            f"Source digest does not match the trusted receipt: {cut}")


def check_artifact(cut, fmt, data, receipt):
    """Check the reviewed bytes before parsing the actual font structure."""
    from fontTools.ttLib import TTFont
    from io import BytesIO

    expected = receipt["cuts"][cut][fmt]
    require(len(data) == expected["bytes"] and sha(data) == expected["sha256"],
            f"Artifact does not match trusted receipt: {cut}/{fmt}")
    stem, family, version = CUTS[cut][1:]
    require(data[:4] == (b"\0\1\0\0" if fmt == "ttf" else b"wOF2"), f"Unexpected font magic: {cut}/{fmt}")
    with TTFont(BytesIO(data)) as font:
        require(font.flavor == (None if fmt == "ttf" else "woff2") and font.sfntVersion == "\x00\x01\x00\x00", f"Unexpected font format: {cut}/{fmt}")
        require(set(font.getBestCmap()) == CODES and len(font.getGlyphOrder()) == 114, f"Unexpected glyph repertoire: {cut}/{fmt}")
        require(font["name"].getDebugName(1) == family and font["name"].getDebugName(2) == "Regular" and
                font["name"].getDebugName(5) == "Version " + version and font["name"].getDebugName(6) == stem,
                f"Unexpected font identity: {cut}/{fmt}")
        require(font["head"].unitsPerEm == 1000 and font["OS/2"].usWeightClass == 400,
                f"Unexpected Regular metadata: {cut}/{fmt}")
