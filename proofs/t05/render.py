"""Actual grayscale FreeType 1x/2x comparisons; no embedded fonts or resampling."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

SIZES = (12, 14, 16, 18)
LABELS = ("Build completed. / 12 modules compiled in 0.84 s.",
          "Review changes before publishing.",
          "I l 1   O 0   Il1 O0   1001   0.84",
          "£12.50   ¥280   €15.00   −0.25   30°   4 × 8")
PARAGRAPH = ("The deployment is ready to review. Open the report",
             "to see what changed, check the remaining tasks,",
             "and confirm the result before publishing.")
TABLE = (("Module", "Count", "Time"), ("Render", "0012", "0.84 s"),
         ("Graphics", "0087", "1.06 s"), ("Storage", "0101", "9.50 s"))

def render(field, inter, out, scale):
    W,H=1020,1263
    img=Image.new("L",(W*scale,H*scale),255)
    draw=ImageDraw.Draw(img)
    def caption(x,y,s,size=12):
        f=ImageFont.truetype(str(field),size*scale)
        draw.text((x*scale,y*scale),s,font=f,fill=70,anchor="ls")
    caption(22,28,f"FIELD TEXT / INTER v4.1 — REGULAR / {scale}x DEVICE RASTER",20)
    caption(22,51,"Equal nominal pixels; fixed line breaks and column positions. FreeType basic layout, no GPOS.")
    caption(22,77,"FIELD",14);caption(522,77,"INTER",14)
    data={}
    for i,size in enumerate(SIZES):
        top=105+i*284
        caption(22,top,f"{size} px nominal / {size*scale} physical px")
        draw.line((22*scale,(top+7)*scale,998*scale,(top+7)*scale),fill=195,width=scale)
        leading=22
        for name,path,x in (("Field",field,22),("Inter",inter,522)):
            font=ImageFont.truetype(str(path),size*scale,layout_engine=ImageFont.Layout.BASIC)
            def line(txt,y,dx=0):
                draw.text(((x+dx)*scale,y*scale),txt,font=font,fill=0,anchor="ls")
                return round(font.getlength(txt)/scale,2)
            lengths=[line(s,top+28+j*leading) for j,s in enumerate(LABELS)]
            lengths += [line(s,top+125+j*leading) for j,s in enumerate(PARAGRAPH)]
            for j,row in enumerate(TABLE):
                for off,s in zip((0,185,295),row):
                    line(s,top+196+j*leading,off)
            if max(lengths)>465:
                raise ValueError(f"line exceeds equal allotted width: {name} {size}: {lengths}")
            data[f"{name}/{size}"]=lengths
    img.save(out/f"comparison-{scale}x.png")
    return data

def repertoire(field,out):
    img=Image.new("L",(1350,790),255)
    d=ImageDraw.Draw(img)
    title=ImageFont.truetype(str(field),24)
    f=ImageFont.truetype(str(field),65)
    d.text((25,34),"FIELD TEXT REGULAR / ORIGINAL OUTLINE REPERTOIRE",font=title,fill=0)
    rows=["ABCDEFGHIJKLMNOPQRSTUVWXYZ","abcdefghijklmnopqrstuvwxyz","0123456789  I l 1 O 0",
          "! \" # $ % & ' ( ) * + , - . /",": ; < = > ? @ [ \\ ] ^ _ ` { | } ~",
          "£ ¥ ° · × ÷ – — ‘ ’ “ ” • … € − →","Build completed.  /  12 modules."]
    for i,s in enumerate(rows):
        if f.getlength(s)>1300:
            raise ValueError(s)
        d.text((25,140+i*93),s,font=f,fill=0,anchor="ls")
    img.save(out/"repertoire.png")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("field",type=Path)
    ap.add_argument("inter",type=Path)
    ap.add_argument("out",type=Path)
    a=ap.parse_args()
    if hashlib.sha256(a.inter.read_bytes()).hexdigest()!="40d692fce188e4471e2b3cba937be967878f631ad3ebbbdcd587687c7ebe0c82":
        raise ValueError("Expected original Inter v4.1 static Regular file")
    a.out.mkdir(parents=True,exist_ok=True)
    data={str(s):render(a.field,a.inter,a.out,s) for s in (1,2)}
    repertoire(a.field,a.out)
    (a.out/"measurements.json").write_text(json.dumps({"engine":features.version("freetype2"),"line_advances_css_px":data},indent=2)+"\n")

if __name__=="__main__":
    main()
