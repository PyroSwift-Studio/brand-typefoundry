"""Verify packaging boundary and embedded experimental bytes without network access."""
import argparse
import base64
import hashlib
from pathlib import Path
import re
from zipfile import ZipFile
from io import BytesIO
from PIL import Image

def sha(b): return hashlib.sha256(b).hexdigest()
def urls(text): return re.findall(r'data:([^;,]+);base64,([A-Za-z0-9+/=]+)',text)
def fonts(text):
    blobs=[]
    for mime,body in urls(text):
        bits=base64.b64decode(body,validate=True)
        if mime.startswith('image/'):
            with Image.open(BytesIO(bits)) as im:
                im.verify()
        elif mime=='font/woff2':
            assert bits[:4]==b'wOF2'
            blobs.append(sha(bits))
        else:
            raise AssertionError('Unexpected embedded MIME '+mime)
    return sorted(blobs)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('public',type=Path)
    ap.add_argument('owner_zip',type=Path)
    args=ap.parse_args()
    assert fonts(args.public.read_text())==[], 'Public HTML contains font bytes'
    with ZipFile(args.owner_zip) as z:
        assert z.testzip() is None
        names=z.namelist()
        assert len(names)==len(set(names))
        binaries=[name for name in names if name.endswith(('.ttf','.woff2','.otf','.woff'))]
        assert len(binaries)==4 and all(name.startswith('Fonts/PyroSwift') for name in binaries)
        woffs=sorted(sha(z.read(n)) for n in binaries if n.endswith('.woff2'))
        assert fonts(z.read('PyroSwift-Typefoundry.html').decode())==woffs
        assert len([n for n in names if n.startswith('Proof/Strips/') and n.endswith('.png')])==32
        assert len([n for n in names if n.startswith('Proof/Pages/') and n.endswith('.png')])==10
        for line in z.read('SHA256SUMS').decode().splitlines():
            h,name=line.split('  ',1)
            assert sha(z.read(name))==h,name
        assert set(n for n in names if not n.endswith('/'))=={line.split('  ',1)[1] for line in z.read('SHA256SUMS').decode().splitlines()}|{'SHA256SUMS'}
        import json
        receipt=json.loads(z.read('Proof/receipt.json'))
        assert sorted(sha(z.read(n)) for n in binaries)==sorted(c[fmt]['sha256'] for c in receipt['cuts'].values() for fmt in ('ttf','woff2'))
        for cut,source in [('fold','Fold-Display.ufo'),('field','Field-Text.ufo')]:
            prefix='Source/'+source+'/'
            members=sorted(n for n in names if n.startswith(prefix) and not n.endswith('/'))
            digest=sha(b''.join(n[len(prefix):].encode()+b'\0'+bytes.fromhex(sha(z.read(n))) for n in members))
            assert digest==receipt['cuts'][cut]['ufo_sha256'],cut
        print('PASS: public no font payload; ZIP CRC and SHA manifest; private HTML exact 2 WOFF2; 4 exact reviewed fonts; 2 exact UFO digests; 32 strips and 10 pages.')
