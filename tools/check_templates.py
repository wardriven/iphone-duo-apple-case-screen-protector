"""Validate the four published files independently of the generator."""

from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

import pdfplumber
from pdfminer.pdftypes import resolve1

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
MM = 72 / 25.4  # PDF points per millimeter
EPSILON_MM = 0.001
PAPERS = {"a4": (210, 297), "us-letter": (215.9, 279.4)}
PATTERNS = (
    ("iphone-duo-standard-a.svg", 77.17, 112.28, 1.40),
    ("iphone-duo-apple-case-b.svg", 74.9, 111.2, 1.596),
)
SVG = "{http://www.w3.org/2000/svg}"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"


def local_path(curve):
    """Express all PDF commands, including cubic controls, in local mm."""
    for code, *points in curve["path"]:
        yield "Z" if code == "h" else code.upper()
        for x, y in points:
            yield ((x - curve["x0"]) / MM, (y - curve["top"]) / MM)


def svg_path(path):
    """Read the generator's absolute commands and comma-separated XY pairs."""
    for token in path.split():
        if token in ("M", "L", "C", "Z"):
            yield token
        else:
            x, y = token.split(",")
            yield float(x), float(y)


class TestTemplates(unittest.TestCase):
    def check_size(self, obj, width, height):
        self.assertAlmostEqual(obj["width"] / MM, width, delta=EPSILON_MM)
        self.assertAlmostEqual(obj["height"] / MM, height, delta=EPSILON_MM)

    def check_ruler(self, page, width, height):
        matches = [
            line for line in page.lines if line["stroke"]
            and abs(line["width"] / MM - width) < EPSILON_MM
            and abs(line["height"] / MM - height) < EPSILON_MM
        ]
        self.assertEqual(len(matches), 1, f"Missing or duplicate {width} × {height} ruler")

    def check_cut(self, curve, filename, width, height, hinge_start):
        self.check_size(curve, width, height)
        self.assertTrue(curve["stroke"])
        self.assertFalse(curve["fill"])
        self.assertAlmostEqual(curve["linewidth"] / MM, 0.175, delta=EPSILON_MM)
        # Clockwise from the upper left. Large rounded corners belong on the right.
        commands = "".join(item[0] for item in curve["path"])
        self.assertEqual(commands, "mlcccclcccclcclcch")
        start, end = curve["path"][0][1], curve["path"][1][1]
        self.assertAlmostEqual((start[0] - curve["x0"]) / MM, hinge_start, delta=EPSILON_MM)
        self.assertAlmostEqual((curve["x1"] - end[0]) / MM, 14.55, delta=EPSILON_MM)

        svg = ET.parse(TEMPLATES / filename).getroot()
        self.assertEqual(svg.tag, SVG + "svg")
        self.assertEqual(svg.get("width"), f"{width}mm")
        self.assertEqual(svg.get("height"), f"{height}mm")
        self.assertEqual(svg.get("viewBox"), f"0 0 {width} {height}")
        self.assertEqual([node.tag for node in svg], [SVG + t for t in ("title", "desc", "path")])
        description = svg.findtext(SVG + "desc")
        self.assertIn("wardriven", description)
        self.assertIn(LICENSE, description)
        path = svg.find(SVG + "path")
        self.assertEqual(path.get("stroke"), "none")
        self.assertEqual(path.get("fill"), "#000000")
        self.assertNotIn("transform", svg.attrib)
        self.assertNotIn("transform", path.attrib)

        pdf_items = list(local_path(curve))
        svg_items = list(svg_path(path.attrib["d"]))
        self.assertEqual(len(pdf_items), len(svg_items))
        for printed, cut in zip(pdf_items, svg_items):
            if isinstance(printed, str):
                self.assertEqual(printed, cut)
            else:
                for a, b in zip(printed, cut):
                    self.assertAlmostEqual(a, b, delta=EPSILON_MM)

    def test_print_and_cut(self):
        for paper, (width, height) in PAPERS.items():
            filename = TEMPLATES / f"iphone-duo-screen-protector-{paper}.pdf"
            with self.subTest(paper=paper), pdfplumber.open(filename) as pdf:
                self.assertEqual(len(pdf.pages), 1)
                self.assertEqual(pdf.metadata["Author"], "wardriven")
                prefs = resolve1(pdf.doc.catalog["ViewerPreferences"])
                self.assertEqual(prefs["PrintScaling"].name, "None")
                page = pdf.pages[0]
                self.assertEqual(page.rotation, 0)
                self.assertEqual(page.page_obj.attrs.get("UserUnit", 1), 1)
                self.check_size({"width": page.width, "height": page.height}, width, height)
                self.check_ruler(page, 100, 0)
                self.check_ruler(page, 0, 25.4)
                text = page.extract_text()
                self.assertIn("Print at 100%", text)
                self.assertIn("Apple iPhone Duo Case", text)
                self.assertIn("CC BY 4.0", text)
                self.assertIn(LICENSE, [link["uri"] for link in page.hyperlinks])
                # Ignore the small header illustration.
                cuts = sorted((c for c in page.curves if c["height"] > 80 * MM),
                              key=lambda c: c["x0"])
                self.assertEqual(len(cuts), 2)
                self.assertLess(cuts[0]["x1"], cuts[1]["x0"])
                for curve, pattern in zip(cuts, PATTERNS):
                    with self.subTest(svg=pattern[0]):
                        self.assertIn(f"{pattern[1]} × {pattern[2]} mm", text)
                        self.check_cut(curve, *pattern)


if __name__ == "__main__":
    unittest.main(verbosity=2)
