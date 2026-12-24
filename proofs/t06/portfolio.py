"""Build accessible offline specimen and raster-only proof PDF from exact final fonts."""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
INK = "#171817"
PAPER = "#f8f7f3"
GRAY = "#595a55"
RULE = "#cecdc5"
W, H = 1500, 2121
M = 106
EXTRA = "\u00a0£¥°·×÷–—‘’“”•…€−→"
ASCII = ''.join(chr(i) for i in range(32, 127))
NAMES = ["PyroSwiftFoldDisplay-Regular", "PyroSwiftFieldText-Regular"]
EXPECTED = [
    ["1882f8d769e0cdf33503752556d0826ed8a99a254e7ef617bb5e70734a36b2a9","e5a3f54beb5b932e1f2e4808c2d764016a2f94fef37c30025c54dd841dfc0e64"],
    ["92b79d83793dfbf9a078b69b4caa6bec9490eeda1cafabd679f0623198021f0e","daf50f2acdb80a68352bcb9c489c438a27886cb837987535d25b5e1f289188ac"],
]
TITLES = [
    ("Precision in motion.", "The two experimental cuts. Display identity and quiet technical clarity."),
    ("Structural rhythm", "An actual Fold H and O with metric rules; independent optical values for both cuts."),
    ("Every character", "Complete printable ASCII and eighteen extras for both cuts, including space boundaries."),
    ("Spacing is structure", "Representative kerning pairs and equal-advance decimal figures."),
    ("Text under pressure", "Actual fixed-copy Inter 4.1 and Field comparison at 12, 14, 16 and 18 pixels."),
    ("Editorial / 01", "Original logo-off editorial composition, title in Fold and body in Field."),
    ("Tooling / 02", "Fictional neutral build dashboard, using Fold title and Field labels and figures."),
    ("World / 03", "Fictional monochrome interactive-world release composition, with restrained color context."),
    ("Direction archive", "Six non-font inspiration concepts with selection notes; not final glyph evidence."),
    ("Evidence and decision", "Source and artifact receipts, limitations, and a blank five-reader protocol."),
]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def source_hash(path):
    return hashlib.sha256(b''.join(str(p.relative_to(path)).encode()+b'\0'+bytes.fromhex(sha(p))
        for p in sorted(path.rglob('*')) if p.is_file())).hexdigest()

def data(p, mime):
    return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()

class Portfolio:
    def __init__(self, fonts, dst):
        self.fonts = fonts
        self.dst = dst
        self.dst.mkdir(parents=True,exist_ok=True)
        self.pages = []
        self.cache = {}
        self.metrics = [TTFont(f) for f in fonts]
    def font(self, cut, size):
        k=(cut,size)
        if k not in self.cache:
            self.cache[k]=ImageFont.truetype(str(self.fonts[cut]),size,layout_engine=ImageFont.Layout.BASIC)
        return self.cache[k]
    def at(self, x, y, s, size=37, cut=1, color=INK):
        # Actual source-driven glyphs only. Reject fallback and accidental undefined characters.
        assert all(ord(c) in self.metrics[cut].getBestCmap() for c in s), repr(s)
        f=self.font(cut,size)
        bb=f.getbbox(s,anchor="lt")
        assert x+bb[0]>=0 and y+bb[1]>=0 and x+bb[2]<=W-M+3 and y+bb[3]<=H-10, (s,x,y,bb)
        self.d.text((x,y),s,font=f,fill=color,anchor="lt")
    def paragraph(self,x,y,text,size=37,width=1150,cut=1,color=INK,leading=None):
        lines=[]; line=''
        for word in text.split(' '):
            candidate=(line+' '+word).strip()
            if self.font(cut,size).getlength(candidate)>width and line:
                lines.append(line); line=word
            else: line=candidate
        lines.append(line)
        for line in lines:
            self.at(x,y,line,size,cut,color); y+=leading or int(size*1.45)
        return y
    def rule(self,y,x=M,end=W-M,color=RULE):
        self.d.line((x,y,end,y),fill=color,width=2)
    def page(self,i):
        self.img=Image.new("RGB",(W,H),PAPER); self.d=ImageDraw.Draw(self.img)
        self.at(M,75,"PYROSWIFT TYPEFOUNDRY  /  EXPERIMENTAL",28)
        self.at(W-220,75,f"{i:02d} / 10",28)
        self.rule(133)
        self.rule(H-140)
        self.at(M,H-100,"WORKING SPECIMEN  /  NOT A RELEASE",27,color=GRAY)
    def save(self,i):
        file=self.dst/f"{i:02d}.png"
        self.img.save(file,optimize=True)
        self.pages.append(file)
    def heading(self,s):
        self.at(M,200,s,95,0)
    def label(self,x,y,s):
        self.at(x,y,s,30,1,GRAY)
    def paste(self,p,box):
        im=Image.open(p).convert("RGB"); im.thumbnail((box[2],box[3]),Image.Resampling.LANCZOS)
        self.img.paste(im,(box[0],box[1]))
    def render(self,receipt):
        self.page(1)
        self.label(M,220,"01    THE WORKING PAIR")
        self.at(M,380,"Precision",230,0)
        self.at(M,680,"in motion.",230,0)
        self.rule(1040)
        self.label(M,1110,"FOLD DISPLAY / 0.003")
        self.label(806,1110,"FIELD TEXT / 0.001")
        self.at(M,1200,"Aa Ryo",135,0)
        self.at(806,1200,"Aa Ryo",135,1)
        self.paragraph(M,1420,"A signature for headlines. Calm counters, selected planar terminals and a broad rhythm.",42,555)
        self.paragraph(806,1420,"A separate reading experiment. Higher x-height, open apertures and quiet joins.",42,555)
        self.rule(1740)
        self.paragraph(M,1820,"Original editable contours. Two Regular cuts. No production identity change. Field is not an Inter replacement.",40)
        self.save(1)

        self.page(2); self.heading("Structural rhythm.")
        self.label(M,355,"FOLD / ACTUAL EXPORTED H AND O, 540 PX")
        baseline=950; size=540
        for s,y in [("CAP 700",baseline-int(.7*size)),("X-HEIGHT 520",baseline-int(.52*size)),("BASELINE 0",baseline)]:
            self.d.line((M,y,W-M,y),fill=RULE,width=2)
            self.at(1080,y-34,s,27,1,GRAY)
        self.d.text((M+30,baseline),"HO",font=self.font(0,size),anchor="ls",fill=INK)
        self.label(M,1010,"FOLD DISPLAY / ACTUAL BINARY")
        self.at(M,1080,"n o   a e   R y t",125,0)
        self.label(M,1290,"FIELD TEXT / ACTUAL BINARY")
        self.at(M,1360,"n o   a e   R y t",125,1)
        self.rule(1550)
        self.label(720,1565,"FOLD / FIELD")
        for i,(label,value) in enumerate([("UNITS / EM","1000 / 1000"),("CAP / X-HEIGHT","700 / 520     700 / 560"),("ASCENT / DESCENT","800 / -220    800 / -240"),("H STEM / O SIDE","94 / 96     88 / 90")]):
            self.label(M,1630+i*60,label); self.at(720,1630+i*60,value,36)
        self.paragraph(M,1850,"Fold preserves a complete O and selective R, y and t gestures. Field has independently drawn contours and calmer terminals.",31)
        self.save(2)

        self.page(3); self.heading("Every character.")
        for k,top in enumerate((350,1110)):
            self.label(M,top,("FOLD DISPLAY" if k==0 else "FIELD TEXT")+" / 113 MAPPED CODEPOINTS")
            for j,txt in enumerate([ASCII[1:17],ASCII[17:34],ASCII[34:51],ASCII[51:68],ASCII[68:85],ASCII[85:],EXTRA[1:]]):
                self.at(M,top+62+j*84,txt,72,k)
            self.d.rectangle((M,top+665,W-M,top+742),fill=INK)
            self.at(M+32,top+678,"I l 1   O 0   g q y   £ ¥ €   × ÷ −",48,k,"white")
        self.label(M,1880,"SPACE + NBSP ARE INTENTIONALLY BLANK. ASCII 32-126 + 18 EXTRAS.")
        self.label(M,1925,"OTHER CODEPOINTS, INCLUDING CJK, REQUIRE EXTERNAL APPROVED FALLBACK.")
        self.save(3)

        self.page(4); self.heading("Spacing is structure.")
        self.label(M,355,"HARFBUZZ / 1000 UPM / KERN OFF VS ON")
        for j,ref in enumerate(("kern-0.png","kern-1.png")):
            self.label(M,430+j*220,("OFF" if j==0 else "ON"))
            img=Image.open(ROOT/"proofs/t04"/ref).convert("RGB")
            # Preserve the same scale for both original HarfBuzz rasters.
            img=img.resize((round(img.width*.9),round(img.height*.9)),Image.Resampling.LANCZOS)
            self.img.paste(img,(M,475+j*220))
        self.rule(940)
        self.label(M,1000,"ACTUAL DELTAS IN FONT UNITS / FOLD | FIELD")
        pairs=["AV","VA","To","Ty","Wa","Yo","Py","Sw","ft"]
        for j,(pair,f,v) in enumerate(zip(pairs,[-75,-75,-70,-57,-43,-72,-24,-12,8],[-58,-58,-52,-44,-33,-67,-25,-14,-14])):
            x=M+(j%3)*436; y=1080+(j//3)*110
            self.at(x,y,pair,65,0); self.at(x+135,y+18,f"{f:+d} / {v:+d}",36)
        self.rule(1460)
        self.label(M,1515,"TABULAR DECIMALS / FOLD 650 / FIELD 590")
        for i,s in enumerate(("0123456789","9876543210")): self.at(M,1585+i*105,s,85,0)
        self.at(925,1585,"£ 420.00",55); self.at(925,1685,"£ 007.42",55)
        self.paragraph(M,1800,"The slightly positive Fold ft kern preserves room between crossbars. Basic FreeType pages do not apply GPOS; the on/off proof above is HarfBuzz.",35)
        self.save(4)

        self.page(5); self.heading("Text under pressure.")
        self.label(M,350,"CONTROL / SAME COPY, REGULAR WEIGHT, LINE WIDTH AND LEADING")
        self.paste(ROOT/"proofs/t05/comparison-1x.png",(M,425,1288,1270))
        self.paragraph(M,1745,"Field is unhinted; the official static Inter 4.1 Regular baseline is hinted. This page previews the 1x raster at print scale. Exact 1x and 2x originals are supplied separately without resampling.",32)
        self.paragraph(M,1915,"No reading-performance winner; Inter remains the approved text face.",34)
        self.save(5)

        self.page(6); self.heading("Editorial / 01")
        self.label(M,355,"LOGO-OFF / A FICTIONAL PUBLICATION")
        self.d.rectangle((M,455,W-M,1835),fill="#ffffff")
        x=M+85
        self.at(x,540,"NOTES ON FORM",32)
        self.d.line((x,610,W-M-85,610),fill=INK,width=3)
        self.at(x,685,"Form follows",120,0)
        self.at(x,855,"motion.",170,0)
        self.at(x,1120,"DESIGN NOTE  /  ISSUE 04",32)
        self.paragraph(x,1250,"A shape can carry an idea without announcing itself. The work is in the balance: the space between strokes, the rhythm of a line and the deliberate turn of a terminal.",48,1060)
        self.paragraph(x,1570,"An exercise in quiet geometry, observed through text.",37,1000,color=GRAY)
        self.label(M,1900,"FOLD TITLE / FIELD BODY / NO LOGO, NO COLOR ACCENT")
        self.save(6)

        self.page(7); self.heading("Tooling / 02")
        self.label(M,355,"LOGO-OFF / FICTIONAL BUILD MONITOR")
        self.d.rectangle((M,455,W-M,1835),fill="white",outline=RULE,width=2)
        x=M+60
        self.at(x,530,"Build monitor",95,0)
        self.at(x,690,"Checkpoint 04",35)
        self.at(1030,690,"Complete",35)
        self.d.line((x,780,W-M-60,780),fill=INK,width=3)
        self.label(x,850,"TASK"); self.label(995,850,"DURATION")
        for j,(name,val) in enumerate([("Source validation","00:01.24"),("Outline check","00:03.16"),("Font build","00:02.08"),("Proof render","00:06.72")]):
            y=944+j*125
            self.at(x,y,name,42); self.at(990,y,val,39)
            self.d.line((x,y+75,W-M-60,y+75),fill=RULE,width=2)
        self.at(x,1510,"I l 1  /  O 0  /  −04.2%",60)
        self.at(x,1655,"VIEW RECEIPT  →",36)
        self.label(M,1900,"ILLUSTRATIVE VALUES, NOT BENCHMARK RESULTS. FIELD IS A CANDIDATE.")
        self.save(7)

        self.page(8); self.heading("World / 03")
        self.label(M,350,"LOGO-OFF / FICTIONAL WORLD RELEASE")
        self.d.rectangle((M,450,W-M,1780),fill=INK)
        x=M+78
        self.at(x,520,"A WORLD UPDATE / 04",32,1,"white")
        self.at(x,680,"LAST",207,0,"white"); self.at(x,945,"LIGHT",207,0,"white")
        # Abstract longitude arcs, original graphic composition rather than font glyphs.
        for r in (180,240,300,360):
            self.d.arc((1000-r,1450-r,1000+r,1450+r),205,335,fill="#979b9a",width=2)
        self.d.line((x,1450,W-M-78,1450),fill="#8b8b82",width=2)
        self.at(x,1510,"CURRENT   07",36,1,"white")
        self.at(965,1510,"SIGNAL   42",36,1,"white")
        self.at(x,1640,"HORIZON  →",42,1,"#efb17c")
        self.label(M,1850,"OPTIONAL EMBER CONTEXT / THE TITLE REMAINS MONOCHROME")
        self.paragraph(M,1890,"The title carries hierarchy before color. The abstract arc is an original composition, not a new brand mark.",32)
        self.save(8)

        self.page(9); self.heading("Direction archive.")
        self.label(M,350,"SIX GENERATED RASTER CONCEPTS / NOT FONTS OR METRIC EVIDENCE")
        texts=["Fold / carry the selective plane","Aperture / keep open counters","Tension / restrain the joins","Quiet Systems / text hypothesis","Fold control / lighter actual cut","Field companion / redraw details"]
        for j,p in enumerate(sorted((ROOT/"design/inspiration/plates").glob("*.jpg"))):
            x=M+(j%2)*655; y=430+(j//2)*490
            self.paste(p,(x,y,620,385))
            self.label(x,y+400,texts[j])
        self.paragraph(M,1855,"Generated letters and labels are illustrative only. The editable UFO outlines are original and authoritative; no concept lettering was traced.",32)
        self.save(9)

        self.page(10); self.heading("Evidence and decision.")
        self.at(M,350,"GO / EXPERIMENTAL OWNER REVIEW",52,0)
        self.at(M,430,"NO-GO / PRODUCTION REPLACEMENT",52,0)
        self.paragraph(M,520,"Fold may proceed to recognition testing; Field must earn adoption against Inter. Production Space Grotesk, Inter, JetBrains Mono and the existing identity stay unchanged.",35)
        self.rule(710)
        self.label(M,760,"FONT-SOURCE STACK REVISION / ARTIFACT RECEIPT")
        self.at(M,820,receipt["source_revision"],30)
        y=880
        for cut,record in receipt["cuts"].items():
            self.label(M,y,cut.upper()+" / UFO SHA256")
            self.at(M,y+40,record["ufo_sha256"],27)
            for fmt in ("ttf","woff2"):
                y+=87
                self.label(M,y,fmt.upper()+" SHA256"); self.at(M,y+40,record[fmt]["sha256"],27)
            y+=115
        self.label(M,1440,"15/15 ARTIFACT TESTS / CORETEXT 113/113 EACH")
        self.rule(1500)
        self.label(M,1550,"BLANK FORMATIVE STUDY / FIVE READERS / NO RESULTS")
        self.paragraph(M,1605,"Use randomized AB/BA order (3/2), anonymous IDs, identical copy and conditions. Record title recognition, ambiguous-character accuracy, scan accuracy and elapsed seconds. No claim of superiority from this small study.",34)
        self.paragraph(M,1825,"Reader recruitment, physical displays, print, accessibility, other platforms and licensing/name clearance remain pending.",34)
        self.save(10)

def strips(p, out):
    """Exact independent 1x/2x physical raster strips; no resampling."""
    for cut in (0,1):
        for density in (1,2):
            sizes=(24,32,48,96) if cut==0 else (12,14,16,18)
            for size in sizes:
                f=p.font(cut,size*density); rows=[ASCII[i:i+25] for i in range(0,len(ASCII),25)]+[EXTRA]
                width=max(int(f.getlength(r))+12*density for r in rows)
                height=(size*density+10*density)*len(rows)+12*density
                for reverse in (0,1):
                    im=Image.new("RGB",(width,height),"black" if reverse else "white")
                    d=ImageDraw.Draw(im)
                    for j,row in enumerate(rows):
                        d.text((6*density,6*density+j*(size+10)*density),row,font=f,fill="white" if reverse else "black",anchor="lt")
                    im.save(out/f"{['fold','field'][cut]}-{size}px-{density}x-{'reverse' if reverse else 'normal'}.png")

def markup(pages, root, receipt, private=False, fonts=None):
    special = ''
    style = ''
    if private:
        style=''.join('@font-face{font-family:'+role+';src:url('+data(file,'font/woff2')+') format("woff2");font-weight:400;font-style:normal;font-display:block;}' for role,file in zip(('Fold','Field'),fonts))
        special='<section class="live"><p>LIVE EXPERIMENTAL WOFF2 / LOCAL REVIEW ONLY</p><h2>Precision in motion.</h2><p class="field">A separate reading experiment. I l 1 / O 0 / 0123456789 / £¥€ −42.0% • →</p><p>Both experimental faces are embedded. Comparison Inter appears only as captured pixels.</p><details><summary>Live nominal size ladder</summary>'+''.join(f'<p class="size-label">{sz}px Fold / actual CSS size</p><p class="fold-ladder" style="font-size:{sz}px">Form follows motion.</p>' for sz in (24,32,48,96))+''.join(f'<p class="size-label">{sz}px Field / actual CSS size</p><p class="field" style="font-size:{sz}px">Build completed. / 12 modules compiled in 0.84 s.</p>' for sz in (12,14,16,18))+'</details></section>'
    items=[]
    for i,((title,alt),path) in enumerate(zip(TITLES,pages),1):
        items.append(f'<section id="p{i}"><div class="caption"><span>{i:02d} / 10</span><h2>{html.escape(title)}</h2><p>{html.escape(alt)}</p></div><img width="{W}" height="{H}" src="{data(path,"image/png")}" alt="{html.escape(alt)}"></section>')
    receipts=html.escape(json.dumps(receipt,indent=2))
    strip_rows=[]
    strips_dir=pages[0].parent.parent/"strips"
    for cut in ("fold","field"):
        for density in (1,2):
            for size in ((24,32,48,96) if cut=="fold" else (12,14,16,18)):
                for polarity in ("normal","reverse"):
                    path=strips_dir/f"{cut}-{size}px-{density}x-{polarity}.png"
                    url=data(path,"image/png")
                    label=f"{cut.title()} {size}px nominal / {density}x / {polarity}"
                    strip_rows.append(f'<figure><figcaption>{label} / original PNG</figcaption><a href="{url}" download="{path.name}"><img src="{url}" alt="{label}: all 95 ASCII and 18 extra codepoints" style="width:auto;max-width:100%"></a></figure>')
    strip_gallery='<details><summary>All 32 exact repertoire strip images (both densities, both polarities)</summary>'+''.join(strip_rows)+'</details>'
    measurements=json.loads((root/"proofs/t05/measurements.json").read_text())["line_advances_css_px"]
    measurement_table='<table><caption>Nominal basic-layout line advances, Field / Inter, CSS px</caption><thead><tr><th>Size</th><th>1x label</th><th>1x paragraph</th><th>2x label</th><th>2x paragraph</th></tr></thead><tbody>'
    for size in (12,14,16,18):
        vals=[]
        for density in ("1","2"):
            values=measurements[density]
            for line in (0,4):
                vals.append(f'{values[f"Field/{size}"][line]} / {values[f"Inter/{size}"][line]}')
        measurement_table+=f'<tr><th>{size}px</th>'+''.join(f'<td>{v}</td>' for v in vals)+'</tr>'
    measurement_table+='</tbody></table>'
    # Nearest neighbor magnification is deliberately not the controlled original.
    from io import BytesIO
    crop=Image.open(root/"proofs/t05/comparison-1x.png").crop((15,106,1005,192))
    crop=crop.resize((crop.width*2,crop.height*2),Image.Resampling.NEAREST)
    buf=BytesIO(); crop.save(buf,format="PNG")
    mag='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
    magnifier=f'<figure><figcaption>Separate 2x pixel magnifier / 12px 1x crop, nearest-neighbor enlargement (not the 2x raster)</figcaption><img src="{mag}" alt="Enlarged 12px raster control; Field on left and Inter on right"></figure>'

    comparator=''
    for density in (1,2):
        path=root/"proofs/t05"/f"comparison-{density}x.png"
        uri=data(path,"image/png")
        comparator+=f'<figure><figcaption>{density}x original PNG; selection opens at intrinsic resolution.</figcaption><a href="{uri}" download="{path.name}"><img src="{uri}" width="{1020*density}" height="{1263*density}" style="max-width:1020px" alt="Field and Inter identical-copy raster comparison at {density}x"></a></figure>'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; font-src data:; style-src 'unsafe-inline'"><title>PyroSwift Typefoundry | Working specimen</title><style>{style}
:root{{color:#191a18;background:#f8f7f3;font:16px/1.55 system-ui,sans-serif}} *{{box-sizing:border-box}}body{{margin:0}} header,main,footer{{max-width:1060px;margin:auto;padding:24px}}header{{border-bottom:1px solid #c9c7c0}}h1{{font-size:clamp(28px,5vw,60px);font-weight:500;letter-spacing:-.035em;margin:8px 0}}nav a{{display:inline-block;margin-right:14px;color:#3b3b37}}.caption{{margin:55px 0 16px;display:grid;grid-template-columns:78px 1fr;gap:4px 10px;border-top:1px solid #c9c7c0;padding-top:15px}}.caption h2,.caption p{{margin:0}}.caption p{{grid-column:2}}img{{width:100%;height:auto;display:block}}section>img{{border:1px solid #cfcdc4}}figure{{margin:20px 0}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}}table{{border-collapse:collapse;width:100%;font-size:clamp(10px,1.7vw,14px)}}th,td{{border-bottom:1px solid #c9c7c0;padding:5px;text-align:left}}summary{{cursor:pointer;margin:24px 0}}.live{{background:white;padding:25px;margin:20px 0;border:1px solid #c9c7c0}}.live h2{{font:400 clamp(28px,7vw,88px)/1.12 Fold, sans-serif;margin:28px 0}}.field{{font:400 18px/1.6 Field,sans-serif}}.fold-ladder{{font-family:Fold,sans-serif;line-height:1.1;margin:10px 0;overflow-wrap:anywhere}}.size-label{{font-size:12px;color:#595a55}}@media(max-width:480px){{header,main,footer{{padding:14px}}.caption{{grid-template-columns:56px 1fr}}}}@media print{{nav{{display:none}}section{{break-inside:avoid}}}}</style><header><p>WORKING SPECIMEN / EXPERIMENTAL</p><h1>PyroSwift Typefoundry</h1><p>Shape before style. Two original Regular cuts, no production identity change. {"Private owner review; do not redistribute." if private else "Public proof pixels only; no font binaries."}</p><nav aria-label="Specimen contents">{''.join(f'<a href="#p{i}">{i:02d}</a>' for i in range(1,11))}</nav></header><main>{special}{''.join(items)}<section><h2>Exact comparison pixels</h2><p>Download the original raster at its intrinsic resolution; the preview scales to viewport width. Field and Inter use identical copy and nominal sizes. FreeType BASIC (no GPOS), separate HarfBuzz checks. No readability winner is claimed.</p>{comparator}{magnifier}{measurement_table}</section><section><h2>Exact repertoire strips</h2><p>ASCII 32-126 and the explicitly supported extras: NBSP, £ ¥ ° · × ÷ – — ‘ ’ “ ” • … € − →. Download images for exact pixels; no external fallback is included.</p>{strip_gallery}</section><section><h2>Asset receipt</h2><pre>{receipts}</pre></section></main><footer>GO for owner experiment review. NO-GO for production adoption and public font redistribution.</footer></html>'''

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("build",type=Path,help="directory containing fold/ and field/ builds")
    a.add_argument("out",type=Path)
    a.add_argument("--source-revision",required=True)
    a.add_argument("--private",action="store_true",help="emit owner-only HTML containing only experimental WOFF2 files")
    args=a.parse_args()
    out=args.out; out.mkdir(parents=True,exist_ok=True)
    receipt={"source_revision":args.source_revision,"cuts":{}}
    ttfs=[]; woffs=[]
    for i,cut in enumerate(("fold","field")):
        folder=args.build/cut; files=[folder/(NAMES[i]+"."+fmt) for fmt in ("ttf","woff2")]
        source=ROOT/"sources"/("Fold-Display.ufo" if i==0 else "Field-Text.ufo")
        record={"ufo_sha256":source_hash(source)}
        for j,file in enumerate(files):
            value=sha(file)
            if value!=EXPECTED[i][j]: raise ValueError("Not the exact reviewed artifact: "+str(file))
            record[file.suffix[1:]]={"sha256":value,"bytes":file.stat().st_size}
        receipt["cuts"][cut]=record
        ttfs.append(files[0]); woffs.append(files[1])
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    p=Portfolio(ttfs,out/"pages")
    p.render(receipt)
    strips_dir=out/"strips"; strips_dir.mkdir(exist_ok=True)
    strips(p,strips_dir)
    images=[Image.open(f).convert("RGB") for f in p.pages]
    images[0].save(out/"PyroSwift-Typefoundry.pdf",save_all=True,append_images=images[1:],resolution=180,quality=95,subsampling=0)
    (out/"index.html").write_text(markup(p.pages,ROOT,receipt,private=args.private,fonts=woffs))
