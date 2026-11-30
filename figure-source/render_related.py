"""Render the role comparison and three-frame Screen-Agent case study."""

from argparse import ArgumentParser
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, ITALIC, REGULAR


WIDTH, HEIGHT = 396, 236
HERE = Path(__file__).resolve().parent
REVISED = HERE / "revised-share" / "assets"
VIDEO = HERE / "video-sequences" / "assets"
INK, MUTED, STEEL = "#183244", "#486270", "#91A6AF"
BLUE, OCEAN = "#E5F3FB", "#277FA6"
VIOLET, PURPLE = "#EEE8F8", "#7961A2"
MINT, GREEN = "#E3F2E9", "#3D826A"
HONEY, GOLD = "#FFF2C8", "#BC8A27"
WHITE, PAPER, RULE = "#FFFFFF", "#F4F8FA", "#C9D8DD"


class Art:
    def __init__(self, output):
        self.c = Canvas(str(output), pagesize=(WIDTH, HEIGHT), invariant=1,
                        pageCompression=1)
        self.c.setTitle("User and assistant roles across systems and a recorded course share")
        self.c.setAuthor("Screen-Agent project team")
        self.c.setLineCap(1)
        self.c.setLineJoin(1)

    def paint(self, fill, stroke, weight):
        self.c.setLineWidth(weight)
        if fill:
            self.c.setFillColor(HexColor(fill))
        if stroke:
            self.c.setStrokeColor(HexColor(stroke))

    def box(self, x, y, w, h, r, fill=WHITE, stroke=None, weight=0.75):
        self.paint(fill, stroke, weight)
        self.c.roundRect(x, HEIGHT-y-h, w, h, r, fill=bool(fill), stroke=bool(stroke))

    def path(self, pts, stroke=INK, weight=0.85, fill=None):
        self.paint(fill, stroke, weight)
        p = self.c.beginPath()
        for i, (x, y) in enumerate(pts):
            (p.lineTo if i else p.moveTo)(x, HEIGHT-y)
        if fill:
            p.close()
        self.c.drawPath(p, fill=bool(fill), stroke=bool(stroke))

    def dot(self, x, y, r, fill, stroke=None, weight=0.8):
        self.paint(fill, stroke, weight)
        self.c.circle(x, HEIGHT-y, r, fill=bool(fill), stroke=bool(stroke))

    def text(self, x, y, s, size=7.8, face=REGULAR, color=INK, align="left"):
        self.c.setFillColor(HexColor(color))
        self.c.setFont(face, size)
        draw = {"center": self.c.drawCentredString, "left": self.c.drawString,
                "right": self.c.drawRightString}[align]
        draw(x, HEIGHT-y, s)

    def enclosure(self, top, bottom, label):
        self.box(1.4, top, WIDTH-2.8, bottom-top, 6.5, WHITE, STEEL, 1.25)
        size = 10.7
        w = stringWidth(label,BOLD,size) + 13
        self.box((WIDTH-w)/2,top-4.5,w,9,0,WHITE)
        self.text(WIDTH/2,top+3.3,label,size,BOLD,align="center")

    def image(self, filename, bounds, x, y, w, h):
        # Preserve native pixels and aspect ratio. Only use previously redacted assets.
        with Image.open(filename) as original:
            source = original.crop(bounds) if bounds else original.copy()
        factor = min(w/source.width,h/source.height)
        disp_w, disp_h = source.width*factor, source.height*factor
        sx, sy = x+(w-disp_w)/2, y+(h-disp_h)/2
        self.c.drawImage(ImageReader(source),sx,HEIGHT-sy-disp_h,disp_w,disp_h)
        self.box(sx,sy,disp_w,disp_h,0,None,STEEL,0.45)

    def arrow(self, x1, x2, y):
        self.path([(x1,y),(x2-2.3,y)],MUTED,1)
        self.path([(x2-4,y-2.4),(x2,y),(x2-4,y+2.4)],None,fill=MUTED)


def tutorial(a, x, y):
    a.box(x,y+1,20,14.4,2.1,WHITE,OCEAN,1)
    a.path([(x+1,y+5.1),(x+19,y+5.1)],OCEAN,.7)
    a.box(x+3,y+7.9,11,4.7,1,HONEY,GOLD,.65)
    a.path([(x+12.9,y+9.2),(x+14.6,y+18.5),(x+17,y+16.2),
            (x+19.4,y+19),(x+21,y+17.5),(x+18.5,y+14.7),(x+22,y+14.4)],
           INK,.75,WHITE)


def learn(a, x, y):
    a.box(x+1,y+5.6,19.6,13,3.4,WHITE,OCEAN,1)
    a.path([(x+10.8,y+5.3),(x+10.8,y+2)],OCEAN,1)
    a.dot(x+10.8,y+1.2,1.5,BLUE,OCEAN,.85)
    a.dot(x+6.3,y+11,1.35,OCEAN)
    a.dot(x+14.6,y+11,1.35,OCEAN)
    a.path([(x+8.6,y+15.3),(x+12.3,y+15.3)],OCEAN,.85)
    a.path([(x-1,y+10),(x-1,y+14)],OCEAN,.85)
    a.path([(x+22.6,y+10),(x+22.6,y+14)],OCEAN,.85)


def monitor(a, x, y):
    a.box(x+5.9,y-.6,13.8,20.3,2.2,WHITE,OCEAN,.95)
    a.path([(x+10.4,y+2.1),(x+15.4,y+2.1)],OCEAN,.75)
    a.path([(x+10.4,y+17.1),(x+15.4,y+17.1)],OCEAN,.75)
    a.box(x+0.1,y+5.5,22.1,8.8,1.6,BLUE,OCEAN,.85)
    a.path([(x+3.1,y+8.8),(x+12.7,y+8.8)],OCEAN,.85)
    a.path([(x+3.1,y+11),(x+9,y+11)],OCEAN,.7)
    a.box(x+15.5,y+8.1,3.6,3.6,.55,HONEY,GOLD,.65)


def comparison(a):
    a.enclosure(7.3,91.8,"Who operates the phone in prior systems?")
    # Shared row labels align the three systems without implying a ranking.
    a.text(26.5,32.8,"System",7.6,BOLD,MUTED,"center")
    a.box(6.5,44.5,40.8,19,2.6,HONEY)
    a.box(6.5,66,40.8,19,2.6,BLUE)
    a.text(26.9,56.8,"User",7.7,BOLD,INK,"center")
    a.text(26.9,78.3,"Assistant",7.7,BOLD,INK,"center")
    panels = [
        (51.0,108.3,"Synapse","Jin et al., 2022",tutorial,
         ("Follows the tutorial and", "taps highlighted controls."),
         ("Turns a demonstration", "into an interactive tutorial.")),
        (163.4,109.7,"AppAgent","Zhang et al., 2025",learn,
         ("Gives the agent a task", "to perform in an app."),
         ("Learns app controls, then", "operates them for the user.")),
        (277.2,111.4,"Gemini","Android beta, Feb. 2026",monitor,
         ("Monitors progress and", "can intervene or stop."),
         ("Carries out a delegated", "task in a supported app.")),
    ]
    for x,w,name,source,icon,user,assistant in panels:
        a.box(x,16.7,w,69.1,3.8,WHITE,STEEL,.75)
        a.box(x+.6,17.3,w-1.2,24.7,3.1,BLUE)
        a.box(x+.6,35.3,w-1.2,6.7,0,BLUE)
        a.path([(x+.7,42.2),(x+w-.7,42.2)],STEEL,.6)
        icon(a,x+4.5,20.3)
        a.text(x+30,27.9,name,9.8,BOLD)
        a.text(x+30,37.8,source,7.3,ITALIC,MUTED)
        a.path([(x+4.4,64.4),(x+w-4.4,64.4)],RULE,.55)
        for y,lines in ((51.5,user),(72.9,assistant)):
            a.text(x+5.4,y,lines[0],7.65)
            a.text(x+5.4,y+9.4,lines[1],7.65)


def evidence(a):
    a.enclosure(103,234.6,"A user revises a course share in Screen-Agent")
    a.box(7.4,111.9,381.2,15.2,3,PAPER,RULE,.6)
    a.box(8.3,112.8,69.8,13.4,2.3,HONEY)
    a.dot(15.2,118.7,2.8,WHITE,GOLD,1.05)
    a.path([(17.2,120.7),(19.5,123.0)],GOLD,1.25)
    a.text(22.9,122,"Original goal",7.8,BOLD)
    a.text(83.7,122,"Share an operating-systems course with a WeChat contact.",8.05)
    stages = [
        (7.4,124.6,VIOLET,PURPLE,"Task overlay","01:07.0",
         REVISED/"revised-instruction.png",None,
         ("The user pauses, then asks for", 'deep learning and “Study hard.”')),
        (143.5,103.3,BLUE,OCEAN,"Bilibili","01:11.5",
         VIDEO/"course-lesson.png",(135,43,355,171),
         ("Bilibili opens Introduction", "to Deep Learning.")),
        (258.3,130.3,MINT,GREEN,"Sender’s WeChat","01:25.0",
         REVISED/"chat-card-note.png",None,
         ("Chat shows an AI collection", 'card and the note “Study hard.”')),
    ]
    for x,w,tint,accent,site,timestamp,asset,bounds,lines in stages:
        a.box(x,132.3,w,95.5,3.8,WHITE,accent,.9)
        a.box(x+.65,132.95,w-1.3,14.7,3.05,tint)
        a.box(x+.65,141.3,w-1.3,6.35,0,tint)
        a.path([(x+.5,147.75),(x+w-.5,147.75)],accent,.6)
        a.text(x+4.9,142.6,site,8.3,BOLD)
        a.text(x+w-4.3,142.5,timestamp,7.3,REGULAR,MUTED,"right")
        a.box(x+3.8,151.5,w-7.6,49.1,2.0,PAPER,RULE,.45)
        a.image(asset,bounds,x+4.8,152.2,w-9.6,47.7)
        a.path([(x+4.4,205.2),(x+4.4,221.6)],accent,1.65)
        a.text(x+8.8,211.8,lines[0],7.75)
        a.text(x+8.8,221.6,lines[1],7.75)
    a.arrow(133.3,142.4,175.9)
    a.arrow(248.1,257.2,175.9)


def build(output):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    art = Art(output)
    art.box(0,0,WIDTH,HEIGHT,0,WHITE)
    comparison(art)
    evidence(art)
    art.c.showPage()
    art.c.save()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    build(parser.parse_args().output)
