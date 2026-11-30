"""Draw the Screen-Agent deployment architecture as a single vector PDF."""

from argparse import ArgumentParser
from math import atan2, cos, sin
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, REGULAR


WIDTH, HEIGHT = 396, 204
INK, SECONDARY, STEEL = "#183244", "#486270", "#91A6AF"
WHITE = "#FFFFFF"
BLUE, BLUE_EDGE = "#E5F3FB", "#277FA6"
LILAC, LILAC_EDGE = "#EEE8F8", "#7961A2"
MINT, MINT_EDGE = "#E3F2E9", "#3D826A"
HONEY, HONEY_EDGE = "#FFF2C8", "#BC8A27"
PEACH, PEACH_EDGE = "#FDE4CA", "#CC762E"


class Figure:
    """Drawing primitives use points measured from the top-left of the page."""

    def __init__(self, path):
        self.c = Canvas(str(path), pagesize=(WIDTH, HEIGHT), invariant=True)
        self.c.setTitle("Screen-Agent technology stack")
        self.c.setAuthor("Screen-Agent project team")
        self.c.translate(0, HEIGHT)
        self.c.scale(1, -1)
        self.c.setLineJoin(1)
        self.c.setLineCap(1)

    def style(self, fill, edge, width=0.8):
        if fill:
            self.c.setFillColor(HexColor(fill))
        if edge:
            self.c.setStrokeColor(HexColor(edge))
        self.c.setLineWidth(width)

    def rect(self, x, y, w, h, fill, edge=None, r=0, width=0.8):
        self.style(fill, edge, width)
        self.c.roundRect(x, y, w, h, r, fill=bool(fill), stroke=bool(edge))

    def ellipse(self, x, y, w, h, fill, edge=None, width=0.8):
        self.style(fill, edge, width)
        self.c.ellipse(x, y, x + w, y + h, fill=bool(fill), stroke=bool(edge))

    def path(self, commands, fill=None, edge=None, width=0.8):
        self.style(fill, edge, width)
        p = self.c.beginPath()
        operators = {"M": p.moveTo, "L": p.lineTo, "C": p.curveTo, "Z": p.close}
        for operator, *coords in commands:
            operators[operator](*coords)
        self.c.drawPath(p, fill=bool(fill), stroke=bool(edge))

    def line(self, points, color=INK, width=0.9, dash=None):
        self.c.saveState()
        if dash:
            self.c.setDash(dash)
        self.path([("M", *points[0])] + [("L", *p) for p in points[1:]],
                  edge=color, width=width)
        self.c.restoreState()

    def text(self, x, baseline, content, size=8, font=REGULAR, color=INK, center=False):
        self.c.saveState()
        self.c.translate(x, baseline)
        self.c.scale(1, -1)
        self.c.setFont(font, size)
        self.c.setFillColor(HexColor(color))
        writer = self.c.drawCentredString if center else self.c.drawString
        writer(0, 0, content)
        self.c.restoreState()

    def head(self, x, y, angle, color, length=3.8, halfwidth=1.95):
        dx, dy = cos(angle), sin(angle)
        base_x, base_y = x - length * dx, y - length * dy
        self.path([("M", x, y),
                   ("L", base_x - halfwidth * dy, base_y + halfwidth * dx),
                   ("L", base_x + halfwidth * dy, base_y - halfwidth * dx),
                   ("Z",)], fill=color)

    def arrow(self, x1, y1, x2, y2, *, both=False, dash=None, color=INK, width=0.95):
        angle = atan2(y2 - y1, x2 - x1)
        self.line([(x1, y1), (x2, y2)], color, width, dash)
        self.head(x2, y2, angle, color)
        if both:
            self.head(x1, y1, atan2(y1 - y2, x1 - x2), color)


def smartphone(f, x, y):
    """A phone displaying a route, a destination pin and the floating pause control."""
    f.c.saveState()
    f.c.translate(x, y)
    f.rect(0, 0, 33, 69, INK, INK, r=4.8, width=0.8)
    f.rect(2.2, 2.2, 28.6, 64.6, "#F6F7ED", None, r=3.4)
    # A few city blocks make the screenshot recognizable at actual paper size.
    f.path([("M", 2.5, 20), ("L", 7, 10), ("L", 19, 13), ("L", 14, 24),
            ("L", 2.5, 22), ("Z",)], fill="#CAE5D5")
    f.path([("M", 19, 40), ("L", 23, 29), ("L", 30, 32),
            ("L", 30, 43), ("Z",)], fill="#D3E7D6")
    for points in [[(3, 15), (30, 23)], [(3, 32), (29, 40)],
                   [(9, 48), (20, 24), (25, 8)]]:
        f.line(points, WHITE, 2.3)
    f.line([(8, 40), (11, 31), (18, 32), (22, 21)], BLUE_EDGE, 1.7)
    f.ellipse(5.8, 37.8, 4.4, 4.4, BLUE_EDGE, WHITE, 0.7)
    f.path([("M", 22, 23), ("C", 21, 21, 18.7, 18, 18.7, 16.9),
            ("C", 18.7, 12.5, 25.3, 12.5, 25.3, 16.9),
            ("C", 25.3, 18.6, 23.3, 21.3, 22, 23), ("Z",)], fill=PEACH_EDGE)
    f.ellipse(20.9, 15.6, 2.2, 2.2, WHITE)
    f.rect(10.5, 2, 12, 2.4, INK, r=1.2)
    f.rect(4.2, 46.9, 24.6, 12.8, BLUE, BLUE_EDGE, r=2.5, width=0.7)
    f.ellipse(6.8, 49.2, 7.8, 7.8, BLUE_EDGE)
    for bar in (9, 11.5):
        f.rect(bar, 51.2, 1.1, 3.8, WHITE, r=0.2)
    f.line([(17, 51.7), (25.5, 51.7)], BLUE_EDGE, 1.05)
    f.line([(17, 54.9), (23.2, 54.9)], BLUE_EDGE, 0.8)
    f.line([(12.2, 63.7), (20.8, 63.7)], SECONDARY, 1.15)
    f.c.restoreState()


def map_icon(f, x, y):
    f.c.saveState()
    f.c.translate(x, y)
    f.rect(0, 0, 17, 16, BLUE, BLUE_EDGE, r=3, width=0.75)
    f.line([(2, 10), (6, 9), (10, 4), (15, 2)], WHITE, 2)
    f.path([("M", 3.4, 10.6), ("L", 13.8, 3.0), ("L", 10, 13.8),
            ("L", 8.0, 9.5), ("Z",)], fill=BLUE_EDGE)
    f.c.restoreState()


def chat_icon(f, x, y):
    f.c.saveState()
    f.c.translate(x, y)
    f.rect(0, 0, 17, 16, MINT, MINT_EDGE, r=3, width=0.75)
    f.path([("M", 3.5, 5.4), ("C", 3.7, 2.6, 10.2, 2.2, 11.3, 5.0),
            ("C", 12.5, 8.2, 9.1, 9.6, 6.4, 9.1),
            ("L", 3.6, 10.4), ("L", 4.3, 8.3), ("C", 3.5, 7.5, 3.2, 6.4, 3.5, 5.4),
            ("Z",)], fill=MINT_EDGE)
    f.ellipse(7, 6.8, 7.9, 5.8, WHITE, MINT_EDGE, 0.7)
    f.line([(10, 9.5), (12.3, 9.5)], MINT_EDGE, 0.65)
    f.c.restoreState()


def mail_icon(f, x, y):
    f.rect(x, y, 17, 16, HONEY, HONEY_EDGE, r=3, width=0.75)
    f.rect(x + 2.5, y + 4, 12, 8.3, WHITE, HONEY_EDGE, r=0.6)
    f.line([(x + 3.1, y + 4.6), (x + 8.5, y + 8.8), (x + 13.9, y + 4.6)], HONEY_EDGE, 0.9)


def graph_icon(f, x, y):
    pts = [(x + 2, y + 9), (x + 7.8, y + 3), (x + 13.8, y + 9), (x + 7.8, y + 15)]
    f.line([*pts, pts[0]], LILAC_EDGE, 1)
    for px, py in pts:
        f.ellipse(px - 1.95, py - 1.95, 3.9, 3.9, WHITE, LILAC_EDGE, 1)


def schema_icon(f, x, y):
    f.rect(x + 2.2, y, 11.5, 15.4, WHITE, BLUE_EDGE, r=1.4)
    f.line([(x + 5.1, y + 4), (x + 10.6, y + 4)], BLUE_EDGE, 0.8)
    f.line([(x + 5, y + 9.4), (x + 7.1, y + 11.6), (x + 11, y + 7.7)], BLUE_EDGE, 1.2)


def memory_icon(f, x, y):
    """A file folder and stacked pages represent the on-disk turn records."""
    f.rect(x + 1, y + 3, 23, 14, HONEY, HONEY_EDGE, r=1.3)
    f.rect(x + 2.7, y + 0.5, 15.2, 14, WHITE, HONEY_EDGE, r=0.8)
    f.rect(x + 6, y + 2, 15.8, 13.5, WHITE, HONEY_EDGE, r=0.8)
    f.line([(x + 9, y + 4.8), (x + 18.7, y + 4.8)], HONEY_EDGE, 0.7)
    f.path([("M", x, y + 7.0), ("L", x + 9, y + 7.0), ("L", x + 11.1, y + 9.4),
            ("L", x + 25, y + 9.4), ("L", x + 23.2, y + 18.7),
            ("L", x + 2.2, y + 18.7), ("Z",)], fill="#FFD783", edge=HONEY_EDGE)


def glyph(f, draw, x, y, scale=1):
    f.c.saveState()
    f.c.translate(x, y)
    f.c.scale(scale, scale)
    draw(f, 0, 0)
    f.c.restoreState()


def enclosure(f, x, y, w, h, band, border, body, *, title, tab_width, subtitle=None, symbol=None):
    """A section band identifies the deployment boundary; the inset nodes are modules."""
    f.rect(x, y, w, h, body, border, r=5.1, width=1.15)
    f.path([("M", x + 5, y), ("L", x + tab_width - 6, y),
            ("L", x + tab_width, y + 8.2), ("L", x + tab_width - 6, y + 16.3),
            ("L", x + 0.55, y + 16.3), ("L", x + 0.55, y + 4.8),
            ("C", x + 0.55, y + 2, x + 2.6, y + 0.55, x + 5, y), ("Z",)], fill=band)
    if symbol:
        symbol(f, x + 7, y + 2.5)
    f.text(x + (25 if symbol else 7), y + 11.95, title, 10.4, BOLD, WHITE)
    if subtitle:
        f.text(x + tab_width + 6, y + 11.9, subtitle, 8.7, BOLD, band)


def phone_mark(f, x, y):
    f.rect(x + 2.5, y, 7.3, 11, None, WHITE, r=1.6, width=1)
    f.line([(x + 5, y + 9), (x + 7.3, y + 9)], WHITE, 0.8)


def rack_mark(f, x, y):
    for y0 in (y + 0.6, y + 6.2):
        f.rect(x, y0, 13, 4.4, None, WHITE, r=1, width=0.85)
        f.ellipse(x + 2.2, y0 + 1.4, 1.4, 1.4, WHITE)
        f.line([(x + 8, y0 + 2), (x + 10.8, y0 + 2)], WHITE, 0.75)


def cloud_mark(f, x, y):
    f.path([("M", x + 3.2, y + 10), ("C", x - 0.7, y + 10, x - 0.8, y + 4.8,
            x + 3.0, y + 4.4), ("C", x + 4, y - 0.4, x + 10.3, y - 0.4,
            x + 11.6, y + 4.1), ("C", x + 16.5, y + 3.4, x + 16.8, y + 10,
            x + 12, y + 10), ("Z",)], edge=WHITE, width=1.05)


def qr_icon(f, x, y):
    for dx, dy in [(0, 0), (5.5, 0), (0, 5.5)]:
        f.rect(x + dx, y + dy, 4.2, 4.2, WHITE, BLUE_EDGE, width=.65)
        f.rect(x + dx + 1.3, y + dy + 1.3, 1.6, 1.6, BLUE_EDGE)
    f.line([(x + 5.8, y + 6), (x + 8, y + 6), (x + 8, y + 9.2),
            (x + 9.6, y + 9.2)], BLUE_EDGE, 1)


def capture_icon(f, x, y):
    for cx, cy, dx, dy in [(x, y, 1, 1), (x + 10, y, -1, 1),
                           (x, y + 8.5, 1, -1), (x + 10, y + 8.5, -1, -1)]:
        f.line([(cx, cy + dy*2.3), (cx, cy), (cx + dx*2.4, cy)], BLUE_EDGE, 1)
    f.rect(x + 2.7, y + 2.6, 4.6, 3.3, BLUE_EDGE, r=.6)


def overlay(f):
    f.rect(280, 23, 107.3, 48.6, "#FFF2CF", "#C49A41", r=3.6, width=.9)
    f.text(286, 33.3, "Floating overlay", 9.25, BOLD)
    f.rect(285, 37.3, 97.4, 29.5, WHITE, "#D5B56C", r=3.2)
    for separator in (316.8, 348.7):
        f.line([(separator, 42), (separator, 62.8)], "#E8DABB", .7)
    # Three controls correspond to actions available to the user in the overlay.
    for bar in (298.2, 302):
        f.rect(bar, 42.4, 2.15, 7.5, "#97691F", r=.45)
    f.path([("M", 329.4, 48.3), ("L", 336.1, 41.6), ("L", 338.3, 43.9),
            ("L", 331.7, 50.5), ("L", 328.9, 51.3), ("Z",)], fill="#F8CB71", edge="#9B6A26")
    f.path([("M", 360.5, 42.5), ("L", 371.1, 42.5), ("L", 371.1, 48.5),
            ("L", 365.8, 48.5), ("L", 362.8, 51), ("L", 363.2, 48.5),
            ("L", 360.5, 48.5), ("Z",)], fill=HONEY, edge="#936921")
    for x, label in [(300.9, "Pause"), (332.9, "Revise"), (365.9, "Answer")]:
        f.text(x, 61.5, label, 7.8, color=INK, center=True)


def android(f):
    enclosure(f, 2, 2.8, 392, 75, "#255F80", "#527F96", "#E9F4F9",
              title="Android device", tab_width=112, subtitle="Kotlin client", symbol=phone_mark)
    f.rect(8.5, 23, 91.3, 48.6, "#F7FBFD", "#91ADBD", r=3.6, width=.9)
    f.text(14, 33.3, "Foreground apps", 9.25, BOLD)
    glyph(f, smartphone, 16.3, 36.7, .45)
    for y, label, icon in [(39.1, "Amap", map_icon), (49.1, "WeChat", chat_icon),
                           (59.1, "Mail", mail_icon)]:
        glyph(f, icon, 39, y, .51)
        f.text(52.6, y + 7.5, label, 7.85, color=INK)

    # The two directions represent different interactions with the foreground app.
    f.text(117, 35.7, "Screen", 7.4, color=SECONDARY, center=True)
    f.arrow(100.4, 40.1, 133.1, 40.1, color=BLUE_EDGE, width=1.05)
    f.arrow(133.1, 54.7, 100.4, 54.7, color="#346B56", width=1.05)
    f.text(117, 65.4, "Gesture", 7.4, color=SECONDARY, center=True)

    f.rect(133.5, 23, 133.3, 48.6, "#CDE6F2", "#6998AF", r=3.6, width=.9)
    f.text(139, 33.3, "Capture and execution", 9.25, BOLD)
    for y, title, icon in [(36.7, "Accessibility service", capture_icon),
                           (53.2, "ZXing QR scanner", qr_icon)]:
        f.rect(138.5, y, 123.3, 14.3, "#F9FDFF", "#8BB1C4", r=2.6, width=.65)
        glyph(f, icon, 143, y + 3.1, .83)
        f.text(157.4, y + 10.3, title, 8.25, BOLD)
    overlay(f)


def interface(f):
    """A dashed HTTP channel and opposed solid WebSocket channels meet backend ports."""
    http, wire = "#5E707B", "#3A6C8B"
    f.rect(3.5, 85.6, 82.8, 23, "#F2F5F6", "#A7B6BD", r=3.5, width=.75)
    f.rect(92, 85.6, 161.5, 23, "#F0F5FA", "#8BA7B9", r=3.5, width=.75)
    f.text(22.5, 94.5, "HTTP", 8.25, BOLD, http)
    f.text(22.5, 104.8, "Speech / records", 7.65, color=INK)
    f.text(109.3, 94.5, "WebSocket", 8.25, BOLD, wire)
    f.text(109.3, 104.8, "Task + screen", 7.65)
    f.text(175.1, 104.8, "Action + progress", 7.65)

    for x, start, end, color, dash, both in [
        (13.6, 79.1, 114.5, http, [2.1, 1.7], True),
        (100.3, 79.1, 114.5, BLUE_EDGE, None, False),
        (245.3, 114.5, 79.1, "#347656", None, False),
    ]:
        f.arrow(x, start, x, end, color=color, width=1, dash=dash, both=both)


def backend(f):
    enclosure(f, 2, 116.5, 252.5, 85.1, "#625486", "#8B7DA7", "#F0EDF6",
              title="Agent backend", tab_width=114, subtitle="Python / FastAPI", symbol=rack_mark)
    f.rect(8.5, 139.5, 68.4, 56.3, "#FFF2CD", "#BD9641", r=3.6, width=.85)
    glyph(f, memory_icon, 12.1, 144.5, .55)
    f.text(29.1, 149.8, "File-backed", 8.05, BOLD)
    f.text(29.1, 158.8, "memory", 8.05, BOLD)
    f.line([(13.8, 164.3), (71.6, 164.3)], "#DBC17E", width=.7)
    f.text(15, 176.8, "Turn state", 8, color=INK)
    f.text(15, 188.2, "Dialogue records", 7.6, color=INK)
    f.arrow(77.8, 171.6, 87.4, 171.6, color="#8C6B2A", both=True, width=.85)

    f.rect(88.6, 139.5, 159.2, 56.3, "#DFD8EF", "#9A88B5", r=3.6, width=.85)
    f.text(94.7, 149.8, "Decision loop", 9.25, BOLD)
    f.rect(94.1, 154.5, 66.2, 35.5, "#F9F6FF", "#9F8ABD", r=3)
    f.rect(175.8, 154.5, 66.8, 35.5, "#EBF6F0", "#7FA58F", r=3)
    glyph(f, graph_icon, 98, 160, .72)
    f.text(111.2, 168.8, "LangGraph", 8.3, BOLD)
    f.text(127.2, 182.3, "Select action", 7.8, center=True)
    f.arrow(161.2, 172.2, 174.8, 172.2, color="#625486", width=1.0)
    glyph(f, schema_icon, 180.3, 159.8, .79)
    f.text(194, 168.8, "Pydantic", 8.3, BOLD)
    f.text(209, 182.3, "Check command", 7.8, center=True)


def vision(f, x, y):
    f.path([("M", x, y+6), ("C", x+4, y-1, x+12, y-1, x+16, y+6),
            ("C", x+12, y+13, x+4, y+13, x, y+6), ("Z",)], fill=WHITE,
           edge=LILAC_EDGE, width=1.05)
    f.ellipse(x+5.4, y+3.4, 5.2, 5.2, LILAC_EDGE)


def microphone(f, x, y):
    f.rect(x+4, y, 5.8, 9.1, "#D98B50", "#985823", r=2.9, width=.75)
    f.path([("M", x+1.5, y+5.7), ("C", x+1.4, y+13, x+12.3, y+13, x+12.4, y+5.7)],
           edge="#985823", width=.93)
    f.line([(x+6.9, y+11.7), (x+6.9, y+14.3)], "#985823")
    f.line([(x+3.9, y+14.3), (x+9.9, y+14.3)], "#985823")


def speaker(f, x, y):
    f.path([("M", x, y+4.4), ("L", x+3, y+4.4), ("L", x+7.8, y+.5),
            ("L", x+7.8, y+13.7), ("L", x+3, y+9.9), ("L", x, y+9.9), ("Z",)],
           fill="#B3DDC8", edge=MINT_EDGE, width=1.0)
    for offset in (0, 3):
        f.path([("M", x+9.8+offset, y+4-offset*.45),
                ("C", x+12.4+offset, y+6, x+12.4+offset, y+8.5,
                 x+9.8+offset, y+10.4+offset*.45)], edge=MINT_EDGE, width=1)


def model_services(f):
    enclosure(f, 269.5, 85.1, 124.5, 116.5, "#34745F", "#689781", "#EBF4EF",
              title="Model services", tab_width=108, symbol=cloud_mark)
    for y, label, role, icon, fill, edge in [
        (105.6, "DeepSeek", "Vision decisions", vision, "#ECE6F7", "#A896BE"),
        (136.1, "Qwen ASR", "Speech to text", microphone, "#FFEBDA", "#C79E7D"),
        (166.6, "CosyVoice TTS", "Text to speech", speaker, "#DDF1E6", "#8BB49C"),
    ]:
        f.rect(282.6, y, 105, 26.7, fill, edge, r=3.2, width=.8)
        glyph(f, icon, 287.3, y + 6.5, .87)
        f.text(306, y + 11.3, label, 8.9, BOLD)
        f.text(306, y + 21.4, role, 7.85)
    # The backend calls external services. The shared branch is outside the model nodes.
    trunk_x = 275.3
    f.line([(trunk_x, 119), (trunk_x, 180)], "#48735E", .85)
    for y in (119, 149.5, 180):
        f.arrow(trunk_x, y, 282.1, y, color="#48735E", width=.85)
    f.line([(255.2, 162.8), (trunk_x, 162.8)], "#48735E", width=.95)
    f.ellipse(trunk_x-1.45, 161.35, 2.9, 2.9, "#48735E")


def render(path):
    figure = Figure(path)
    android(figure)
    backend(figure)
    interface(figure)
    model_services(figure)
    figure.c.showPage()
    figure.c.save()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=Path("stack.pdf"))
    render(parser.parse_args().output)
