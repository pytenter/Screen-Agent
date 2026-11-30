"""Draw the supported pause choices and two separately recorded examples."""

from argparse import ArgumentParser
from pathlib import Path

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, REGULAR
from render_stack import Figure, enclosure

ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 396, 260
NAVY = "#255F7B"
GREEN = "#306B55"
VIOLET = "#665085"
OCHRE = "#815824"
INK = "#1D3440"
MUTED = "#435761"
EDGE = "#A9B9BE"


class ControlFigure(Figure):
    def __init__(self, target):
        self.c = Canvas(str(target), pagesize=(WIDTH, HEIGHT), invariant=True, pageCompression=1)
        self.c.setAuthor("Screen-Agent project team")
        self.c.setTitle("User choices after pausing an Android task")
        self.c.translate(0, HEIGHT)
        self.c.scale(1, -1)
        self.c.setLineCap(1)
        self.c.setLineJoin(1)

    def image_crop(self, filename, bounds, x, y, width, height):
        with Image.open(filename) as im:
            crop = im.crop(bounds) if bounds else im.copy()
        scale = min(width / crop.width, height / crop.height)
        w, h = scale * crop.width, scale * crop.height
        left, top = x + (width-w)/2, y + (height-h)/2
        self.c.saveState()
        self.c.translate(left, top+h)
        self.c.scale(1, -1)
        self.c.drawImage(ImageReader(crop), 0, 0, w, h)
        self.c.restoreState()
        self.rect(left, top, w, h, None, EDGE, width=.50)


def choice(f, x, width, name, color, edge, tint, detail, outcome):
    y, h = 70, 73
    enclosure(f, x, y, width, h, color, edge, tint, title=name, tab_width=68)
    for i, line in enumerate(detail):
        f.text(x+7, y+28+i*9.8, line, 8.45, REGULAR, INK)
    f.line([(x+6,y+54), (x+width-6,y+54)], edge, .6)
    f.text(x+7,y+66,outcome,8.6,BOLD,color)


def render(output):
    f = ControlFigure(output)
    enclosure(f, 1.2, 1.2, 116.7, 48.5, NAVY, "#87A6B5", "#F0F6F9",
              title="Operating", tab_width=74)
    f.image_crop(ROOT/"navigation-states/assets/compact.png", None, 7, 20.5, 104, 24.5)
    f.arrow(119.0, 28, 142.6, 28, color=NAVY, width=1.1)
    f.text(131.2, 22.1,"Pause",8.1,REGULAR,NAVY,center=True)
    enclosure(f, 144, 1.2, 250.5, 48.5, "#4E6273", "#91A0AB", "#F1F4F6",
              title="Paused", tab_width=62, subtitle="Ordinary task execution")
    f.text(151, 30.5, "Android expands the controls. The backend keeps task", 8.5)
    f.text(151, 41, "context and requests cancellation of the current decision.", 8.5)
    f.line([(240, 50.1), (240, 58), (63.3, 58)], "#607785", .9)
    f.line([(240, 58), (331.7, 58)], "#607785", .9)
    for xc in (63.3, 198, 331.7):
        f.arrow(xc,58,xc,68.6,color="#607785",width=.9)
    choice(f,1.2,125,"Continue",GREEN,"#94ADA0","#EFF6F1",
           ("Keep the current goal", "and recorded steps.", "Resume the same task."), "Operating")
    choice(f,135,126,"Revise",VIOLET,"#AEA3BF","#F5F2F8",
           ("Choose a progress point.", "Keep the earlier steps.", "Apply the amended request."), "Revising → Operating")
    choice(f,269.3,125.2,"End",OCHRE,"#BDAC8B","#FAF6EF",
           ("Request an archive.", "Return to the app to", "review this dialogue."), "Review")

    f.text(2,156.5, "If a manual handover was paused, Continue returns the user to that handover.", 8.1,REGULAR,MUTED)
    for x, title, subtitle, tint, edge in (
        (1.2,"Revising the course","01:07.0","#F7F4FA","#B9ACC8"),
        (201.0,"Review after a stop","02:15.0","#FBF7F1","#C6B59A"),
    ):
        f.rect(x,165,193.5,93.5,tint,edge,r=4.2,width=.75)
        f.text(x+6.5,177,title,9.5,BOLD,INK)
        f.text(x+158.5,177,subtitle,8.15,REGULAR,MUTED)
    f.image_crop(ROOT/"revised-share/assets/revised-instruction.png",
                 (0, 92, 355, 184), 7, 182, 181.5, 49)
    f.image_crop(ROOT/"video-sequences/assets/wifi-summary.png",
                 (43, 231, 327, 328), 208, 181.6, 181.5, 49)
    f.text(7.7,243.9,"Ask for deep learning and add “Study hard.”",8.45)
    f.text(7.7,254,"The new instruction is visible in the editor.",8.25,REGULAR,MUTED)
    f.text(207.5,243.9,"The reply says Wi-Fi is still on.",8.45)
    f.text(207.5,254,"The user can read what remains to be done.",8.25,REGULAR,MUTED)
    f.c.showPage()
    f.c.save()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT.parent/"figures/control-paths.pdf")
    render(parser.parse_args().output)
