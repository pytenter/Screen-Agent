"""Draw the optional cross-task library at Screen-Agent revision 0adb853."""

from argparse import ArgumentParser
from pathlib import Path

from reportlab.pdfgen.canvas import Canvas

from diagram_fonts import BOLD, REGULAR
from render_stack import (
    Figure, enclosure, glyph, graph_icon, memory_icon, rack_mark,
)

WIDTH, HEIGHT = 396, 156
BLUE, PURPLE, GREEN = "#286A88", "#645384", "#316D59"
MUTED, OCHRE = "#435D6A", "#8B5B1E"


class ExperienceFigure(Figure):
    def __init__(self, output):
        self.c = Canvas(str(output), pagesize=(WIDTH, HEIGHT), invariant=True)
        self.c.setTitle("Writing and retrieving cross-task experience")
        self.c.setAuthor("Screen-Agent project team")
        self.c.translate(0, HEIGHT)
        self.c.scale(1, -1)
        self.c.setLineJoin(1)
        self.c.setLineCap(1)


def write_notes(f):
    enclosure(f, 1.5, 1.5, 160.5, 76, BLUE, "#79A5B9", "#F1F8FB",
              title="At task close", tab_width=86)
    glyph(f, memory_icon, 8, 26, .75)
    f.text(31, 31.5, "Task record", 8.9, BOLD)
    f.text(31, 42, "+ related notes", 8.1, REGULAR, MUTED)
    f.arrow(90, 33.4, 100, 33.4, color=BLUE)
    f.rect(101, 23.5, 55, 22, "#DBECF5", "#8AB1C4", r=2.8)
    f.text(128.5, 37.3, "Extract notes", 8.1, BOLD, BLUE, center=True)
    f.line([(8, 51.5), (155, 51.5)], "#B6D1DD", .65)
    f.text(8.5, 62, "Per task", 8.1, BOLD, BLUE)
    f.text(8.5, 71.5, "Up to 8 procedures and 4 device facts", 8.0)


def stored_examples(f):
    enclosure(f, 177, 1.5, 210, 76, PURPLE, "#9787AC", "#F5F1F8",
              title="Experience library", tab_width=120, subtitle="Stored examples", symbol=rack_mark)
    for x, heading, lines, tint in (
        (183, "Procedure", ("Scroll if the result", "is off-screen."), "#F5F0FB"),
        (283.5, "Device fact", ("Settings can search", "by feature name."), "#EEF5FA"),
    ):
        f.rect(x, 23, 97.5, 35.2, tint, "#B9AFC8", r=3, width=.72)
        f.text(x+5, 33, heading, 8.8, BOLD, PURPLE)
        f.text(x+5, 43.7, lines[0], 8.25)
        f.text(x+5, 53.3, lines[1], 8.25)
    f.text(183.5, 70, "Merge similar notes", 8.15, BOLD, PURPLE)
    f.line([(265, 63), (265, 71)], "#C1B6CB", .65)
    f.text(271, 70, "Up to 1,000 entries", 8.15, REGULAR, MUTED)


def retrieve_notes(f):
    enclosure(f, 1.5, 90.5, 385.5, 64, GREEN, "#83A998", "#F0F7F3",
              title="At each later step", tab_width=105)
    f.rect(8, 113, 77.5, 33.5, "#EAF3F7", "#93AFBC", r=3)
    f.text(13.5, 125, "Task context", 9, BOLD, BLUE)
    f.text(13.5, 138, "Goal and history", 8.15)
    f.arrow(86.4, 130, 97.3, 130, color=GREEN)
    f.rect(98.5, 113, 134.5, 33.5, "#FFF7DF", "#C5A259", r=3)
    f.text(104.3, 123, "Rank relevant notes", 8.9, BOLD, OCHRE)
    f.text(104.3, 133.6, "Use embedding similarity", 8.1)
    f.text(104.3, 143.1, "or fall back to text overlap.", 8.1)
    f.arrow(234, 130, 245.8, 130, color=GREEN)
    f.rect(247, 113, 134, 33.5, "#E1F1E7", "#88AE98", r=3)
    glyph(f, graph_icon, 251.5, 117.2, .78)
    f.text(268.5, 125.1, "Choose one action", 9.05, BOLD, GREEN)
    f.text(252, 139, "Screen, context + up to 20 notes", 8.1)


def render(output):
    f = ExperienceFigure(output)
    write_notes(f)
    stored_examples(f)
    retrieve_notes(f)
    f.arrow(162.7, 33.5, 176.1, 33.5, color=PURPLE, width=1.12)
    f.arrow(206, 78.3, 206, 112.1, color=PURPLE, width=1.1)
    # The model can flag a retrieved item after a decision. Its count governs eviction.
    f.line([(381.6, 130), (393.6, 130), (393.6, 84), (296, 84)],
           OCHRE, .95, dash=(2.5, 1.6))
    f.arrow(296, 84, 296, 78.15, color=OCHRE, width=.95)
    f.rect(303, 79.1, 86, 9.7, "#FFFFFF")
    f.text(346, 86.9, "Flag misleading notes", 8.05, BOLD, OCHRE, center=True)
    f.c.showPage()
    f.c.save()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent.parent / "figures/experience-library.pdf")
    render(parser.parse_args().output)
