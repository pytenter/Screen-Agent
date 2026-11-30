"""Render the navigation-interface comparison from three supplied Android stills."""
import argparse
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 396, 224
PANELS = (
    ("compact", "Compact control", (
        "The overlay shows that the agent",
        "is operating. The blue button",
        "offers Pause.",
    )),
    ("progress", "Expanded progress", (
        "The log reports that Amap opened",
        "and the agent found Shenzhen",
        "Municipal Government. It says",
        "the route is being opened.",
    )),
    ("recap", "Saved reply", (
        "The assistant says it switched",
        "to driving directions and started",
        "guidance. This text is the",
        "assistant's account.",
    )),
)


def build(output_dir):
    pdf = canvas.Canvas(str(output_dir / "navigation-states.pdf"),
                        pagesize=(WIDTH, HEIGHT), invariant=1, pageCompression=1)
    pdf.setTitle("Navigation controls, progress and saved reply")
    pdf.setAuthor("Screen-Agent project team")
    for index, (image_name, title, lines) in enumerate(PANELS):
        row_top = HEIGHT - 3 - 75 * index
        x, y, w, h = 1, row_top - 65, 205, 63
        image = ImageReader(str(HERE / "assets" / f"{image_name}.png"))
        iw, ih = image.getSize()
        scale = min(w / iw, h / ih)
        dw, dh = iw * scale, ih * scale
        dx, dy = x + (w - dw) / 2, y + (h - dh) / 2
        pdf.drawImage(image, dx, dy, dw, dh)
        pdf.setStrokeColor(colors.HexColor("#C0D2CE"))
        pdf.setLineWidth(0.45)
        pdf.rect(dx, dy, dw, dh)
        text_x = 219
        pdf.setFillColor(colors.HexColor("#0B655F"))
        pdf.setFont("Helvetica-Bold", 10.7)
        pdf.drawString(text_x, row_top - 13, title)
        pdf.setFont("Helvetica", 9.0)
        pdf.setFillColor(colors.HexColor("#263D38"))
        for line_no, line in enumerate(lines):
            pdf.drawString(text_x, row_top - 27 - line_no * 10.8, line)
        if index < len(PANELS) - 1:
            pdf.setStrokeColor(colors.HexColor("#D3DEDA"))
            pdf.line(1, row_top - 71, WIDTH - 1, row_top - 71)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HERE.parents[1] / "figures")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    build(args.output_dir)
