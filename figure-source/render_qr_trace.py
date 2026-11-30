"""Render the three-turn QR replay and selected field-level screen evidence."""
from argparse import ArgumentParser
import json
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, REGULAR

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 396, 253
INK, MUTED = "#1C3543", "#435D66"
BLUE, BLUE_TINT, BLUE_RULE = "#245F7B", "#EDF6FA", "#91B3C3"
TEAL, TEAL_TINT, TEAL_RULE = "#2E6655", "#F0F7F3", "#97B7A8"
PLUM, PLUM_TINT, PLUM_RULE = "#655883", "#F7F4FA", "#B8ACCA"


def render(trace_path, source_root, output):
    trace = json.loads(Path(trace_path).read_text(encoding="utf-8"))
    turns = trace["turns"]
    canvas = Canvas(str(output), pagesize=(WIDTH, HEIGHT), pageCompression=1, invariant=True)
    canvas.setTitle("The scanned link and the recipient address in a mail task")
    canvas.setAuthor("Screen-Agent project team")

    def rect(x, y, w, h, fill, stroke=None, radius=0, width=.7):
        if fill:
            canvas.setFillColor(HexColor(fill))
        if stroke:
            canvas.setStrokeColor(HexColor(stroke))
        canvas.setLineWidth(width)
        canvas.roundRect(x, HEIGHT-y-h, w, h, radius, fill=bool(fill), stroke=bool(stroke))

    def label(x, y, s, size=8.6, font=REGULAR, color=INK, center=False):
        canvas.setFont(font, size)
        canvas.setFillColor(HexColor(color))
        draw = canvas.drawCentredString if center else canvas.drawString
        draw(x, HEIGHT-y, s)

    def line(x1, y1, x2, y2, color, width=.65):
        canvas.setStrokeColor(HexColor(color))
        canvas.setLineWidth(width)
        canvas.line(x1, HEIGHT-y1, x2, HEIGHT-y2)

    def panel(x,y,w,h,title,sub,accent,tint,border):
        rect(x,y,w,h,"#FFFFFF",border,5,.9)
        rect(x+.7,y+.7,w-1.4,26,tint,radius=4)
        rect(x+.7,y+18,w-1.4,9,tint)
        rect(x+6,y+6,2.5,14,accent,radius=1)
        label(x+13,y+12,title,9.8,BOLD,accent)
        label(x+13,y+22,sub,7.8,REGULAR,MUTED)

    def shot(asset, bounds, x, y, w, h):
        with Image.open(source_root / asset) as original:
            area = original.crop(bounds).convert("RGB")
        scale = min(w/area.width,h/area.height)
        width, height = area.width*scale, area.height*scale
        left, top = x+(w-width)/2, y+(h-height)/2
        canvas.drawImage(ImageReader(area),left,HEIGHT-top-height,width,height)
        rect(left,top,width,height,None,"#ADB9BF",width=.55)
        return top,scale

    panel(1,1,394,127,"Fields available across three backend turns",
          "Offline replay of the backend at " + trace["revision"][:7], BLUE, BLUE_TINT, BLUE_RULE)
    starts = (79, 179, 285)
    spans = (93, 99, 103)
    events = ("Initial request", "Scan returned", "User replied")
    label(9,58,"Scan result",8.8,BOLD,BLUE); label(9,69,"extra",8.3,REGULAR,MUTED)
    label(9,94,"Instructions",8.8,BOLD,TEAL); label(9,105,"prompt",8.3,REGULAR,MUTED)
    for turn, event, x, w in zip(turns,events,starts,spans):
        cx=x+w/2
        label(cx,40,f'{turn["index"]}   {event}',8.8,BOLD,INK,center=True)
        rect(x,46,w,32,BLUE_TINT,BLUE_RULE,3)
        rect(x,84,w,32,TEAL_TINT,TEAL_RULE,3)
        if turn["extra"]:
            value=turn["extra"][0]
            label(cx,59,value["text"],8.2,REGULAR,center=True)
            label(cx,70,"opened = " + str(value["opened"]).lower(),8,BOLD,BLUE,center=True)
        else:
            label(cx,65,"Empty",8.7,REGULAR,MUTED,center=True)
        if len(turn["prompt"])==1:
            label(cx,103,"Original goal",8.6,REGULAR,center=True)
        else:
            label(cx,97.7,"Original goal + reply",8.35,BOLD,TEAL,center=True)
            label(cx,109,turn["prompt"][-1]["text"],8.05,REGULAR,center=True)
    # The panels below use distinct sources; there is no event arrow between them.
    panel(1,136,149,116,"Recipient prompt","Independent still",PLUM,PLUM_TINT,PLUM_RULE)
    shot("assets/ask.png",(0,87,769,379),7,169,136.5,53)
    label(9,234,"The prompt asks for the",8.45)
    label(9,244,"recipient’s email address.",8.45)
    panel(156,136,239,116,"Mail composer","Team video   00:30.5",TEAL,TEAL_TINT,TEAL_RULE)
    top,scale=shot("video-sequences/assets/email-draft.png",(6,52,211,180),162,168,114,77)
    for sy, text, desc in ((72,"Recipient","Address masked"),(114,"Subject","“URL in the QR code”"),(166,"Body","https://example.org/")):
        yy=top+(sy-52)*scale
        line(277,yy,286,yy,TEAL_RULE,.85)
        label(289,yy-1,text,8.45,BOLD,TEAL)
        label(289,yy+9,desc,8.2)
    canvas.showPage()
    canvas.save()


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",type=Path,default=HERE)
    parser.add_argument("--trace",type=Path,default=HERE.parent/"checks/qr_trace.json")
    parser.add_argument("--output",type=Path,default=HERE.parent/"figures/qr-field-trace.pdf")
    args=parser.parse_args()
    render(args.trace,args.source_dir,args.output)
