"""Build seven three-frame figures from the cropped, redacted video evidence."""
import argparse
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 396, 199
INK, ACCENT, LINE = "#203532", "#0B655F", "#9DBAB2"
MUTED, EDGE = "#455954", "#BDCCC9"

SEQUENCES = {
    "navigation-sequence": [
        ("00:44.0", "nav-question", "Ask for the destination",
         ("The assistant asks where to go", "and whether to leave now.")),
        ("00:49.5", "nav-place", "Find the place",
         ("Amap locates Guangzhou", "Municipal Government.")),
        ("00:51.0", "nav-guidance", "Start route guidance",
         ("Amap shows a right turn", "in 79 metres.")),
    ],
    "wifi-sequence": [
        ("02:11.5", "wifi-request", "Request a change",
         ("The task field reads", "“Turn off Wi-Fi for me.”")),
        ("02:14.0", "wifi-setting", "Check the setting",
         ("In Control Center, the blue", "Wi-Fi tile is still enabled.")),
        ("02:15.0", "wifi-summary", "Report the partial result",
         ("The closing summary says", "Wi-Fi is still on.")),
    ],
    "course-sequence": [
        ("01:07.0", "course-revision", "Change the request",
         ("The user asks for deep learning", "and adds “Study hard.”")),
        ("01:11.5", "course-lesson", "Open the revised course",
         ("Bilibili displays Introduction", "to Deep Learning.")),
        ("01:16.5", "course-sent", "Check the sent notice",
         ("WeChat shows a check mark", "and “Sent.”")),
    ],
    "email-sequence": [
        ("00:13.0", "email-scan", "Scan the code",
         ("The user points the phone", "at the QR code.")),
        ("00:30.5", "email-draft", "Check the mail draft",
         ("The recipient field, subject", "and scanned URL are filled.")),
        ("00:31.0", "email-dispatch", "Read the sending notice",
         ("The mail client reports", "“Sending email…”")),
    ],
    "history-sequence": [
        ("02:20.0", "history-before", "Browse saved tasks",
         ("The list includes a QR scan", "and two transfer entries.")),
        ("02:22.0", "history-trace", "Read the saved trace",
         ("The scan record explains why", "the assistant stopped.")),
        ("02:29.0", "history-after", "Check the updated list",
         ("Both transfer entries are gone.", "The QR scan remains.")),
    ],
    "payment-sequence": [
        ("01:27.5", "pay-amount", "Check the amount",
         ("WeChat displays one yuan", "above empty PIN boxes.")),
        ("01:32.0", "pay-handover", "Hand over to the user",
         ("The overlay asks the user to", "enter their PIN in WeChat.")),
        ("01:34.0", "pay-pending", "Read the transfer status",
         ("The recipient has yet to", "accept the one-yuan transfer.")),
    ],
    "risk-sequence": [
        ("02:00.5", "risk-warning", "Read the warning",
         ("The assistant flags the link", "as a possible phishing site.")),
        ("02:01.87", "risk-continue", "Select Continue",
         ("The user taps Continue", "on the risk prompt.")),
        ("02:03.0", "risk-refusal", "See why it stops",
         ("The assistant refuses to open", "the link and explains why.")),
    ],
}

def text(c, x, y, label, size, color=INK, font="Helvetica"):
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    c.drawString(x, HEIGHT - y, label)

def draw_sequence(name, panels, directory):
    c = canvas.Canvas(str(directory / f"{name}.pdf"),
                      pagesize=(WIDTH, HEIGHT), pageCompression=1, invariant=1)
    c.setTitle(name.replace("-", " ").title())
    c.setAuthor("Screen-Agent project team")
    panel_width, gap = 126, 8
    left, image_top, image_height = 1, 19, 138
    for index, (timestamp, filename, title, description) in enumerate(panels):
        x = left + index * (panel_width + gap)
        # Timestamps and the shared line establish the direction of this edited sequence.
        c.setFillColor(HexColor(ACCENT))
        c.circle(x + 2.7, HEIGHT - 8.6, 2.4, stroke=0, fill=1)
        text(c, x + 9, 11.6, timestamp, 9, ACCENT, "Helvetica-Bold")
        c.setStrokeColor(HexColor(LINE))
        c.setLineWidth(0.65)
        c.line(x + 48, HEIGHT - 8.6, x + panel_width, HEIGHT - 8.6)

        image_path = HERE / "assets" / f"{filename}.png"
        c.drawImage(ImageReader(str(image_path)), x, HEIGHT - image_top - image_height,
                    width=panel_width, height=image_height, preserveAspectRatio=True,
                    anchor="c")
        c.setStrokeColor(HexColor(EDGE))
        c.setLineWidth(0.45)
        c.rect(x, HEIGHT - image_top - image_height, panel_width, image_height,
               stroke=1, fill=0)
        text(c, x, 172, title, 10, INK, "Helvetica-Bold")
        for row, line in enumerate(description):
            text(c, x, 184.4 + 10 * row, line, 8.7, MUTED)
    c.showPage()
    c.save()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HERE.parents[1] / "figures")
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)
    for name, panels in SEQUENCES.items():
        draw_sequence(name, panels, out)
