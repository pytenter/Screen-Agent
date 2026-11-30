"""Render the appendix response map from the recorded graph-probe JSON."""
import argparse
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas


WIDTH, HEIGHT = 396, 180
INK = "#193432"
TEAL = "#1F625A"
GREY = "#475B59"
STYLES = {
    "as_proposed": ("=", "#D8ECE6", "#185449", "Returned as proposed"),
    "no_decision": ("--", "#F6E6CC", "#715014", "No valid decision"),
    "substitution": ("R", "#E6E1F3", "#4F4471", "Forced refusal"),
}


def render(data_file, output_file):
    rows = json.loads(data_file.read_text(encoding="utf-8"))["rows"]
    outcomes = {(row["history"], row["prior_actions"], row["proposal"]): row["outcome"]
                for row in rows}
    columns = [("empty_progress", count, str(count)) for count in range(10)]
    columns.extend([("last_tap_reports_progress", 8, "P"), ("last_action_is_back", 8, "B")])
    if len(rows) != 36 or len(outcomes) != 36:
        raise ValueError("Expected exactly one result for each of 36 input combinations.")
    c = Canvas(str(output_file), pagesize=(WIDTH, HEIGHT), invariant=1, pageCompression=1)
    c.setTitle("Decision-graph responses to repeated taps")

    def text(x, y, content, size=9, *, bold=False, color=INK, center=False):
        c.setFillColor(HexColor(color))
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        draw = c.drawCentredString if center else c.drawString
        draw(x, HEIGHT - y, content)

    def cell(x, top, width, height, key):
        symbol, background, foreground, _ = STYLES[key]
        c.setFillColor(HexColor(background))
        c.roundRect(x, HEIGHT - top - height, width, height, 2.3, stroke=0, fill=1)
        text(x + width / 2, top + height / 2 + 3.3, symbol,
             size=10, bold=True, color=foreground, center=True)

    text(69, 11, "Number of prior taps with empty progress", bold=True, color=TEAL)
    text(337, 11, "Reset at 8", bold=True, color=TEAL)
    c.setLineWidth(0.7)
    c.setStrokeColor(HexColor("#8FB6AB"))
    for start, end in [(69, 326), (337, 389)]:
        c.line(start, HEIGHT - 17, end, HEIGHT - 17)
    text(3, 33, "Proposal", bold=True)
    for index, (condition, length, heading) in enumerate(columns):
        left = 69 + 26 * index + (8 if index >= 10 else 0)
        text(left + 12, 33, heading, bold=True, center=True, color=GREY)
        for line, proposal in enumerate(["tap", "ask", "refuse"]):
            top = 41 + line * 23
            if index == 0:
                text(3, top + 14, proposal.capitalize(), bold=True)
            cell(left, top, 24, 20, outcomes[condition, length, proposal])

    for x, (key, (_, _, _, label)) in zip([3, 150, 278], STYLES.items()):
        cell(x, 116, 20, 15, key)
        text(x + 24, 127, label, size=8.6)
    text(3, 151, "P", bold=True, color=TEAL)
    text(16, 151, "Seven taps with no progress message, then a tap reporting progress.")
    text(3, 168, "B", bold=True, color=TEAL)
    text(16, 168, "Seven taps with no progress message, then Back with no message.")
    c.showPage()
    c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.data, args.output)
