"""Render Fig. screen-grounding with the default visual helper in Screen-Agent 0adb853.

Usage: python figure-source/render_grounding.py --code-root /path/to/Screen-Agent
The settings frame is from slide 10 (media8.mp4 at 12.500 s). The sharing-sheet crop
is from slide 4 (media2.mp4 at 19.000 s). To reproduce the crop from that 720 x 1280
camera frame, use Pillow's Image.transform with size (609, 1280), method QUAD,
coordinates (101, 9, 82, 1064, 578, 1067, 590, 11), and BICUBIC interpolation,
then crop (0, 848, 609, 1140). Replaying the full rectified frame or the published
strip on its original canvas yields the same target. The tap is a test input.
"""
import argparse
import base64
import hashlib
import importlib.util
import io
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from diagram_fonts import REGULAR, BOLD

HERE = Path(__file__).resolve().parent
W, H = 396, 127
INK, MUTED, BORDER = "#183244", "#486270", "#A7B8BE"
BLUE, BLUE_EDGE = "#E5F3FB", "#277FA6"
PEACH, PEACH_EDGE = "#FDE9D8", "#AB5F2C"
MODEL_SOURCE = "4d5090600b9e29ae572e45f2eecccab5cd2e55d51cdc567c0d584e23666448d4"


def load_helper(code_root):
    path = code_root / "backend/models/deepseek1/images.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != MODEL_SOURCE:
        raise ValueError("Image helper differs from Screen-Agent revision 0adb853.")
    spec = importlib.util.spec_from_file_location("screen_agent_image_helper", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def model_input(helper, original):
    png = io.BytesIO()
    original.save(png, format="PNG")
    url, _, _, sx, sy, centers = helper.prepare_image(png.getvalue())
    data = base64.b64decode(url.partition(",")[2])
    return Image.open(io.BytesIO(data)).convert("RGB"), sx, sy, centers


def share_sheet():
    # Preserve the pixel coordinate system while distributing only the menu strip.
    img = Image.new("RGB", (609, 1280), "#888888")
    crop = Image.open(HERE/"grounding/share-sheet-19s.png").convert("RGB")
    img.paste(crop, (0, 848))
    return img


def render(helper, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(target), pagesize=(W, H), invariant=True)
    c.setTitle("Screen-Agent list and modal targeting")
    c.setAuthor("Screen-Agent project team")

    def rect(x, y, w, h, fill=None, stroke=None, radius=0, lw=0.7):
        if fill: c.setFillColor(HexColor(fill))
        if stroke: c.setStrokeColor(HexColor(stroke))
        c.setLineWidth(lw)
        c.roundRect(x, H-y-h, w, h, radius, stroke=bool(stroke), fill=bool(fill))

    def text(x, y, label, size, font=REGULAR, color=INK):
        c.setFillColor(HexColor(color))
        c.setFont(font, size)
        c.drawString(x, H-y, label)

    def dot(x, y, r, color, outline=False):
        c.setStrokeColor(HexColor(color))
        c.setFillColor(HexColor(color))
        c.setLineWidth(1.2)
        c.circle(x, H-y, r, stroke=True, fill=not outline)

    def line(x1, y1, x2, y2, color, lw=0.8):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(lw)
        c.line(x1, H-y1, x2, H-y2)

    def bitmap(img, box, x, y, scale):
        left, top, right, bottom = box
        w, h = (right-left)*scale, (bottom-top)*scale
        c.drawImage(ImageReader(img.crop(box)), x, H-y-h, w, h)
        rect(x, y, w, h, stroke=BORDER, lw=0.55)

    def header(x, title, source, accent, tint):
        rect(x, 1, 194, H-2, "#FFFFFF", BORDER, 7)
        rect(x+7, 7, 3, 19, accent, radius=1.4)
        text(x+15, 16, title, 11.1, BOLD)
        text(x+15, 26, source, 7.9, color=MUTED)
        rect(x+1, 31, 192, 0.9, tint)

    header(1, "List-row coordinates", "Android settings  /  screen recording", BLUE_EDGE, BLUE)
    header(201, "Close-button correction", "Bilibili share sheet  /  rectified video frame", PEACH_EDGE, PEACH)
    source = Image.open(HERE/"grounding/settings-12s500.png").convert("RGB")
    annotated, _, _, _ = model_input(helper, source)
    left, top, right, bottom = 0, 544, 226, 693
    x, y, scale = 8, 38, 0.47
    bitmap(annotated, (left, top, right, bottom), x, y, scale)
    for coord, label in ((563, "Font style"), (618, "Font size and weight"), (674, "Display size")):
        yy = y+(coord-top)*scale
        text(119, yy+2.3, label, 7.7)
    text(8, 120, "Yellow values are row-center y coordinates.", 8.4, color=MUTED)

    modal, sx, sy, centers = model_input(helper, share_sheet())
    before = {"type": "tap", "x": 572, "y": 970}
    result = helper.snap_close(before, centers, sx, sy)
    if centers != [(567, 927)] or (result["x"], result["y"]) != centers[0]:
        raise ValueError("Unexpected output for the reference pop-up.")
    left, top, right, bottom = 375, 872, 599, 1009
    x, y, scale = 208, 38, 0.515
    bitmap(modal, (left, top, right, bottom), x, y, scale)
    xx = lambda px: x + (px-left)*scale
    yy = lambda py: y + (py-top)*scale
    # Blue outlines and the orange point below are editorial marks on the model image.
    cx, cy = centers[0]
    dot(xx(cx), yy(cy), 7.0, BLUE_EDGE, True)
    dot(xx(before["x"]), yy(before["y"]), 2.6, PEACH_EDGE)
    line(xx(cx)+7, yy(cy), 325, yy(cy), BLUE_EDGE)
    line(xx(before["x"])+3, yy(before["y"]), 325, yy(before["y"]), PEACH_EDGE)
    text(327, yy(cy)-1.8, "Corrected", 7.8, BOLD, BLUE_EDGE)
    text(327, yy(cy)+7.8, "(567, 927)", 8.0)
    text(327, yy(before["y"])-1.8, "Test tap", 7.8, BOLD, PEACH_EDGE)
    text(327, yy(before["y"])+7.8, "(572, 970)", 8.0)
    text(208, 120, "The test tap moves to the detected center.", 8.4, color=MUTED)
    c.showPage()
    c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=HERE.parent/"figures/screen-grounding.pdf")
    args = parser.parse_args()
    render(load_helper(args.code_root), args.output)
