"""Identical-copy Fold versus existing display baseline, raster output only."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from artifact_receipt import check_artifact, require, sha, trusted_receipt

BASELINE_SHA = "5ede28c4425f3fe4830c8f4754b39e9a87a93d0c3baa5e0a9924532aaa8a98bd"
COPY = ("Precision in motion.", "I l 1   O 0   R y t   AV")


def render(fold, reference, out):
    check_artifact("fold","ttf",fold.read_bytes(),trusted_receipt())
    require(sha(reference.read_bytes())==BASELINE_SHA,"Expected pinned Space Grotesk static Regular")
    with TTFont(reference) as font:
        require(font["name"].getDebugName(2)=="Regular" and font["OS/2"].usWeightClass==400
                and font["head"].unitsPerEm==1000,"Wrong Space Grotesk metadata")
    width=2200
    im=Image.new("RGB",(width,1000),"#f8f7f3")
    d=ImageDraw.Draw(im)
    def f(path,size):
        return ImageFont.truetype(str(path),size,layout_engine=ImageFont.Layout.BASIC)
    label=f(fold,30)
    def txt(x,y,s):
        d.text((x,y),s,font=label,fill="#595a55",anchor="lt")
    txt(48,38,"DISPLAY CONTROL / IDENTICAL COPY / BASIC FREETYPE / NO GPOS")
    txt(48,104,"FOLD DISPLAY 0.003 / ORIGINAL")
    txt(1120,104,"SPACE GROTESK 2.000 / CURRENT BASELINE")
    for size,y in ((24,194),(48,375),(96,610)):
        txt(48,y,f"{size} px / 1x / REGULAR 400 / 1000 UPM")
        d.line((48,y+44,width-48,y+44),fill="#cecdc5",width=2)
        for path,x in ((fold,48),(reference,1120)):
            face=f(path,size)
            for i,s in enumerate(COPY):
                require(face.getlength(s)<1032,"Identical line exceeds column")
                d.text((x,y+64+i*(size+24)),s,font=face,fill="#171817",anchor="lt")
    txt(48,948,"CONTROL ONLY / NO READER CLAIM / REFERENCE FONT IS NOT DISTRIBUTED")
    im.save(out,optimize=True)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("fold",type=Path)
    a.add_argument("reference",type=Path)
    a.add_argument("out",type=Path)
    args=a.parse_args()
    render(args.fold,args.reference,args.out)
