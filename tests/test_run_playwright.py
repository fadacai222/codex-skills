"""定向执行的判定只看本次报告和目标文件。"""
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/qa-engineer/scripts"
sys.path.insert(0, str(SCRIPTS))
import run_playwright as runner  # noqa: E402

sys.path.pop(0)


def suite(filename, *attempts, status="expected", expected="passed"):
    test = {"status": status, "expectedStatus": expected,
            "results": [{"status": value} for value in attempts]}
    spec = {"file": filename, "line": 2, "title": "保存后再用", "tests": [test]}
    return {"title": filename, "file": filename, "specs": [spec]}


class TargetedRun(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.spec = self.root / "保存 [1].spec.ts"
        self.report = {"config": {"rootDir": str(self.root)}, "errors": [],
                       "suites": [suite("setup.ts", "passed")]}

    def test_setup_alone_cannot_pass(self):
        with self.assertRaises(ValueError):
            runner.check_target(self.report, self.spec)
        self.report["suites"].append(suite(self.spec.name, "passed"))
        runner.check_target(self.report, self.spec)
        self.report["errors"].append({"message": "teardown"})
        with self.assertRaises(ValueError):
            runner.check_target(self.report, self.spec)

    def test_skipped_and_retried_require_review(self):
        for item in [
            suite(self.spec.name, "skipped", status="skipped", expected="skipped"),
            suite(self.spec.name, "failed", "passed", status="flaky"),
            suite(self.spec.name, "failed", expected="failed"),
            suite(self.spec.name, "passed", "passed"),
        ]:
            with self.subTest(item=item), self.assertRaises(ValueError):
                runner.check_target({**self.report, "suites": [*self.report["suites"], item]}, self.spec)

    def test_missing_new_report_ignores_old_results(self):
        self.spec.touch()
        old = self.root / "report.json"
        old.write_text("old report", encoding="utf8")
        args = SimpleNamespace(spec=self.spec, project="chrome", line=2, config=None)
        keep = self.root / "keep"
        keep.mkdir()
        with patch.object(runner, "local_cli", return_value="cli.js"), \
             patch.dict(os.environ, CODEX_BUILD_KEEP=str(keep)), \
             patch("tempfile.tempdir", str(self.root)), \
             patch("subprocess.run", return_value=CompletedProcess([], 0)) as process, \
             redirect_stdout(StringIO()), self.assertRaisesRegex(ValueError, "未生成"):
            runner.run(args)
        target = Path(process.call_args.kwargs["env"]["PLAYWRIGHT_JSON_OUTPUT_FILE"])
        self.assertEqual(target.parent.parent, keep)
        self.assertTrue((target.parent / "run.log").is_file())
        self.assertNotEqual(target, old)
        self.assertEqual(old.read_text(encoding="utf8"), "old report")


if __name__ == "__main__":
    unittest.main()
