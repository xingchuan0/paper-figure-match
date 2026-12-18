# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab>=4.2"]
# ///
"""Generate three original vector fixtures for this repository's worked example."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
W, H = 492, 426
INK = "#152D40"
SEA = "#007976"
BLUE = "#155A94"
RUST = "#A94923"
SNOW = "#EDF4F9"


def begin(name):
    c = Canvas(str(HERE / (name + ".pdf")), pagesize=(W, H), invariant=1)
    c.setTitle("Paper Figure Match / " + name)
    c.setAuthor("Paper Figure Match")
    c.setLineCap(1)
    c.setLineJoin(1)
    return c


def box(c, x, y, w, h, fill, border=INK, width=2, r=2):
    c.setFillColor(HexColor(fill))
    c.setStrokeColor(HexColor(border))
    c.setLineWidth(width)
    c.roundRect(x, y, w, h, r, fill=1, stroke=int(width > 0))


def label(c, x, y, text, size=23, color=INK, bold=False):
    c.setFillColor(HexColor(color))
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.drawCentredString(x, y, text)


def line(c, points, color=INK, weight=2.3):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    path = c.beginPath()
    path.moveTo(*points[0])
    for xy in points[1:]:
        path.lineTo(*xy)
    c.drawPath(path)


def arrow(c, x, y, end, color=INK):
    line(c, [(x, y), (x, end + 9)], color, 2.8)
    poly(c, [(x - 6, end + 11), (x + 6, end + 11), (x, end)], color)


def poly(c, points, color):
    c.setFillColor(HexColor(color))
    path = c.beginPath()
    path.moveTo(*points[0])
    for xy in points[1:]:
        path.lineTo(*xy)
    path.close()
    c.drawPath(path, fill=1, stroke=0)


def disc(c, x, y, r, color):
    c.setFillColor(HexColor(color))
    c.circle(x, y, r, fill=1, stroke=0)


def waveform(c, x, y, scale=1):
    for i, v in enumerate((4, 9, 18, 8, 28, 19, 5, 13, 23, 8, 4)):
        xx = x + (i - 5) * 9 * scale
        line(c, [(xx, y - v * scale), (xx, y + v * scale)], BLUE, 4 * scale)


def districts(c, x, y, scale=1):
    c.saveState()
    c.translate(x, y)
    c.scale(scale, scale)
    poly(c, [(-42, 18), (-20, 33), (15, 24), (7, -3), (-8, -10), (-37, -5)], "#86D1BB")
    poly(c, [(-37, -9), (-9, -14), (6, -7), (20, -26), (-18, -33), (-33, -24)], "#3F9A95")
    poly(c, [(19, 23), (41, 14), (37, -16), (24, -24), (11, -4)], "#137874")
    c.restoreState()


def sites(c, x, y, scale=1):
    for dx, dy in ((-27, 15), (-8, -1), (3, 19), (28, 5), (-20, -22), (9, -20)):
        disc(c, x + dx * scale, y + dy * scale, 6 * scale, "#FFFFFF")
        disc(c, x + dx * scale, y + dy * scale, 4.3 * scale, BLUE)


def paper_diagram(ref):
    c = begin("reference" if ref else "revised")
    box(c, 14, 13, W - 28, H - 26, "#FCFDFE", INK, 1.8)
    box(c, 32, 276, 202, 119, "#E2F0FC")
    box(c, 258, 276, 202, 119, "#E0F4ED")
    if ref:
        waveform(c, 133, 349)
        for j in range(3):
            box(c, 320 + 8 * j, 331 - 6 * j, 62, 51, "#FFFFFF", SEA, 2)
        for j, length in enumerate((35, 43, 30)):
            line(c, [(346, 358 - 12 * j), (346 + length, 358 - 12 * j)], SEA, 3)
    else:
        sites(c, 133, 349)
        districts(c, 359, 349)
    label(c, 133, 292, "Field audio" if ref else "Survey sites", 22, BLUE, True)
    label(c, 359, 292, "Call library" if ref else "Districts", 22, SEA, True)
    line(c, [(133, 275), (133, 250), (359, 250), (359, 275)], INK, 2.8)
    disc(c, 246, 250, 4, INK)
    arrow(c, 246, 250, 219)
    box(c, 69, 133, 354, 85, "#FFF1DA")
    if ref:
        waveform(c, 128, 179, 0.72)
        line(c, [(136, 170), (145, 161), (166, 183)], RUST, 4)
    else:
        districts(c, 128, 176, 0.82)
        sites(c, 128, 176, 0.82)
    label(c, 287, 167, "Signal matching" if ref else "Spatial join", 24, RUST, True)
    arrow(c, 246, 132, 92)
    box(c, 69, 32, 354, 60, SNOW)
    label(c, 246, 54, "Species label" if ref else "Sites by district", 24)
    c.showPage()
    c.save()


def initial():
    c = begin("draft")
    box(c, 14, 13, W - 28, H - 26, "#FFFFFF", "#D0D8E0", 1.6)
    for i, text in enumerate(("Survey sites", "Districts")):
        x = 36 + 222 * i
        box(c, x, 283, 198, 87, "#EFEAFB", "#806CB2", 2.3, 18)
        label(c, x + 99, 318, text, 23, "#453F69")
        arrow(c, x + 99, 282, 235, "#806CB2")
    box(c, 36, 158, 420, 76, "#654F9A", "#654F9A", 0, 17)
    label(c, 246, 187, "Spatial join", 25, "#FFFFFF", True)
    arrow(c, 246, 157, 107, "#806CB2")
    label(c, 246, 62, "Sites by district", 26, "#453F69", True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    paper_diagram(True)
    initial()
    paper_diagram(False)
