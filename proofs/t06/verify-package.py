"""Verify packaging boundary against the trusted repository receipt."""
import argparse
import base64
import json
from pathlib import Path
import re
import stat
from zipfile import ZipFile
from io import BytesIO
from PIL import Image
from artifact_receipt import ROOT, CUTS, check_artifact, require, sha, trusted_receipt


def fonts(text):
    blobs=[]
    for mime,body in re.findall(r'data:([^;,]+);base64,([A-Za-z0-9+/=]+)',text):
        bits=base64.b64decode(body,validate=True)
        if mime.startswith('image/'):
            with Image.open(BytesIO(bits)) as im:
                im.verify()
        elif mime=='font/woff2':
            require(bits[:4]==b'wOF2', "Invalid embedded font magic")
            blobs.append(sha(bits))
        else:
            raise ValueError('Unexpected embedded MIME '+mime)
    return sorted(blobs)


def allowed_entries():
    """Canonical owner bundle layout; no optional undocumented entries."""
    names={"PyroSwift-Typefoundry.html","PyroSwift-Typefoundry.pdf","README.txt","SHA256SUMS",
           "Source/build.py","Source/requirements.txt"}
    names.update("Proof/"+name for name in ("README.md","study.md","receipt.json","native-check.txt","browser-check.jsonl"))
    names.update(f"Proof/Pages/{i:02d}.png" for i in range(1,11))
    for cut,sizes in (("fold",(24,32,48,96)),("field",(12,14,16,18))):
        names.update(f"Proof/Strips/{cut}-{size}px-{density}x-{polarity}.png"
                     for size in sizes for density in (1,2) for polarity in ("normal","reverse"))
    names.update("Proof/Comparison/"+n for n in ("comparison-1x.png","comparison-2x.png","kern-0.png","kern-1.png","measurements.json","display-control.png"))
    inf=ROOT/"design/inspiration"
    names.update("Proof/Inspiration/"+p.name for p in (inf/"plates").glob("*.jpg"))
    names.update("Proof/Inspiration/"+n for n in ("README.md","manifest.json","review-sheet.jpg"))
    for source,stem,_,_ in CUTS.values():
        names.update(f"Fonts/{stem}.{fmt}" for fmt in ("ttf","woff2"))
        directory=ROOT/"sources"/source
        names.update("Source/"+source+"/"+p.relative_to(directory).as_posix()
                     for p in directory.rglob("*") if p.is_file())
    return names


def verify(public, owner_zip):
    receipt=trusted_receipt()
    require(fonts(public.read_text())==[], 'Public HTML contains font bytes')
    with ZipFile(owner_zip) as z:
        names=z.namelist()
        require(len(names)==len(set(names)), "Duplicate ZIP member")
        require(set(names)==allowed_entries(), "Unexpected or missing ZIP path")
        require(all(stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)
                    for info in z.infolist()), "Nonregular ZIP member")
        require(z.testzip() is None, "ZIP CRC failure")

        manifest={}
        for line in z.read('SHA256SUMS').decode().splitlines():
            digest,name=line.split('  ',1)
            require(name not in manifest, "Duplicate manifest entry")
            manifest[name]=digest
        require(set(manifest)==set(names)-{'SHA256SUMS'}, "Manifest must cover every nonmanifest member")
        for name,digest in manifest.items():
            require(sha(z.read(name))==digest, "Manifest digest mismatch: "+name)
        require(json.loads(z.read('Proof/receipt.json'))==receipt, "ZIP receipt differs from trusted repository receipt")

        woffs=[]
        for cut,(source,stem,_,_) in CUTS.items():
            for fmt in ('ttf','woff2'):
                data=z.read(f"Fonts/{stem}.{fmt}")
                check_artifact(cut,fmt,data,receipt)
                if fmt=="woff2":
                    woffs.append(sha(data))
            prefix='Source/'+source+'/'
            members=sorted(n for n in names if n.startswith(prefix))
            digest=sha(b''.join(n[len(prefix):].encode()+b'\0'+bytes.fromhex(sha(z.read(n))) for n in members))
            require(digest==receipt['cuts'][cut]['ufo_sha256'], "UFO digest differs from trusted receipt: "+cut)
        require(fonts(z.read('PyroSwift-Typefoundry.html').decode())==sorted(woffs),
                "Private HTML does not embed exactly the two trusted WOFF2 exports")
        # Proof imagery must actually decode, not just carry a plausible extension.
        for name in names:
            if name.endswith((".png",".jpg")):
                with Image.open(BytesIO(z.read(name))) as image:
                    require(image.format==("PNG" if name.endswith(".png") else "JPEG"), "Unexpected proof image type: "+name)
                    image.verify()
        require(z.read("Proof/Comparison/display-control.png")==(ROOT/"proofs/t06/display-control.png").read_bytes(),
                "Owner display control differs from tracked comparison")
        require(z.read('PyroSwift-Typefoundry.pdf')==(ROOT/"proofs/t06/PyroSwift-Typefoundry.pdf").read_bytes(),
                "Owner PDF differs from tracked font-free proof")
        print('PASS: public no font payload; exact ZIP layout, CRC and SHA manifest; trusted receipt, parsed font metadata and cmap; private HTML exact 2 WOFF2; 4 exact reviewed fonts; 2 exact UFO digests; 32 strips and 10 pages.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('public',type=Path)
    ap.add_argument('owner_zip',type=Path)
    args=ap.parse_args()
    verify(args.public,args.owner_zip)
