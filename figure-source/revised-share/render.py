"""Draw the revised Bilibili-to-WeChat share from two cropped video frames."""

import argparse
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
WIDTH = 396
HEIGHT = 191
TEAL = HexColor("#12675f")
INK = HexColor("#203532")
GRAY = HexColor("#455954")
EDGE = HexColor("#c2d2cd")

PANELS = [
    ("01:07.0", "Amended instruction", "revised-instruction",
     ("Switch the course to deep learning", "and tell the contact to study hard.")),
    ("01:25.0", "Sender's conversation", "chat-card-note",
     ("A Bilibili card appears above the outgoing", "message meaning “Study hard.”")),
]


def render(output_dir):
    canvas = Canvas(str(output_dir / "revised-share-detail.pdf"),
                    pagesize=(WIDTH, HEIGHT), pageCompression=1, invariant=1)
    canvas.setTitle("A revised share in the sender's conversation")
    panel_width = 192
    for idx, (stamp, title, name, lines) in enumerate(PANELS):
        x = idx * 204
        canvas.setFillColor(TEAL)
        canvas.setFont("Helvetica-Bold", 8.7)
        canvas.drawString(x, HEIGHT - 9, stamp)
        canvas.setStrokeColor(EDGE)
        canvas.setLineWidth(0.7)
        canvas.line(x + 44, HEIGHT - 6, x + panel_width, HEIGHT - 6)
        canvas.setFillColor(INK)
        canvas.setFont("Helvetica-Bold", 11.2)
        canvas.drawString(x, HEIGHT - 27, title)
        # Each crop retains its original aspect ratio and contains only the relevant UI.
        with Image.open(HERE / "assets" / (name + ".png")) as crop:
            ratio = min(panel_width / crop.width, 116 / crop.height)
            w, h = crop.width * ratio, crop.height * ratio
            px = x + (panel_width - w) / 2
            py = HEIGHT - 36 - (116 + h) / 2
            canvas.drawImage(ImageReader(crop), px, py, w, h)
            canvas.setStrokeColor(EDGE)
            canvas.rect(px, py, w, h, fill=0)
        canvas.setFillColor(GRAY)
        canvas.setFont("Helvetica", 9.4)
        for line_index, line in enumerate(lines):
            canvas.drawString(x, HEIGHT - 166 - line_index * 12, line)
    canvas.showPage()
    canvas.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HERE.parents[1] / "figures")
    target = parser.parse_args().output_dir
    target.mkdir(parents=True, exist_ok=True)
    render(target)
