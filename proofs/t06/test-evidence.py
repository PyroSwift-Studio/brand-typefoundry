"""Reproduce the package adversarial controls against the actual owner bundle."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
from artifact_receipt import ROOT, check_source, sha, trusted_receipt

HERE=Path(__file__).resolve().parent


def rewrite(path, members):
    members=dict(members)
    members['SHA256SUMS']=''.join(sha(data)+'  '+name+'\n'
                                 for name,data in sorted(members.items()) if name!='SHA256SUMS').encode()
    with ZipFile(path,'w',ZIP_DEFLATED) as archive:
        for name,data in members.items():
            archive.writestr(name,data)


def run(public, archive):
    return subprocess.run([sys.executable,'-O',str(HERE/'verify-package.py'),str(public),str(archive)],
                          capture_output=True,text=True)


def expect_failure(result, reason):
    if result.returncode == 0 or reason not in result.stderr:
        raise RuntimeError("Expected rejection: "+reason+"\n"+result.stdout+result.stderr)
    print("PASS rejected: "+reason)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('public',type=Path)
    ap.add_argument('owner_zip',type=Path)
    ap.add_argument('build',type=Path)
    args=ap.parse_args()
    with ZipFile(args.owner_zip) as archive:
        original={n:archive.read(n) for n in archive.namelist()}
    result=run(args.public,args.owner_zip)
    if result.returncode:
        raise RuntimeError(result.stderr)
    print("PASS actual owner bundle with optimizations enabled")
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        attacked=temp/'attacked.zip'
        # Exact attack: corrupt a TTF, replace its embedded receipt hash AND byte
        # count, then re-sign every manifest entry. This formerly passed.
        forged=dict(original)
        fake=b'not a TTF'
        forged["Fonts/PyroSwiftFoldDisplay-Regular.ttf"]=fake
        receipt=json.loads(forged["Proof/receipt.json"])
        receipt["cuts"]["fold"]["ttf"]={"sha256":sha(fake),"bytes":len(fake)}
        forged["Proof/receipt.json"]=json.dumps(receipt).encode()
        rewrite(attacked,forged)
        expect_failure(run(args.public,attacked),"ZIP receipt differs from trusted repository receipt")
        # The same fake against the unmodified internal receipt must also fail,
        # independently of the valid, re-signed manifest.
        forged["Proof/receipt.json"]=original["Proof/receipt.json"]
        rewrite(attacked,forged)
        expect_failure(run(args.public,attacked),"Artifact does not match trusted receipt")
        for extra in ("../outside.txt","Fonts/Undocumented.bin"):
            rewrite(attacked,{**original,extra:b'not authorized'})
            expect_failure(run(args.public,attacked),"Unexpected or missing ZIP path")
        incomplete=dict(original); del incomplete["Proof/Pages/01.png"]
        rewrite(attacked,incomplete)
        expect_failure(run(args.public,attacked),"Unexpected or missing ZIP path")
        rewrite(attacked,original)
        with ZipFile(attacked,'a') as archive:
            archive.writestr("Proof/receipt.json",original["Proof/receipt.json"])
        expect_failure(run(args.public,attacked),"Duplicate ZIP member")
        # Prove the source label and source content checks fail before rendering.
        bad_out=temp/'bad-out'
        command=[sys.executable,str(HERE/'portfolio.py'),str(args.build),str(bad_out),"--source-revision","0"*40]
        expect_failure(subprocess.run(command,capture_output=True,text=True),"Source revision must match")
        if bad_out.exists(): raise RuntimeError("Untrusted label wrote output")
        copied=temp/'Fold-Display.ufo'
        shutil.copytree(ROOT/"sources"/copied.name,copied)
        check_source("fold",copied,trusted_receipt())
        (copied/"fontinfo.plist").write_bytes((copied/"fontinfo.plist").read_bytes()+b'\n')
        try:
            check_source("fold",copied,trusted_receipt())
        except ValueError as error:
            if "Source digest does not match" not in str(error): raise
            print("PASS rejected: altered source content with the frozen label")
        else:
            raise RuntimeError("Changed source was accepted")
