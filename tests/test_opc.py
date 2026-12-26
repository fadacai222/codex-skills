"""在隔离的公司库和项目中验证 OPC 命令行交接。"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "kit/opc_auto.py"


class OpcDelivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        base = root / "OPC-KB"
        self.script = base / "kit/opc_auto.py"
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.script)
        vault = base / "公司库"
        vault.mkdir()
        (vault / "01-共享规范.md").write_text("沿用需求编号。\n", encoding="utf-8")
        self.index = vault / "04-本机项目.md"
        self.index.write_text("## 项目目录\n", encoding="utf-8")
        self.feed = vault / "05-最近交付.md"
        self.feed.write_text("# 最近交付\n", encoding="utf-8")
        self.project = root / "样例项目"
        self.project.mkdir()
        (self.project / "package.json").write_text("{}", encoding="utf-8")
        self.docs = self.project / "docs/opc"
        self.art = self.docs / "03-美术交付.md"
        self.dev = self.docs / "04-开发验收.md"
        self.cli("start")

    def cli(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", self.script, *args],
            check=False,
            cwd=self.project,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stderr

    def finish(self, team, ident, expected=0):
        return self.cli(
            "finish",
            "--team",
            team,
            "--id",
            ident,
            "--status",
            "done",
            "--result",
            "首页交付",
            "--evidence",
            "docs/首页.png",
            "--pending",
            "待确认",
            expected=expected,
        )

    def test_issue_handoff_and_retry(self):
        self.finish("art", "#42")
        self.cli("start")
        self.finish("dev", "#42")
        saved = self.art.read_bytes(), self.dev.read_bytes(), self.feed.read_bytes()
        self.finish("art", "#42")
        self.finish("dev", "#42")
        self.assertEqual(saved, (self.art.read_bytes(), self.dev.read_bytes(), self.feed.read_bytes()))
        self.assertEqual(self.index.read_text(encoding="utf-8").count(self.docs.as_uri()), 1)
        rules = (self.docs / "01-公司规范.md").read_text(encoding="utf-8")
        self.assertIn("沿用需求编号。", rules)
        feed = self.feed.read_text(encoding="utf-8")
        self.assertEqual(feed.count("首页交付"), 2)
        for role, page in (("美术", self.art), ("开发", self.dev)):
            text = page.read_text(encoding="utf-8")
            self.assertIn(f"## #42 · {role} · 已交付", text)
            self.assertEqual(text.count("首页交付"), 1)
            self.assertIn("docs/首页.png", text)
            self.assertIn(f"[样例项目 / #42 / {role}]({page.as_uri()})", feed)

    def test_invalid_issue_leaves_records_unchanged(self):
        before = self.art.read_bytes(), self.dev.read_bytes(), self.feed.read_bytes()
        error = self.finish("art", "#非数字", expected=2)
        self.assertIn("需求编号", error)
        self.assertEqual(before, (self.art.read_bytes(), self.dev.read_bytes(), self.feed.read_bytes()))

    def test_retry_after_missing_feed(self):
        self.feed.unlink()
        error = self.finish("dev", "T-42", expected=3)
        self.assertIn("项目已保存，公司库更新未完成", error)
        saved = self.dev.read_text(encoding="utf-8")
        self.assertIn("## T-42 · 开发 · 已交付", saved)
        self.assertFalse(self.feed.exists())
        self.feed.write_text("# 最近交付\n", encoding="utf-8")
        self.finish("dev", "T-42")
        self.assertEqual(self.dev.read_text(encoding="utf-8"), saved)
        self.assertEqual(self.feed.read_text(encoding="utf-8").count("样例项目 / T-42 / 开发"), 1)


if __name__ == "__main__":
    unittest.main()
