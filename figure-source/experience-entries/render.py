"""Rebuild the two slide 14 experience-library excerpts with English glosses.

The two PNGs are pixel crops from ppt/media/image20.png (928 x 763) in the
team presentation. Crop boxes (left, top, right, bottom), measured from its
upper left, are (4, 193, 633, 212) and (4, 611, 528, 630). No text was
replaced. The bracketed integers belong to the source image.
"""
from argparse import ArgumentParser
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER.parent))
from diagram_fonts import BOLD, REGULAR

W, H = 396, 94
INK = "#183244"


def panel(c, bottom, title, gloss, crop, image_width, accent, tint):
    c.setStrokeColor(HexColor(accent))
    c.setFillColor(HexColor(tint))
    c.setLineWidth(.7)
    c.roundRect(1.5, bottom, 393, 43, 3.8, stroke=1, fill=1)
    c.setFillColor(HexColor(accent))
    c.setFont(BOLD, 9.1)
    c.drawString(9, bottom + 31.5, title)
    c.setFont(REGULAR, 8.55)
    c.setFillColor(HexColor(INK))
    c.drawString(9, bottom + 20.2, gloss)

    # Paint a common dark strip behind both native-resolution screenshot crops.
    scale = .60
    c.setFillColor(HexColor("#121315"))
    c.roundRect(8, bottom + 3.2, 380, 14.2, 1.5, stroke=0, fill=1)
    c.drawImage(str(FOLDER / "assets" / crop), 9.6, bottom + 4.5,
                width=image_width * scale, height=19 * scale, mask="auto")


def render(output):
    c = Canvas(str(output), pagesize=(W, H), invariant=True)
    c.setTitle("Two entries from the Screen-Agent experience library")
    c.setAuthor("Screen-Agent project team")
    panel(c, 49, "Reusable procedure",
          "A result may be off-screen. Scroll before tapping to avoid selecting an adjacent item.",
          "procedure.png", 629, "#594579", "#F4F0F9")
    panel(c, 2, "Device-specific fact",
          "In the Settings app, searching for a feature by name opens its settings page.",
          "device-fact.png", 524, "#275947", "#EEF6F0")
    c.save()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=Path("experience-entries.pdf"))
    render(parser.parse_args().output)
