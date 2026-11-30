"""Render Screen-Agent's article figures at their final 5.5-inch column width."""
from pathlib import Path
import argparse
import os
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

from render_turn_loop import render as render_turn_loop

HERE = Path(__file__).resolve().parent
ART = HERE / "assets"
OUT = HERE.parent / "figures"
FONT = "Helvetica"
BOLD_FONT = "Helvetica-Bold"


def choose_fonts(prefer_helvetica):
    global FONT, BOLD_FONT
    if prefer_helvetica:
        return
    windows_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    locations = [
        (Path("/System/Library/Fonts/Supplemental"), "Arial.ttf", "Arial Bold.ttf"),
        (Path.home() / "Library/Fonts", "Arial.ttf", "Arial Bold.ttf"),
        (windows_fonts, "arial.ttf", "arialbd.ttf"),
        (Path("/usr/share/fonts/truetype/msttcorefonts"), "Arial.ttf", "Arial_Bold.ttf"),
        (Path("/usr/share/fonts/truetype/msttcorefonts"), "arial.ttf", "arialbd.ttf"),
    ]
    for folder, regular, bold in locations:
        if (folder / regular).is_file() and (folder / bold).is_file():
            pdfmetrics.registerFont(TTFont("ScreenAgentArial", str(folder / regular)))
            pdfmetrics.registerFont(TTFont("ScreenAgentArialBold", str(folder / bold)))
            FONT = "ScreenAgentArial"
            BOLD_FONT = "ScreenAgentArialBold"
            return

ink='#203231'; green='#0a615a'; light='#d6e2dd'; slate='#435851'; pale='#f7f9f8'
W=396

class Figure:
    def __init__(self,height):
        self.h=height
        filename = 'interventions.pdf'
        self.c=Canvas(str(OUT / filename), pagesize=(W,height), pageCompression=1)
        self.c.setTitle(filename.removesuffix('.pdf').replace('-', ' ').title())
    def txt(self,x,y,s,size=9,weight=False,color=ink,center=False):
        c=self.c;c.setFillColor(HexColor(color));c.setFont(BOLD_FONT if weight else FONT,size)
        if center: c.drawCentredString(x,self.h-y,s)
        else: c.drawString(x,self.h-y,s)
    def rect(self,x,y,w,h,fill,stroke=None,r=0):
        c=self.c;c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke or fill));c.setLineWidth(.65)
        c.roundRect(x,self.h-y-h,w,h,r,stroke=bool(stroke),fill=True)
    def para(self,x,y,lines,size=8.3,lh=10.4,color=slate):
        for t in lines:
            self.txt(x,y,t,size,color=color); y+=lh
    def finish(self):
        self.c.showPage();self.c.save()

PLOTS={
4:[
('ask','(a) Ask for information','Email',['“Which email address should','this message be sent to?”']),
('handoff','(b) Hand over control','WeChat payment',['“Please enter the payment','password yourself.”']),
('refusal','(c) Explain a stop','QR link',['The assistant warns of credential','theft and declines to open the link.'])]
}

def artifact(name):
    with Image.open(ART / (name + ".png")) as image:
        return image.convert("RGB")


def panels(num):
    f=Figure(130);outer=1;gap=7;w=(W-2*outer-2*gap)/3;top=28;bh=66
    for i,(name,title,sub,lines) in enumerate(PLOTS[num]):
        x=outer+i*(w+gap)
        f.txt(x,9,title,9.4,True)
        f.txt(x,21,sub,8,False,green)
        im=artifact(name); a=im.width/im.height
        f.rect(x,top,w,bh,pale,light)
        iw=min(w-3,(bh-3)*a);ih=iw/a
        f.c.drawImage(ImageReader(im),x+(w-iw)/2,f.h-top-(bh+ih)/2,iw,ih,mask='auto')
        f.para(x,106.5,lines,8.15,10,ink)
    f.finish()
if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output-dir", type=Path, default=OUT,
                     help="Destination directory for the control loop and intervention figures.")
    cli.add_argument("--helvetica", action="store_true",
                     help="Use built-in Helvetica even if Arial is installed.")
    args = cli.parse_args()
    OUT = args.output_dir.resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    choose_fonts(args.helvetica)
    render_turn_loop(OUT / "turn-loop.pdf")
    for number in PLOTS:
        panels(number)
