"""Regression tests for poster text against flat artwork and a separate background."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/art-design-team/scripts"
FONTS = Path("C:/Windows/Fonts")
PRICE = "价格|#FFFFFF|4,11,394,76|72|700"


class ContrastTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.poster = root / "poster.png"
        self.blank = root / "blank.png"

    def audit(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", SCRIPTS / "text_contrast.py", self.poster, *args],
            check=False,
            capture_output=True,
            encoding="utf-8",
            timeout=20,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    @unittest.skipUnless(
        shutil.which("magick") and (FONTS / "consolab.ttf").exists(),
        "Consolas Bold and ImageMagick required",
    )
    def test_first_nine_on_pale_strip(self):
        subprocess.run(
            [
                "magick",
                "-regard-warnings",
                "-size",
                "412x84",
                "xc:black",
                "-fill",
                "#f6f6f6",
                "-draw",
                "rectangle 80,0 119,83",
                "-write",
                self.blank,
                "-font",
                (FONTS / "consolab.ttf").as_posix(),
                "-pointsize",
                "72",
                "-fill",
                "white",
                "-annotate",
                "+0+64",
                "$19,999.00",
                self.poster,
            ],
            check=True,
        )
        self.assertIn("--background", self.audit("--region", PRICE, code=1))
        out = self.audit("--region", PRICE, "--background", self.blank, "--allow-busy-bg", code=1)
        self.assertIn("最差分区 1.08:1", out)

    def test_sparse_dots_on_pale_strip(self):
        image = Image.new("RGB", (412, 84), "black")
        draw = ImageDraw.Draw(image)
        draw.rectangle((80, 0, 119, 83), fill="#f6f6f6")
        for y in range(14, 84, 20):
            draw.ellipse((97, y, 99, y + 2), fill="black")
        image.save(self.poster)
        self.assertIn("--background", self.audit("--region", PRICE, code=1))

    @unittest.skipUnless(
        shutil.which("magick") and (FONTS / "msyhbd.ttc").exists(),
        "YaHei Bold and ImageMagick required",
    )
    def test_bold_chinese(self):
        subprocess.run(
            [
                "magick",
                "-regard-warnings",
                "-size",
                "540x100",
                "xc:black",
                "-font",
                (FONTS / "msyhbd.ttc").as_posix(),
                "-pointsize",
                "72",
                "-fill",
                "white",
                "-annotate",
                "+0+78",
                "限时优惠",
                self.poster,
            ],
            check=True,
        )
        box = "标题|#FFFFFF|0,18,288,89"
        out = self.audit("--region", box + "|72|700", "--region", box)
        self.assertIn("2/2 项通过", out)

    def test_dense_strokes_and_matching_background(self):
        image = Image.new("RGB", (412, 84), "black")
        draw = ImageDraw.Draw(image)
        for x in range(0, image.width, 20):
            draw.rectangle((x, 11, x + 12, 75), fill="white")
        image.save(self.poster)
        self.audit("--region", PRICE)
        draw.rectangle((180, 0, 219, 83), fill="white")
        image.save(self.poster)
        self.assertIn("--background", self.audit("--region", PRICE, "--allow-busy-bg", code=1))
        image.save(self.blank)
        self.assertIn("1.00:1", self.audit("--region", PRICE, "--background", self.blank, code=1))

    def test_clean_background_alpha_and_boxes(self):
        Image.new("RGB", (80, 25), "#808080").save(self.poster)
        Image.new("RGB", (80, 25), "black").save(self.blank)
        boxes = self.poster.with_suffix(".json")
        box = {"label": "按钮", "color": "rgba(255,255,255,0.5)", "x0": 0, "y0": 0, "x1": 80, "y1": 25}
        boxes.write_text(json.dumps([box]), encoding="utf-8")
        self.assertIn("5.32:1", self.audit("--boxes", boxes, "--background", self.blank))
        Image.new("RGB", (80, 24), "black").save(self.blank)
        self.assertIn(
            "尺寸不一致", self.audit("--boxes", boxes, "--background", self.blank, code=2)
        )


if __name__ == "__main__":
    unittest.main()
