"""Render the persisted counters and returned order from the offline experience replay."""
import argparse
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, REGULAR

WIDTH, HEIGHT = 396, 220
INK, MUTED, RULE, WHITE = "#183244", "#486170", "#B3C4CB", "#FFFFFF"
BLUE, VIOLET, GREEN = "#276481", "#685388", "#356E59"
TAG = {"S": (BLUE, "#E8F2F8"), "L": (VIOLET, "#F0EAF7"), "N": (GREEN, "#E8F3ED")}
NOTES = [
    ("S", "Settings", "Device fact", "Find display size through", "the Settings search box."),
    ("L", "List", "Procedure", "Scroll the results list before", "tapping the target item."),
    ("N", "Navigation", "Procedure", "After navigation starts,", "look for the turn arrow."),
]
STAGES = [
    ("write", "Write", "notes"),
    ("settings", "Settings", "query"),
    ("flag_second", "Flag", "rank 2"),
    ("reopen_repeat", "Reopen +", "repeat"),
    ("navigation", "Route", "query"),
    ("qr", "QR", "query"),
]


class Plot:
    def __init__(self, path):
        self.canvas = Canvas(str(path), pagesize=(WIDTH, HEIGHT), invariant=True, pageCompression=1)
        self.canvas.setTitle("Retrieval order and stored use counts")
        self.canvas.setAuthor("Screen-Agent project team")

    def box(self, x, y, w, h, fill, edge=None, r=0):
        c = self.canvas
        c.setFillColor(HexColor(fill))
        if edge:
            c.setStrokeColor(HexColor(edge))
            c.setLineWidth(.65)
        c.roundRect(x, HEIGHT-y-h, w, h, r, fill=1, stroke=bool(edge))

    def text(self, x, baseline, words, size=8.1, face=REGULAR, color=INK, center=False):
        c = self.canvas
        c.setFont(face, size)
        c.setFillColor(HexColor(color))
        if center:
            c.drawCentredString(x, HEIGHT-baseline, words)
        else:
            c.drawString(x, HEIGHT-baseline, words)

    def line(self, x1, x2, y, color=RULE):
        c = self.canvas
        c.setLineWidth(.65)
        c.setStrokeColor(HexColor(color))
        c.line(x1, HEIGHT-y, x2, HEIGHT-y)


def tag(plot, x, y, label):
    ink, _ = TAG[label]
    plot.box(x, y, 13, 13, ink, r=3)
    plot.text(x+6.5, y+9.7, label, 8.7, BOLD, WHITE, center=True)


def input_notes(plot):
    plot.text(2, 10, "Three notes supplied to the store", 10.3, BOLD)
    for index, (label, title, kind, line1, line2) in enumerate(NOTES):
        x = 1.5 + 132*index
        ink, tint = TAG[label]
        plot.box(x, 16, 129, 50, tint, "#BCCAD1", r=4)
        tag(plot, x+6, 21, label)
        plot.text(x+23, 31, title, 9.35, BOLD, ink)
        kind_w = stringWidth(kind, REGULAR, 7.9)
        plot.text(x+124-kind_w, 31, kind, 7.9, REGULAR, MUTED)
        plot.text(x+6, 46.5, line1, 8.45)
        plot.text(x+6, 58, line2, 8.45)


def counter_grid(plot, timeline):
    stage_width = 49
    grid_x = 100
    plot.text(2, 84, "Use count saved after each operation", 10.3, BOLD)
    plot.line(2, 394, 89.5)
    for column, (stage, top, bottom) in enumerate(STAGES):
        cx = grid_x + stage_width * (column + .5)
        plot.text(cx, 102, top, 8.4, BOLD, center=True)
        plot.text(cx, 111.5, bottom, 8.1, color=MUTED, center=True)
        snapshot = timeline[column]
        if snapshot["step"] != stage:
            raise ValueError(f"Unexpected trace stage: {snapshot['step']}")
        for row, (label, *_) in enumerate(NOTES):
            v = snapshot["counts"][label]
            if v < 0:
                fill, ink = "#F6DEC6", "#794918"
            elif v == 0:
                fill, ink = "#F2F5F6", "#536770"
            elif v == 1:
                fill, ink = "#D8EBF6", "#21546B"
            else:
                fill, ink = "#397A98", WHITE
            y = 117 + row*22
            plot.box(cx-21.5, y, 43, 18, fill, r=2.5)
            plot.text(cx, y+12.7, str(v), 9.75, BOLD, ink, True)
        picks = snapshot["returned"]
        if picks:
            span = len(picks)*13 + (len(picks)-1)*3
            for i, label in enumerate(picks):
                tag(plot, cx-span/2+16*i, 187, label)
        else:
            plot.text(cx, 197, "None" if picks == [] else "—", 8.3, color=MUTED, center=True)
    for row, (label, title, *_) in enumerate(NOTES):
        y = 119.5+22*row
        tag(plot, 4, y, label)
        plot.text(22, y+10.2, title, 8.7, BOLD)
    plot.line(2, 394, 182)
    plot.text(4, 197, "Returned order", 8.9, BOLD)
    plot.line(2, 394, 204)
    plot.text(3, 216, "The dash marks an operation without a query. The QR query returned an empty list.",
              8.05, color=MUTED)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = json.loads(args.data.read_text(encoding="utf-8"))
    plot = Plot(args.output)
    input_notes(plot)
    counter_grid(plot, result["timeline"])
    plot.canvas.showPage()
    plot.canvas.save()


if __name__ == "__main__":
    main()
