"""Local motion capture and anonymous video packaging checks."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from itertools import groupby
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/art-design-team/scripts"
FFMPEG = shutil.which("ffmpeg") or Path.home() / ".codex/skill-tools/oil-motion/bin/ffmpeg.exe"

PAGE = """<!doctype html>
<meta name="viewport" content="width=device-width, initial-scale=1">
<body style="background:red">
<button data-motion-toggle aria-pressed="false">Toggle</button>
<div data-fx data-fx-playing="true"></div>
<script>
const button = document.querySelector('button');
const scene = document.querySelector('[data-fx]');
button.onclick = () => {
  const paused = button.getAttribute('aria-pressed') !== 'true';
  button.setAttribute('aria-pressed', String(paused));
  scene.dataset.fxPlaying = String(!paused);
  document.body.style.background = paused ? 'lime' : 'blue';
  if (paused) throw new Error('Pause handler failed');
};
if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
  setTimeout(() => { document.body.style.background = 'yellow'; }, 2400);
}
</script>"""


def run_tool(script, *args):
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", SCRIPTS / script, *args],
        capture_output=True, encoding="utf-8", check=False, timeout=90,
    )


def video_colors(path):
    """Read dominant RGB channel transitions from the exported video."""
    frames = subprocess.run(
        [FFMPEG, "-v", "error", "-i", path, "-vf", "fps=5,scale=1:1",
         "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        capture_output=True, check=True, timeout=15,
    ).stdout
    channels = (max(range(3), key=frames[i:i + 3].__getitem__) for i in range(0, len(frames), 3))
    return [channel for channel, _ in groupby(channels)]


class MotionReviewTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_toggle_exception_and_delayed_reduced_content(self):
        html = self.root / "motion.html"
        html.write_text(PAGE, encoding="utf-8")
        out = self.root / "out"
        result = run_tool("record_motion.py", html, out, "--views", "desktop", "--settle", "2.5", "--duration", "1.2")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads((out / "motion-report.json").read_text(encoding="utf-8"))
        view, = report["views"]
        self.assertIn("errors=1 ", result.stdout)
        error, = view["page_errors"]
        self.assertEqual(error["phase"], "toggle")
        self.assertIn("Pause handler failed", error["text"])
        self.assertEqual(view["toggle_check"]["after_first_click"]["aria_pressed"], "true")
        self.assertEqual(view["toggle_check"]["after_second_click"]["fx_playing"], ["true"])
        self.assertEqual(video_colors(view["mp4"]), [0])
        self.assertEqual(Path(view["toggle_mp4"]), out / "desktop-toggle.mp4")
        self.assertEqual(video_colors(view["toggle_mp4"]), [0, 1, 2])
        with Image.open(view["reduced_png"]) as image:
            self.assertEqual(image.getpixel((500, 500))[:3], (255, 255, 0))

    def test_no_toggle_capture(self):
        html = self.root / "motion.html"
        html.write_text(PAGE, encoding="utf-8")
        out = self.root / "out"
        result = run_tool(
            "record_motion.py", html, out, "--views", "phone", "--settle", "0", "--duration", "1",
            "--no-check-toggle", "--no-reduced-motion",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        view, = json.loads((out / "motion-report.json").read_text(encoding="utf-8"))["views"]
        self.assertIsNone(view["toggle_check"])
        self.assertIsNone(view["toggle_mp4"])
        self.assertIsNone(view["reduced_png"])
        self.assertEqual(view["page_errors"], [])
        self.assertEqual(video_colors(view["mp4"]), [0])

    def test_reused_directory_preserves_previous_evidence(self):
        html = self.root / "index.html"
        html.write_text("<p>Static page</p>", encoding="utf-8")
        out = self.root / "out"
        out.mkdir()
        old = out / "desktop-toggle.mp4"
        old.write_bytes(b"previous capture")
        result = run_tool("record_motion.py", html, out, "--views", "desktop", "--no-check-toggle")
        self.assertEqual(result.returncode, 1)
        self.assertIn("新目录", result.stderr)
        self.assertEqual(old.read_bytes(), b"previous capture")
        self.assertFalse((out / "desktop.png").exists())

    def test_video_sizes_match_by_view(self):
        one, two = self.root / "one", self.root / "two"
        one.mkdir()
        two.mkdir()
        for name, size in [("desktop", "1440x900"), ("phone", "390x844")]:
            subprocess.run(
                [FFMPEG, "-v", "error", "-f", "lavfi", "-i", f"color=s={size}", "-frames:v", "1", one / f"{name}.mp4"],
                check=True, timeout=15,
            )
        shutil.copyfile(one / "phone.mp4", two / "phone.mp4")
        shutil.copyfile(one / "phone.mp4", two / "desktop.mp4")
        out = self.root / "round"
        key = self.root / "keys" / "answers.json"
        args = ("blind_pack.py", out, one, two, "--views", "--videos", "desktop", "phone", "--key", key)
        mismatch = run_tool(*args)
        self.assertNotEqual(mismatch.returncode, 0)
        for detail in ["desktop", "1440x900", "390x844"]:
            self.assertIn(detail, mismatch.stderr)
        self.assertFalse(out.exists())
        self.assertFalse(key.exists())
        shutil.copyfile(one / "desktop.mp4", two / "desktop.mp4")
        for folder, color in [(one, "red"), (two, "blue")]:
            Image.new("RGB", (1440, 900), color).save(folder / "desktop.png")
        matched = run_tool(
            "blind_pack.py", out, one, two, "--views", "desktop", "--videos", "desktop", "phone", "--key", key
        )
        self.assertEqual(matched.returncode, 0, matched.stderr)
        sources = json.loads(key.read_text(encoding="utf-8"))
        for letter in "AB":
            group = sources[letter]
            origin = Path(group["images"]["desktop"]).parent
            self.assertEqual({Path(p).parent for p in group["videos"].values()}, {origin})
            self.assertTrue((out / "review" / letter / "desktop.png").is_file())
            for name in ("desktop", "phone"):
                self.assertTrue((out / "review" / letter / f"{name}.mp4").is_file())


if __name__ == "__main__":
    unittest.main()
