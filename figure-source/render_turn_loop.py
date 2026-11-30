"""Generate the Screen-Agent observation, decision and dispatch diagram."""
from argparse import ArgumentParser
from math import hypot
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, ITALIC, REGULAR

W, H = 396, 180
INK, MUTED, STEEL = "#183244", "#455E6A", "#91A6AF"
BLUE, BLUE_LINE, BLUE_INK = "#D9EEF9", "#4384A6", "#25566C"
LILAC, PURPLE, PLUM = "#E4D9F2", "#8D71AF", "#604779"
MINT, GREEN, PINE = "#D4EBDE", "#539578", "#275B46"
AMBER, GOLD, BROWN = "#FFEDBC", "#B68A3F", "#805C1C"
WHITE = "#FFFFFF"


class Art:
    """Vector primitives in page coordinates with the origin at top left."""

    def __init__(self, c):
        self.c = c

    def rect(self, x, y, w, h, r, fill, edge=None, weight=.8):
        self.c.setFillColor(HexColor(fill))
        self.c.setStrokeColor(HexColor(edge or fill))
        self.c.setLineWidth(weight)
        self.c.roundRect(x, H-y-h, w, h, r, fill=1, stroke=int(edge is not None))

    def path(self, commands, color, weight=1, fill=None, dash=None):
        p = self.c.beginPath()
        for op, *coords in commands:
            pts = [H-v if i % 2 else v for i, v in enumerate(coords)]
            if op == "M":
                p.moveTo(*pts)
            elif op == "L":
                p.lineTo(*pts)
            elif op == "C":
                p.curveTo(*pts)
            else:
                p.close()
        self.c.saveState()
        self.c.setLineWidth(weight)
        self.c.setLineJoin(1)
        self.c.setLineCap(1)
        self.c.setStrokeColor(HexColor(color))
        if fill:
            self.c.setFillColor(HexColor(fill))
        if dash:
            self.c.setDash(*dash)
        self.c.drawPath(p, stroke=int(weight > 0), fill=int(fill is not None))
        self.c.restoreState()

    def line(self, x1, y1, x2, y2, edge, weight=.9):
        self.path([("M", x1, y1), ("L", x2, y2)], edge, weight)

    def text(self, x, y, s, size, font=REGULAR, color=INK, center=False):
        self.c.setFillColor(HexColor(color))
        self.c.setFont(font, size)
        draw = self.c.drawCentredString if center else self.c.drawString
        draw(x, H-y, s)

    def head(self, x, y, dx, dy, color, size):
        d = hypot(dx, dy)
        ux, uy = dx/d, dy/d
        bx, by = x-size*ux, y-size*uy
        self.path([("M", x, y), ("L", bx-.55*size*uy, by+.55*size*ux),
                   ("L", bx+.55*size*uy, by-.55*size*ux), ("Z",)], color, 0, color)

    def arrow(self, commands, color=INK, weight=1.2, size=3.7, dash=None):
        x0, y0 = commands[-2][-2:]
        x, y = commands[-1][-2:]
        d = hypot(x-x0, y-y0)
        self.path([*commands[:-1], ("L", x-(x-x0)*size/d, y-(y-y0)*size/d)],
                  color, weight, dash=dash)
        self.head(x, y, x-x0, y-y0, color, size)

    def dot(self, x, y, radius, color):
        self.c.setFillColor(HexColor(color))
        self.c.circle(x, H-y, radius, fill=1, stroke=0)


def panel(a, x, w, title, fill, edge, title_ink, lower):
    y, r, h = 5.0, 4.6, 17.5
    # The top band follows the panel's outer rounded corners.
    a.rect(x, y, w, lower-y, r, WHITE, edge, 1.0)
    a.path([("M", x+.55, y+h), ("L", x+.55, y+r),
            ("C", x+.55, y+2, x+2.2, y+.55, x+r, y+.55),
            ("L", x+w-r, y+.55), ("C", x+w-2.2, y+.55, x+w-.55, y+2, x+w-.55, y+r),
            ("L", x+w-.55, y+h), ("Z",)], fill, 0, fill)
    a.line(x+.45, y+h, x+w-.45, y+h, edge, .65)
    a.text(x+w/2, 17.1, title, 9.5, BOLD, title_ink, True)


def screen_inputs(a):
    panel(a, 8.2, 94.8, "Turn inputs", BLUE, BLUE_LINE, BLUE_INK, 110.8)
    # Two overlapping screens indicate the current image and optional predecessor.
    a.rect(14.6, 31, 17.2, 25, 2.3, "#E9F2F7", "#97B6C6", .7)
    a.rect(18.6, 34.7, 17.2, 25, 2.3, BLUE, BLUE_LINE, 1)
    a.rect(20.9, 38.4, 12.6, 16.7, 1, WHITE, BLUE_LINE, .55)
    a.rect(22.5, 40.6, 9, 4.4, .8, "#A8D9EF")
    a.line(22.5, 47.5, 31.3, 47.5, BLUE_LINE, .8)
    a.line(22.5, 50, 28.5, 50, BLUE_LINE, .8)
    a.line(25.1, 57.4, 29.3, 57.4, BLUE_LINE, .8)
    a.text(40.2, 36.4, "Current screen", 8.0, BOLD)
    a.text(40.2, 48.4, "Prior screen", 7.7)
    a.text(40.2, 58.0, "if available", 7.7, ITALIC, MUTED)
    # Textual inputs are kept visibly distinct from image inputs.
    a.rect(12.5, 67.8, 86.2, 37.2, 2.7, "#F0F5F8", "#B8CCD7", .65)
    x, y = 15, 74
    a.rect(x+2.2, y-2, 12, 16.5, 1.3, "#E3ECF0", STEEL, .6)
    a.rect(x, y, 12, 16.5, 1.3, WHITE, "#678393", .8)
    for i, ln in enumerate((6.8, 5, 6.2)):
        a.line(x+2.1, y+4+i*3.1, x+2.1+ln, y+4+i*3.1, "#678393", .65)
    a.text(34.5, 76.6, "Task context", 8.1, BOLD)
    a.text(34.5, 87.7, "Goal and history", 7.65)
    a.text(34.5, 98.3, "User revisions", 7.65)


def decision_graph(a):
    panel(a, 116, 158.3, "Default adapter (LangGraph)", "#625486", PURPLE, WHITE, 110.8)
    # Distinct algorithm stages: inference emits a candidate, then checks map
    # pointers to screenshot coordinates and validate the typed command.
    a.rect(122.4, 35.3, 59.7, 43.7, 3.1, "#F3EBF9", PURPLE, .85)
    a.rect(195.4, 35.3, 72.7, 43.7, 3.1, "#EEF5F1", GREEN, .85)
    a.text(152.25, 46.8, "Model call", 8.05, BOLD, PLUM, True)
    a.line(122.9, 51.5, 181.6, 51.5, "#C6B3D7", .6)
    a.text(152.25, 61.8, "One command", 7.75, REGULAR, INK, True)
    a.text(152.25, 72.5, "+ progress text", 7.75, REGULAR, INK, True)

    a.text(231.75, 46.8, "Check output", 8.05, BOLD, PINE, True)
    a.line(195.9, 51.5, 267.6, 51.5, "#B9D2C4", .6)
    a.text(231.75, 61.8, "Map coordinates", 7.75, REGULAR, INK, True)
    a.text(231.75, 72.5, "Pydantic schema", 7.75, REGULAR, INK, True)

    a.arrow([("M", 182.1, 57.4), ("L", 194.9, 57.4)])
    # Report validation errors to the same model, bounded to one extra try.
    a.arrow([("M", 233.5, 79.5), ("L", 233.5, 91.9),
             ("C", 233.5, 94.4, 232.4, 95.7, 229.8, 95.7),
             ("L", 156, 95.7), ("C", 153.5, 95.7, 152.2, 94.4, 152.2, 91.9),
             ("L", 152.2, 79.5)], BROWN, 1.05, 3.3, dash=(2.2, 1.5))
    a.rect(153.9, 89.6, 77.8, 12.1, 4, AMBER, GOLD, .7)
    a.text(192.8, 98.25, "One retry if invalid", 7.8, BOLD, BROWN, True)


def android(a):
    panel(a, 287.8, 98.5, "Android dispatch", MINT, GREEN, PINE, 110.8)
    # The dataflow forks. Only the action leg joins the automatic return rail.
    a.rect(302.4, 31.7, 79.6, 29.5, 3.2, "#E0F0E6", GREEN, .9)
    a.rect(302.4, 71.3, 79.6, 29.8, 3.2, "#FFF2D0", GOLD, .9)
    a.arrow([("M", 279.6, 57.4), ("L", 294.5, 57.4), ("L", 294.5, 46.7),
             ("L", 301.9, 46.7)], INK, 1.15, 3.2)
    a.arrow([("M", 294.5, 57.4), ("L", 294.5, 86.3), ("L", 301.9, 86.3)],
            INK, 1.15, 3.2)
    a.dot(294.5, 57.4, 1.35, INK)

    a.path([("M", 307.0, 39), ("L", 318.8, 45.5), ("L", 313.9, 46.7),
            ("L", 316.8, 52), ("L", 314.7, 53.2), ("L", 311.9, 47.9),
            ("L", 309, 51.6), ("Z",)], PINE, .75, "#B1DAC1")
    a.text(322, 43.8, "Run action", 8.15, BOLD, PINE)
    a.text(322, 54.3, "Tap, type, swipe", 7.5)
    a.path([("M", 308.6, 78.8), ("L", 317.4, 78.8), ("C", 318.5, 78.8, 319, 79.5, 319, 80.5),
            ("L", 319, 87), ("C", 319, 88.1, 318.4, 88.8, 317.4, 88.8), ("L", 312.8, 88.8),
            ("L", 309, 92.6), ("L", 309, 88.8), ("L", 308.6, 88.8),
            ("C", 307.5, 88.8, 307, 88, 307, 87), ("L", 307, 80.5),
            ("C", 307, 79.5, 307.5, 78.8, 308.6, 78.8), ("Z",)], BROWN, .7, AMBER)
    for x in (309.8, 313, 316.2):
        a.dot(x, 83.7, .65, BROWN)
    a.text(322, 83.3, "Prompt user", 8.15, BOLD, BROWN)
    a.text(322, 94.1, "Ask or hand off", 7.5)


def feedback(a):
    # Route directly to the screen, with its own boundary openings.
    a.rect(385.65, 43.4, 1.4, 6.7, 0, WHITE)
    a.rect(7.45, 42.6, 1.5, 7.5, 0, WHITE)
    a.arrow([("M", 382.4, 46.7), ("L", 388.4, 46.7),
             ("C", 391.4, 46.7, 392.9, 48.1, 392.9, 51.2), ("L", 392.9, 127.7),
             ("C", 392.9, 130.8, 391.5, 132.4, 388.4, 132.4), ("L", 7.9, 132.4),
             ("C", 4.75, 132.4, 3.1, 130.8, 3.1, 127.7), ("L", 3.1, 50.9),
             ("C", 3.1, 47.8, 4.6, 46.4, 7.6, 46.4), ("L", 14.2, 46.4)],
            BLUE_INK, 1.7, 3.8)
    a.head(96.3, 132.4, -1, 0, BLUE_INK, 4.3)
    a.text(56.1, 125.6, "Next observation", 8.55, BOLD, BLUE_INK)
    a.text(129.2, 125.6, "After action acknowledgement, if the task is still running.",
           8.1, REGULAR, BLUE_INK)


def support(a):
    # A slim shared support band distinguishes controls and storage from actions.
    a.rect(8.2, 142.5, 378.1, 33.1, 3.6, "#F4F7F8", STEEL, .75)
    a.line(194.5, 147.4, 194.5, 170.4, "#B1C2CA", .7)
    a.rect(15.2, 150, 17.8, 17.8, 4.2, AMBER, GOLD, .8)
    for x in (21.0, 25.3):
        a.rect(x, 154.0, 1.9, 9.8, .65, BROWN)
    a.text(38.3, 155.9, "User control", 8.45, BOLD)
    a.text(38.3, 166.8, "Pause, revise the task or answer a prompt.", 7.65)
    for off in (4.1, 2.0, 0):
        a.rect(202.2, 150.5+off, 17, 13.2, 1.7, WHITE if off else BLUE, BLUE_LINE, .75)
    a.line(205.5, 154.8, 215.9, 154.8, BLUE_LINE, .75)
    a.line(205.5, 158.1, 213.4, 158.1, BLUE_LINE, .75)
    a.text(225.9, 155.9, "File-backed records", 8.45, BOLD)
    a.text(225.9, 166.8, "Turn memory and dialogue support review.", 7.65)


def render(output):
    """Write a single vector PDF page at the paper's final column width."""
    c = Canvas(str(output) if isinstance(output, Path) else output, pagesize=(W, H),
               pageCompression=1, invariant=1, initialFontName=REGULAR)
    c.setTitle("Screen-Agent execution turn")
    a = Art(c)
    screen_inputs(a)
    decision_graph(a)
    android(a)
    for x in (103, 116, 274.3, 287.8):
        a.rect(x-.75, 53.5, 1.5, 7.7, 0, WHITE)
    a.arrow([("M", 98.6, 57.4), ("L", 122, 57.4)])
    a.path([("M", 268.4, 57.4), ("L", 294.5, 57.4)], INK, 1.2)
    a.rect(268.6, 45.5, 24.8, 9.3, 0, WHITE)
    a.text(281, 52.6, "Valid", 7.3, BOLD, PINE, True)
    feedback(a)
    support(a)
    c.showPage()
    c.save()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("turn-loop.pdf"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(args.output)
