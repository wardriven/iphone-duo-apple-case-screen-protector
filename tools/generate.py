"""Build both full-size iPhone Duo templates using standard PDF fonts."""

from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

OUTPUT = Path(__file__).resolve().parents[1] / "templates"
PROJECT = "https://github.com/wardriven/iphone-duo-apple-case-screen-protector"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
ATTRIBUTION = "© 2026 wardriven · CC BY 4.0"
SIZES = ((77.17, 112.28), (74.9, 111.2))  # A and B, width × height in mm
SOURCES = (
    ("Apple dimensions", "https://developer.apple.com/download/files/accessories/"
                         "dimensional-drawings/iphone-duo.pdf#page=2"),
    ("Apple overlay guide", "https://developer-mdn.apple.com/accessories/"
                            "Accessory-Design-Guidelines.pdf#page=76"),
    ("ZEERA sizing", "https://zeerawireless.com/products/"
                     "zeera-clarifit-pro-iphone-duo-apple-case-screen-protector"),
)

# Half-corners measured inward from an imaginary square corner. Each group
# after the first point holds two cubic control points and an endpoint.
# These are approximations. Reflect at the diagonal to finish each curve.
OUTER = [(14.55, 0), (11.5, 0), (10.12, 0), (8.4, 0.20),
         (6.15, 0.48), (4.29, 1.38), (2.84, 2.84)]
HINGE = [(1.40, 0), (0.97, 0), (0.60, 0), (0.30, 0.30)]

INK = HexColor("#13232B")
TEAL = HexColor("#006E72")
TEXT = HexColor("#2A3D43")
MUTED = HexColor("#51676E")
RULE = HexColor("#A4B6BA")
BLACK = HexColor("#000000")
SANS, BOLD = "Helvetica", "Helvetica-Bold"
MONO, MONO_BOLD = "Courier", "Courier-Bold"


def reflect(points):
    return points + [(y, x) for x, y in reversed(points[:-1])]


def profile(width, height, variant):
    """Return clockwise path commands in mm, viewed from the front, hinge left."""
    left, right = reflect(HINGE), reflect(OUTER)
    if variant == 1:
        # B rounds the hinge-side corners slightly more to clear a front rim.
        left = [(x * 1.14, y * 1.14) for x, y in left]

    commands = [("M", left[0])]
    for corner in (
        [(width - x, y) for x, y in right],
        [(width - x, height - y) for x, y in reversed(right)],
        [(x, height - y) for x, y in left],
        [(x, y) for x, y in reversed(left)],
    ):
        commands.append(("L", corner[0]))
        for i in range(1, len(corner), 3):
            commands.append(("C", *corner[i:i + 3]))
    commands.append(("Z",))
    return commands


class Sheet:
    """Lay out one page from the top left. All lengths except type are mm."""

    def __init__(self, output_path, paper, name):
        self.width, self.height = (d / mm for d in paper)
        self.name = name
        self.left = (self.width - 176) / 2
        self.right = self.width - self.left
        # Distribute the extra vertical space on A4 without scaling the art.
        self.extra = self.height - 279.4
        self.pdf = Canvas(str(output_path), pagesize=paper, invariant=1,
                          pageCompression=1, pdfVersion=(1, 7))
        self.pdf.setTitle(f"iPhone Duo screen protector template for the Apple Case | {name}")
        self.pdf.setCreator(PROJECT)
        self.pdf.setAuthor("wardriven")
        self.pdf.setSubject(
            "Printable, case-friendly screen protector for the iPhone Duo outer display. "
            "Pattern B is sized for the two-piece Apple Case. Pattern A fits an open front."
        )
        self.pdf.setKeywords(
            "iPhone Duo, Apple Case compatible, case-friendly screen protector, "
            "cut-to-fit clear film, outer display, printable template"
        )
        self.pdf.setViewerPreference("PrintScaling", "None")
        self.pdf.setLineJoin(1)

    def point(self, x, y):
        return x * mm, (self.height - y) * mm

    def line(self, x1, y1, x2, y2, color=INK, weight=0.2):
        self.pdf.setStrokeColor(color)
        self.pdf.setLineWidth(weight * mm)
        self.pdf.line(*self.point(x1, y1), *self.point(x2, y2))

    def text(self, x, y, label, font=SANS, size=10, color=TEXT,
             align=0, tracking=0, angle=0, url=None):
        """Place text by baseline. Use 0, 0.5 or 1 for left, center or right."""
        width = stringWidth(label, font, size) + tracking * (len(label) - 1)
        x0 = -align * width
        self.pdf.saveState()
        self.pdf.translate(*self.point(x, y))
        self.pdf.rotate(angle)
        self.pdf.setFillColor(color)
        text = self.pdf.beginText(x0, 0)
        text.setFont(font, size)
        text.setCharSpace(tracking)
        text.textOut(label)
        self.pdf.drawText(text)
        if url:
            rect = (x0, -0.26 * size, x0 + width, 0.9 * size)
            self.pdf.linkURL(url, rect, relative=1, thickness=0)
        self.pdf.restoreState()
        return width / mm

    def arrow(self, x, y, dx, dy):
        length = hypot(dx, dy)
        ux, uy = dx / length, dy / length
        end_x, end_y = x + dx, y + dy
        self.line(x, y, end_x, end_y, TEAL, 0.32)
        for sign in (-1, 1):
            self.line(end_x - 0.1 * ux, end_y - 0.1 * uy,
                      end_x - 1.45 * ux + sign * 1.15 * uy,
                      end_y - 1.45 * uy - sign * 1.15 * ux, TEAL, 0.32)

    def outline(self, x, y, width, height, variant, scale=1,
                color=BLACK, weight=0.175, fill=None):
        path = self.pdf.beginPath()
        draw = {"M": path.moveTo, "L": path.lineTo, "C": path.curveTo, "Z": path.close}
        for command, *points in profile(width, height, variant):
            coords = [v for u, t in points for v in self.point(x + u * scale, y + t * scale)]
            draw[command](*coords)
        self.pdf.setStrokeColor(color)
        self.pdf.setLineWidth(weight * mm)
        if fill is not None:
            self.pdf.setFillColor(fill)
        self.pdf.drawPath(path, stroke=1, fill=int(fill is not None))

    def icon(self, x, y):
        # The small device drawing is the only scaled use of the profile.
        self.pdf.setLineWidth(0.3 * mm)
        self.pdf.setStrokeColor(INK)
        self.pdf.roundRect(*self.point(x, y + 19.6), 1.85 * mm, 19.6 * mm, 0.72 * mm)
        self.outline(x + 0.85, y, 80, 118, 0, 0.166, INK, 0.38, HexColor("#FFFFFF"))
        self.outline(x + 1.52, y + 0.79, 70.8, 108.48, 0, 0.166, TEAL, 0.23,
                     HexColor("#DFEFEC"))
        self.pdf.setFillColor(INK)
        self.pdf.circle(*self.point(x + 11.63, y + 2.35), 0.61 * mm, stroke=0, fill=1)
        self.line(x + 5.8, y + 0.43, x + 9, y + 0.43, INK, 0.19)
        self.line(x + 14.54, y + 6.15, x + 14.54, y + 9.6, INK, 0.39)

    def header(self):
        x, y = self.left, 14 + 0.15 * self.extra
        self.icon(x + 0.2, y)
        self.text(x + 20.5, y + 4.7, "iPhone Duo", BOLD, 11.8, TEAL)
        self.line(x + 46.5, y + 1.6, x + 46.5, y + 5.2, RULE, 0.22)
        self.text(x + 50, y + 4.5, "OUTER DISPLAY ONLY", BOLD, 8.9, TEAL, tracking=1.1)
        self.text(x + 20.15, y + 16.4, "Screen protector template", BOLD, 24, INK)
        self.text(self.right, y + 4.6, self.name.upper(), MONO_BOLD, 10, MUTED, 1, 0.55)
        self.text(self.right, y + 15.6, "1:1", MONO, 14.5, INK, 1, 0.4)
        self.line(x, y + 24.2, self.right, y + 24.2, INK, 0.34)

    def rulers(self):
        x, y = self.left, 69 + 0.33 * self.extra
        self.text(x, y - 17.2, "Print at 100%", BOLD, 15.4, INK)
        self.text(x, y - 10.4, "Select Actual size. Turn off Fit to page.", size=10.35)
        self.text(x, y - 5.1, "Measure both scales. If either is off,", size=10.35)
        self.text(x, y + 0.2, "adjust the print settings and reprint.", size=10.35)

        start, end = self.right - 100, self.right
        self.line(start, y, end, y, INK, 0.23)
        self.line(end, y, end, y - 25.4, INK, 0.23)
        for i in range(101):
            length = 3.9 if i % 10 == 0 else 2.65 if i % 5 == 0 else 1.45
            self.line(start + i, y, start + i, y + length, INK, 0.23 if i % 5 == 0 else 0.14)
            if i % 10 == 0:
                self.text(start + i, y + 7.15, str(i), MONO_BOLD, 8.35, MUTED, 0.5)
        for i in range(1, 17):
            length = 5.05 if i == 16 else 3.55 if i % 4 == 0 else 2.65 if i % 2 == 0 else 1.95
            tick = y - i * 25.4 / 16
            self.line(end, tick, end - length, tick, INK, 0.23 if i % 4 == 0 else 0.14)
        self.text(start + 46, y - 5.9, "100 mm", MONO_BOLD, 11.4, TEAL, 0.5)
        self.line(start, y - 7.15, start + 35.5, y - 7.15, RULE, 0.16)
        self.line(start + 56.5, y - 7.15, start + 85.6, y - 7.15, RULE, 0.16)
        self.text(end - 7.15, y - 12.7, "1 inch", MONO_BOLD, 10.7, TEAL, 0.5, angle=90)

    def pattern(self, variant):
        width, height = SIZES[variant]
        cx = self.width / 2 + (-47 if variant == 0 else 47)
        cy = 139.5 + 0.49 * self.extra
        x, y = cx - width / 2, cy - height / 2
        self.outline(x, y, width, height, variant)
        self.arrow(cx, y + 9.2, 0, -4.35)
        self.text(cx, y + 13.5, "TOP", BOLD, 8.6, TEAL, 0.5, 1.1)
        self.arrow(x + 9, cy, -4.25, 0)
        self.text(x + 13.35, cy, "HINGE", BOLD, 8.6, TEAL, 0.5, 1.12, 90)

        title, case = (
            ("Standard fit", "No case or back-only case"),
            ("Extra clearance", "Apple iPhone Duo Case"),
        )[variant]
        self.text(cx, cy - 9.7, "AB"[variant], BOLD, 28, TEAL, 0.5)
        self.text(cx, cy - 0.6, title, BOLD, 15.4, INK, 0.5)
        self.text(cx, cy + 6.2, case, SANS, 10.25, MUTED, 0.5)
        self.text(cx, cy + 15.75, f"{width:g} × {height:g} mm", MONO_BOLD, 11.15, INK, 0.5)
        self.text(cx, y + height - 7.35, "iPhone Duo   /   Front", BOLD, 8.6, MUTED, 0.5, 0.2)

    def instructions(self):
        y = 204 + 0.69 * self.extra
        self.line(self.left, y, self.right, y, INK, 0.34)
        steps = [
            (self.left, "Test the paper fit", [
                "Cut along the black outline. Close the phone",
                "and hold it with the hinge on your left. Center",
                "the paper on the screen. It should lie flat and",
                "clear the speaker and any case rim.",
            ]),
            (self.width / 2 + 5.4, "Cut the clear film", [
                "Lay the film adhesive side down on a mat.",
                "Keep the liners on. Place the paper face up",
                "on the film. Cut around it away from the",
                "phone. Leave clear film over the camera.",
            ]),
        ]
        for number, (x, heading, lines) in enumerate(steps, 1):
            self.text(x, y + 9.3, f"{number:02}", MONO_BOLD, 11.5, TEAL)
            self.text(x + 7.5, y + 9.3, heading, BOLD, 12.9, INK)
            for j, line in enumerate(lines):
                self.text(x, y + 16.3 + j * 5.06, line, size=10.35)

        y = 247.7 + 0.82 * self.extra
        self.text(self.left, y, "Use clear, cut-to-fit film only. Never cut tempered glass "
                  "or put film on the inner folding display.", BOLD, 9.65, INK)
        self.line(self.left, y + 5.4, self.right, y + 5.4, RULE, 0.2)
        self.text(self.left, y + 11.7, "Corner curves are approximate.", SANS, 8.4, MUTED)
        right = self.right
        for label, url in reversed((*SOURCES, (ATTRIBUTION, LICENSE))):
            right -= self.text(right, y + 11.7, label, BOLD, 8.2, TEAL, 1, url=url) + 4.3

    def render(self):
        self.header()
        self.rulers()
        self.pattern(0)
        self.pattern(1)
        self.instructions()
        self.pdf.showPage()
        self.pdf.save()


def write_svg(path, variant, title):
    """One solid shape with no stroke, offsets, text objects or camera hole."""
    width, height = SIZES[variant]
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=f"{width:g}mm", height=f"{height:g}mm",
                     viewBox=f"0 0 {width:g} {height:g}")
    ET.SubElement(svg, "title").text = f"iPhone Duo screen protector | {title}"
    ET.SubElement(svg, "desc").text = (
        f"Outer display, hinge on the left. Keep the cut at {width:g} × {height:g} mm. "
        f"Test on paper before cutting clear film. {ATTRIBUTION} ({LICENSE}). "
        f"Source: {PROJECT}"
    )
    commands = []
    for command, *points in profile(width, height, variant):
        commands.append(command)
        commands.extend(f"{x:.4f},{y:.4f}" for x, y in points)
    ET.SubElement(svg, "path", d=" ".join(commands), fill="#000000", stroke="none")
    ET.indent(svg)
    path.write_bytes(ET.tostring(svg, encoding="utf-8", xml_declaration=True) + b"\n")
    print(f"Wrote {path.name}")


def main():
    OUTPUT.mkdir(exist_ok=True)
    for paper, name in ((A4, "A4"), (letter, "US Letter")):
        slug = name.lower().replace(" ", "-")
        output_path = OUTPUT / f"iphone-duo-screen-protector-{slug}.pdf"
        Sheet(output_path, paper, name).render()
        print(f"Wrote {output_path.name}")
    write_svg(OUTPUT / "iphone-duo-standard-a.svg", 0, "A | Standard fit")
    write_svg(OUTPUT / "iphone-duo-apple-case-b.svg", 1, "B | Apple Case")


if __name__ == "__main__":
    main()
