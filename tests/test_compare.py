"""Behavior checks for the actual CLI. Run from the repository root."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pypdfium2 as pdf
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "paper-figure-match" / "scripts" / "compare.py"
EX = ROOT / "examples"


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.wd = Path(tmp.name)
        self.image = self.wd / "paper figure 图.png"
        self.draft = self.wd / "draft.png"
        # Four quadrants make the origin, order and size of a crop observable.
        tile = Image.new("RGB", (800, 480), "#FFFFFF")
        for box, color in [
            ((0, 0, 400, 240), "#FF0000"),
            ((400, 0, 800, 240), "#009900"),
            ((0, 240, 400, 480), "#0000FF"),
            ((400, 240, 800, 480), "#0088BB"),
        ]:
            tile.paste(color, box)
        tile.save(self.image)
        Image.new("RGBA", (400, 100), (0, 0, 0, 0)).save(self.draft)

    def call(self, *args, ok=True):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            cwd=self.wd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
            timeout=35,
        )
        if ok:
            self.assertEqual(run.returncode, 0, run.stderr)
        else:
            self.assertNotEqual(run.returncode, 0)
            self.assertNotIn("Traceback", run.stderr)
        return run

    def test_three_columns_equal_width_and_aspect(self):
        # At width 400, both half-image crops are exactly 400 x 240.
        folder = self.wd / "nested data"
        folder.mkdir()
        plan = folder / "proof.json"
        row = [
            {"file": "../" + self.image.name, "label": "Reference", "crop": [0, 0.5, 0.5, 1]},
            {"file": "../draft.png", "label": "A"},
            {"file": "../" + self.image.name, "label": "B", "crop": [0.5, 0, 1, 0.5]},
        ]
        plan.write_text(json.dumps([row]), encoding="utf-8-sig")
        self.call("--plan", plan, "--width", 400, "-o", "renders/out.png")
        with Image.open(self.wd / "renders/out.png") as out:
            self.assertEqual(out.size, (1264, 286))
            self.assertEqual(out.getpixel((214, 150)), (0, 0, 255))
            self.assertEqual(out.getpixel((632, 150)), (255, 255, 255))
            self.assertEqual(out.getpixel((1050, 150)), (0, 153, 0))
            self.assertEqual(out.getpixel((214, 32)), (0, 0, 255))
            self.assertEqual(out.getpixel((214, 271)), (0, 0, 255))
            self.assertEqual(out.getpixel((214, 272)), (255, 255, 255))

    def test_pdf_grid_page_selection_and_crop(self):
        page = self.wd / "reference.pdf"
        with Image.open(self.image) as tile:
            first = Image.new("RGB", tile.size, "black")
            first.save(page, save_all=True, append_images=[tile], resolution=72)
        self.call(page, "--page", 2, "--grid", "--width", 400, "-o", "grid.png")
        with Image.open(self.wd / "grid.png") as loc:
            self.assertEqual(loc.size, (454, 294))
            self.assertNotEqual(loc.getpixel((67, 47)), loc.getpixel((76, 47)))
        self.call(
            page,
            self.draft,
            "--page",
            2,
            "--crop",
            0,
            0.5,
            0.5,
            1,
            "--width",
            400,
            "-o",
            "pair.png",
        )
        with Image.open(self.wd / "pair.png") as out:
            r, g, b = out.getpixel((120, 144))
            self.assertGreater(b, 245)
            self.assertLess(max(r, g), 8)
            self.assertLessEqual(abs(out.height - 286), 1)

    def test_multipage_and_grayscale(self):
        row = [
            {"file": str(EX / (s + ".pdf")), "label": s} for s in ("reference", "draft", "revised")
        ]
        plan = self.wd / "two.json"
        plan.write_text(json.dumps([row, row[:2]]), encoding="utf-8")
        self.call("--plan", plan, "--gray", "-o", "sheet.pdf", "--width", 500)
        document = pdf.PdfDocument(self.wd / "sheet.pdf")
        try:
            self.assertEqual(len(document), 2)
            self.assertGreater(document.get_page_size(0)[0], document.get_page_size(1)[0])
        finally:
            document.close()
        self.call("--plan", plan, "--gray", "-o", "sheet.png", "--width", 500)
        with Image.open(self.wd / "sheet.png") as out:
            r, g, b = out.convert("RGB").split()
            self.assertIsNone(ImageChops.difference(r, g).getbbox())
            self.assertIsNone(ImageChops.difference(b, g).getbbox())
            self.assertGreater(out.height, 900)

    def test_no_clobber(self):
        original = self.image.read_bytes()
        self.call(self.image, self.draft, "-o", self.image, "--force", ok=False)
        self.assertEqual(self.image.read_bytes(), original)
        output = self.wd / "output.png"
        output.write_bytes(b"existing file")
        self.call(self.image, self.draft, "-o", output, ok=False)
        self.assertEqual(output.read_bytes(), b"existing file")
        self.call(self.image, self.draft, "-o", output, "--force")
        with Image.open(output) as im:
            self.assertEqual(im.format, "PNG")
        self.assertEqual(self.image.read_bytes(), original)

    def test_plan_rejects_missing_or_unknown_fields(self):
        plan = self.wd / "bad.json"
        first = {"file": str(self.image), "label": "Source"}
        for data in (
            [],
            [[first]],
            [[first, {"file": str(self.image)}]],
            [[first, {**first, "crops": [0, 0, 1, 1]}]],
            [[first, {**first, "page": 0}]],
        ):
            with self.subTest(plan=data):
                plan.write_text(json.dumps(data), encoding="utf-8")
                self.call("--plan", plan, "-o", "bad.png", ok=False)
                self.assertFalse((self.wd / "bad.png").exists())

    def test_invalid_input_does_not_produce_review(self):
        for args in [
            (self.image, self.draft, "--crop", 0, 1, 1, 0),
            (self.image, self.draft, "--crop", 0, 0, 1.1, 1),
            (self.image, self.draft, "--labels", "missing"),
            (EX / "reference.pdf", self.draft, "--page", 2),
            (EX / "draft.pdf", "--grid", "--page", 0),
            ("missing.png", self.draft),
            (self.image, self.draft, "--width", 0),
        ]:
            with self.subTest(args=args):
                self.call(*args, "-o", "bad.png", ok=False)
                self.assertFalse((self.wd / "bad.png").exists())


if __name__ == "__main__":
    unittest.main()
