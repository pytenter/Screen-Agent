"""Build the two-region detail figure from one team-supplied Android screenshot."""
import argparse
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

HERE = Path(__file__).resolve().parent
PANELS = (
    ("recovery-log", "Assistant progress log",
     ("Step 5: Share panel closed and reopened.",
      "Step 6: WeChat chat selection reached.")),
    ("wechat-share", "WeChat share dialog",
     ("The operating-systems course is selected.",
      "The green Send button is still available.")),
)

def build(directory):
    height = 159
    c = canvas.Canvas(str(directory / "recovery-detail.pdf"), pagesize=(396, height),
                      pageCompression=1, invariant=1)
    c.setTitle("Recovery evidence in two regions of the same Android screenshot")
    c.setAuthor("Screen-Agent project team")
    for i, (name, title, lines) in enumerate(PANELS):
        x = 1 + 201 * i
        width = 193
        top, bottom = 18, 130
        c.setFillColor(HexColor("#0B655F"))
        c.roundRect(x, height - 12, 2.5, 9.5, 1, fill=1, stroke=0)
        c.setFillColor(HexColor("#203532"))
        c.setFont("Helvetica-Bold", 10.4)
        c.drawString(x + 7, height - 11.7, title)
        # Give the crops the same vertical scale. Each remains an unaltered screen region.
        image = ImageReader(str(HERE / "assets" / f"{name}.png"))
        iw, ih = image.getSize()
        dw = (bottom - top) * iw / ih
        dx = x + (width - dw) / 2
        c.drawImage(image, dx, height - bottom, dw, bottom - top)
        c.setLineWidth(0.45)
        c.setStrokeColor(HexColor("#C2CFCC"))
        c.rect(dx, height - bottom, dw, bottom - top, stroke=1, fill=0)
        c.setFillColor(HexColor("#455954"))
        c.setFont("Helvetica", 8.9)
        for row, line in enumerate(lines):
            c.drawString(x, height - (143.2 + 10.5*row), line)
    c.showPage()
    c.save()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HERE.parents[1] / "figures")
    output = parser.parse_args().output_dir
    output.mkdir(parents=True, exist_ok=True)
    build(output)
