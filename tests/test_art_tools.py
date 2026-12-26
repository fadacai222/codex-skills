"""Verify batch WebP exports and blind copy review using the public commands."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/art-design-team/scripts"


class ArtTools(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def invoke(self, command, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", SCRIPTS / command, *args],
            cwd=self.root, capture_output=True, encoding="utf-8", check=False, timeout=20,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result

    def test_export_rejects_collisions_before_writing(self):
        desktop = self.root / "desktop/hero.png"
        phone = self.root / "phone/Hero.jpg"
        for path in (desktop, phone):
            path.parent.mkdir()
            Image.new("RGB", (32, 24), "navy").save(path)
        out = self.root / "web"
        out.mkdir()
        previous = out / "hero.webp"
        previous.write_bytes(b"previous export")
        cmd = ("visual_tools.py", "imgcheck", desktop, phone)
        result = self.invoke(*cmd, "--to-webp", out, code=1)
        self.assertIn("输出文件名冲突", result.stderr)
        self.assertEqual(previous.read_bytes(), b"previous export")
        self.assertEqual(self.invoke(*cmd).stdout.count("32x24"), 2)

    def test_export_distinct_files(self):
        for stem, width in (("desktop", 64), ("phone", 33)):
            Image.new("RGB", (width, 25), "white").save(self.root / f"{stem}.png")
        self.invoke("visual_tools.py", "imgcheck", "desktop.png", "phone.png", "--to-webp", "web")
        for stem, width in (("desktop", 64), ("phone", 33)):
            with Image.open(self.root / "web" / f"{stem}.webp") as image:
                self.assertEqual(image.size, (width, 25))

    def test_copy_pack_uses_distinct_controls(self):
        (self.root / "ours.txt").write_text("立即预约\n查看详情\n改期\n", encoding="utf-8")
        controls = self.root / "controls.txt"
        controls.write_text("改期\n立即预约\n取消预约\n取消预约\n", encoding="utf-8")
        key = self.root / "keys/answer.json"
        cmd = ("copy_check.py", "pack", "round", "--ours", "ours.txt", "--real", controls, "--key", key)
        self.assertIn("有效对照 1 句", self.invoke(*cmd, code=2).stderr)
        self.assertFalse((self.root / "round").exists())
        self.assertFalse(key.exists())
        controls.write_text("改期\n取消预约\n已过期\n", encoding="utf-8")
        self.invoke(*cmd)
        deck = json.loads(key.read_text(encoding="utf-8"))
        self.assertEqual(len(deck), 5)
        self.assertEqual({r["句子"] for r in deck.values() if r["来源"] == "对照"}, {"取消预约", "已过期"})
        self.assertTrue((self.root / "round/review/lines.md").is_file())
