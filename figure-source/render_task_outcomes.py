"""Render five independent task flows from the report's sanitized video crops."""

from argparse import ArgumentParser
from pathlib import Path

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, REGULAR
from render_stack import Figure, enclosure

ROOT = Path(__file__).resolve().parent
VIDEO = ROOT / "video-sequences" / "assets"
SHARE = ROOT / "revised-share" / "assets"
WIDTH, HEIGHT = 396, 199
BLUE = ("#266883", "#82A6B6", "#F2F8FB")
GREEN = ("#306B55", "#8BAF9D", "#F2F8F4")
GOLD = ("#855B24", "#B59B70", "#FBF7EF")
VIOLET = ("#665085", "#A197B3", "#F7F4FA")
SLATE = ("#336B76", "#81A6A9", "#F0F7F7")
INK, MUTED = "#1D3440", "#42575F"


class OutcomeFigure(Figure):
    def __init__(self, output):
        self.c = Canvas(str(output), pagesize=(WIDTH, HEIGHT), invariant=True, pageCompression=1)
        self.c.setTitle("Five Android task outcomes in the recorded demonstration")
        self.c.setAuthor("Screen-Agent project team")
        self.c.translate(0, HEIGHT)
        self.c.scale(1, -1)
        self.c.setLineJoin(1)
        self.c.setLineCap(1)

    def screenshot(self, source, bounds, x, y, max_width, max_height):
        """Preserve the selected region, its orientation and the original redactions."""
        with Image.open(source) as original:
            region = original.crop(bounds) if bounds else original.copy()
        ratio = min(max_width / region.width, max_height / region.height)
        width, height = region.width * ratio, region.height * ratio
        left = x + (max_width - width) / 2
        top = y + (max_height - height) / 2
        self.c.saveState()
        self.c.translate(left, top + height)
        self.c.scale(1, -1)
        self.c.drawImage(ImageReader(region), 0, 0, width, height)
        self.c.restoreState()
        self.rect(left, top, width, height, None, "#A6B4B9", width=.5)


def heading(f, x, y, width, height, title, meta, colors):
    ink, edge, tint = colors
    tab_width = stringWidth(title, BOLD, 10.4) + 17
    enclosure(f, x, y, width, height, ink, edge, tint, title=title, tab_width=tab_width)
    meta_left = x + width - 6 - stringWidth(meta, REGULAR, 8)
    f.text(meta_left, y + 11.8, meta, 8, REGULAR, MUTED)


def endpoint(f, x, title, time, colors, action, source, bounds, result):
    y, width, height = 1.25, 127, 89.5
    heading(f, x, y, width, height, title, time, colors)
    f.text(x+16.7, y+27.3, action[0], 8.65, REGULAR, INK)
    f.text(x+16.7, y+37.4, action[1], 8.65, REGULAR, INK)
    # A small branch leads from the operative step into the observed screen.
    f.ellipse(x+7.3, y+22.7, 3.8, 3.8, colors[0])
    f.line([(x+9.2, y+26.5), (x+9.2, y+56)], colors[0], .92)
    f.arrow(x+9.2, y+56, x+16.2, y+56, color=colors[0], width=.92)
    f.screenshot(source, bounds, x+18.5, y+41.5, width-24, 30)
    f.text(x+width/2, y+83, result, 8.85, BOLD, colors[0], center=True)


def paired_case(f, x, title, app, colors, panels):
    y, width, height = 97.5, 193.4, 100
    heading(f, x, y, width, height, title, app, colors)
    image_width = 80.5
    for index, (time, source, bounds, explanation) in enumerate(panels):
        left = x + (6.5 if index == 0 else 106.5)
        f.text(left+image_width/2, y+26.2, time, 7.95, REGULAR, MUTED, center=True)
        f.screenshot(source, bounds, left, y+30.3, image_width, 42)
        for line_number, words in enumerate(explanation):
            f.text(left+image_width/2, y+83.1+10.1*line_number, words,
                   8.55, BOLD if line_number == 0 else REGULAR, INK, center=True)
    f.arrow(x+90.5, y+51.4, x+103.5, y+51.4, color=colors[0], width=1.05)


def render(output):
    f = OutcomeFigure(output)
    endpoint(f, 1.2, "QR to email", "00:31.0", BLUE, ("Scan the link and fill", "the addressed draft."),
             VIDEO/"email-dispatch.png", (72, 192, 258, 257), "Mail reports “Sending…”")
    endpoint(f, 134.5, "Navigation", "00:51.0", GREEN, ("Choose Guangzhou", "Municipal Government."),
             VIDEO/"nav-guidance.png", (14, 8, 329, 108), "Turn guidance starts")
    endpoint(f, 267.8, "Transfer", "01:34.0", GOLD, ("Hand over to the user", "for private PIN entry."),
             VIDEO/"pay-pending.png", (48, 37, 278, 172), "¥1 awaits receipt")

    paired_case(f, 1.2, "Revise a share", "Bilibili to WeChat", VIOLET, [
        ("01:07.0", SHARE/"revised-instruction.png", (4, 95, 349, 180),
         ("Switch course.", "Add “Study hard.”")),
        ("01:25.0", SHARE/"chat-card-note.png", None,
         ("Course card and note", "in the sender’s chat.")),
    ])
    paired_case(f, 201.4, "Stop a Wi-Fi change", "Android settings", SLATE, [
        ("02:14.0", VIDEO/"wifi-setting.png", (166, 52, 321, 127),
         ("Task interrupted.", "Wi-Fi is still on.")),
        ("02:15.0", VIDEO/"wifi-summary.png", (48, 254, 318, 327),
         ("Closing summary", "says Wi-Fi is still on.")),
    ])
    f.c.showPage()
    f.c.save()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT.parent/"figures/task-outcomes.pdf")
    render(parser.parse_args().output)
