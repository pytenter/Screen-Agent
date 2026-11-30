"""Embedded typefaces shared by the three architecture and comparison figures."""
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT_DIR = Path(__file__).resolve().parent / "fonts"
REGULAR = "LiberationSans-Regular"
BOLD = "LiberationSans-Bold"
ITALIC = "LiberationSans-Italic"

for name in (REGULAR, BOLD, ITALIC):
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / f"{name}.ttf")))
