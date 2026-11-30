"""Probe the release close-button helper on the archived Bilibili screen crop."""

import argparse
import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, REGULAR
from render_grounding import load_helper, model_input, share_sheet
from render_stack import Figure

ROOT = Path(__file__).resolve().parent.parent
X_OFFSETS = (-100, -81, -80, -40, 0, 40)
Y_OFFSETS = (-25, -24, 0, 60, 120, 121)
WIDTH, HEIGHT = 396, 191
INK, MUTED = "#183849", "#46606E"
BLUE, PURPLE, GREEN = "#256784", "#69518A", "#216752"


def classify(input_point, output_point, center):
    if output_point == input_point:
        return "center" if input_point == center else "unchanged"
    if output_point == center:
        return "moved"
    raise ValueError(f"Unexpected correction to {output_point}")


def run_replay(code_root):
    helper = load_helper(code_root)
    image, sx, sy, centers = model_input(helper, share_sheet())
    if centers != [(567, 927)] or (sx, sy) != (1, 1):
        raise ValueError(f"Unexpected detector output {centers} at scale {(sx, sy)}")
    center = centers[0]
    rows = []
    with redirect_stdout(StringIO()):
        for dy in Y_OFFSETS:
            for dx in X_OFFSETS:
                x, y = center[0] + dx, center[1] + dy
                assert 0 <= x < image.width and 0 <= y < image.height
                command = {"type": "tap", "x": x, "y": y}
                result = helper.snap_close(command, centers, sx, sy)
                point = result["x"], result["y"]
                rows.append({"offset": [dx, dy], "input": command, "output": result,
                             "outcome": classify((x, y), point, center)})
        point = {"x": 572, "y": 970}
        controls = []
        for proposal in ({"type": "long_press", **point},
                         {"type": "swipe", "x1": 572, "y1": 970, "x2": 540, "y2": 955}):
            controls.append({"input": proposal, "output": helper.snap_close(proposal, centers, sx, sy)})
        proposal = {"type": "tap", **point}
        controls.append({"input": proposal, "detected_centers": [],
                         "output": helper.snap_close(proposal, [], sx, sy)})
    return image, {"revision": "0adb853356d291ce099c5bfc77b0983943e4c7f5",
                   "canvas_pixels": list(image.size), "center": list(center),
                   "tap_grid": rows, "separate_controls": controls}


class Plot(Figure):
    def __init__(self, output):
        self.c = Canvas(str(output), pagesize=(WIDTH, HEIGHT), invariant=True, pageCompression=1)
        self.c.setTitle("Which proposed touches move to the detected close button?")
        self.c.setAuthor("Screen-Agent project team")
        self.c.translate(0, HEIGHT)
        self.c.scale(1, -1)
        self.c.setLineJoin(1)
        self.c.setLineCap(1)


def badge(f, x, y, outcome):
    if outcome == "moved":
        f.ellipse(x-3.05, y-3.05, 6.1, 6.1, GREEN)
    elif outcome == "center":
        f.ellipse(x-4.1, y-4.1, 8.2, 8.2, "#FFFFFF", PURPLE, width=1.05)
        f.ellipse(x-1.65, y-1.65, 3.3, 3.3, PURPLE)
    else:
        f.line([(x-3.05, y), (x+3.05, y)], "#52656C", width=1.1)


def panel(f, x, width, title, color, tint):
    f.rect(x, 2, width, 155, "#FFFFFF", "#A9B7BE", r=5.2, width=.85)
    f.rect(x+.75, 2.75, width-1.5, 18.8, tint, r=4.5)
    f.rect(x+.75, 16, width-1.5, 5.6, tint)
    f.text(x+7.5, 15.25, title, 10.25, BOLD, color)


def render(image, result, target):
    f = Plot(target)
    panel(f, 1, 139, "Detected target", BLUE, "#E5F2F8")
    panel(f, 146, 249, "Where each proposed tap lands", PURPLE, "#F0EAF7")
    left, top, right, bottom = 480, 881, 607, 989
    x, y, scale = 10, 29, .94
    f.c.saveState()
    f.c.translate(x, y + (bottom-top)*scale)
    f.c.scale(1,-1)
    f.c.drawImage(ImageReader(image.crop((left, top, right, bottom))), 0, 0,
                  (right-left)*scale,(bottom-top)*scale)
    f.c.restoreState()
    f.rect(x, y, (right-left)*scale, (bottom-top)*scale, None, "#99ABB4", width=.6)
    cx, cy = result["center"]
    xcenter, ycenter = x+(cx-left)*scale, y+(cy-top)*scale
    f.ellipse(xcenter-9, ycenter-9, 18, 18, None, BLUE, width=1.3)
    f.text(10, 142, f"Center  ({cx}, {cy})", 9.1, BOLD, BLUE)
    f.text(10, 151.8, "Bilibili share sheet, 19.0 s", 8.0, REGULAR, MUTED)
    f.text(154, 35.5, "Horizontal offset from center (pixels)", 8.35, BOLD)
    f.text(155, 48.5, "dy", 8.4, BOLD, MUTED)
    columns = [189.5+34.5*j for j in range(len(X_OFFSETS))]
    ypos = [60+15.25*j for j in range(len(Y_OFFSETS))]
    for xi,dx in zip(columns,X_OFFSETS):
        f.text(xi, 48.5, f"{dx:+d}" if dx else "0", 8.1, REGULAR, MUTED, center=True)
    outcomes={tuple(row["offset"]):row["outcome"] for row in result["tap_grid"]}
    fills={"unchanged":"#EDF1F2","moved":"#DDF1E8","center":"#EFE7F7"}
    for yi, dy in zip(ypos,Y_OFFSETS):
        f.text(161, yi+2.8, f"{dy:+d}" if dy else "0", 8.1, REGULAR, MUTED, center=True)
        for xi, dx in zip(columns,X_OFFSETS):
            outcome=outcomes[dx,dy]
            f.rect(xi-15.6, yi-6.8, 31.2, 13.6, fills[outcome], r=2)
            badge(f,xi,yi,outcome)
    f.text(154, 153, "Positive dy is below the button.", 8.0, REGULAR, MUTED)
    f.rect(1, 163, 394, 25, "#F5F8F9", "#BECDD2", r=4, width=.65)
    labels=(("moved","Moved to center",10), ("center","Already at center",142), ("unchanged","Unchanged",279))
    for kind, label, x in labels:
        count=sum(row["outcome"]==kind for row in result["tap_grid"])
        badge(f,x,175.5,kind)
        f.text(x+8, 178.5, f"{label} ({count})", 8.35, BOLD, INK)
    f.c.showPage()
    f.c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code-root", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT/"checks"/"target-replay.json")
    parser.add_argument("--output", type=Path, default=ROOT/"figures"/"target-replay.pdf")
    args=parser.parse_args()
    annotated, results=run_replay(args.code_root)
    args.data.write_text(json.dumps(results, indent=2)+"\n",encoding="utf-8")
    render(annotated, results, args.output)
