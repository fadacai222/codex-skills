"""Run with python -B -X utf8 -m unittest discover -s tests -p test_playwright_report.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/qa-engineer/scripts/playwright_report.py"


class PlaywrightReport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "运行 1.json"
        self.specs = []
        self.report = {
            "config": {"reporter": [["json"]]},
            "suites": [{"title": "save.spec.ts", "specs": [], "suites": [
                {"title": "保存", "specs": self.specs},
            ]}],
            "errors": [],
            "stats": {"startTime": "2026-01-02T03:04:05Z", "expected": 0,
                      "skipped": 0, "unexpected": 0, "flaky": 0},
        }

    def add_case(self, title, outcome, *attempts, expected="passed", project="web"):
        test = {
            "projectId": project, "projectName": project, "status": outcome,
            "expectedStatus": expected, "results": [{"status": status} for status in attempts],
        }
        self.specs.append({"file": "save.spec.ts", "line": len(self.specs) + 1,
                           "title": title, "tests": [test]})
        self.report["stats"][outcome] += 1

    def cli(self, *options):
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", SCRIPT, self.path, *options],
            cwd=self.path.parent, check=False, capture_output=True, encoding="utf-8",
        )

    def summary(self, *options):
        data = json.dumps(self.report, ensure_ascii=False).encode("utf-8-sig")
        self.path.write_bytes(data)
        result = self.cli(*options)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.path.read_bytes(), data)
        return result.stdout

    def test_project_counts_and_attempt_history(self):
        self.add_case("正常", "expected", "passed", project="")
        self.add_case("已知缺陷", "expected", "failed", expected="failed")
        self.add_case("意外成功", "unexpected", "passed", expected="failed")
        self.add_case("禁用", "skipped", "skipped", expected="skipped")
        self.add_case("无结果", "skipped")
        self.add_case("取消", "skipped", "interrupted")
        self.add_case("超时", "flaky", "timedOut", "passed")
        self.add_case("串行重跑", "expected", "passed", "passed")
        out = self.summary()
        self.assertIn("用例明细 8", out)
        self.assertIn("[默认项目] 通过 1", out)
        self.assertNotIn("正常", out)
        self.assertNotIn("[web] 通过", out)
        self.assertIn("预期内失败 save.spec.ts:2 保存 › 已知缺陷", out)
        self.assertIn("不符预期 save.spec.ts:3 保存 › 意外成功", out)
        self.assertIn("跳过 save.spec.ts:4", out)
        self.assertIn("未执行 save.spec.ts:5", out)
        self.assertIn("中断 save.spec.ts:6", out)
        self.assertIn("重试波动 save.spec.ts:7", out)
        self.assertIn("timedOut → passed", out)
        self.assertIn("重试后通过 save.spec.ts:8", out)
        self.assertNotIn("请核对报告范围", out)

    def test_limit_preserves_counts_and_prioritizes_errors(self):
        for i in range(50):
            self.add_case(f"跳过{i}", "skipped", "skipped")
        self.add_case("阻断", "unexpected", "failed")
        self.report["errors"] = [{"location": {"file": "setup.ts", "line": 42},
                                  "message": "初始化失败\n大段日志", "stack": "调用栈"}]
        out = self.summary()
        self.assertIn("[web] 跳过 50", out)
        self.assertIn("全局错误 setup.ts:42 初始化失败", out)
        self.assertNotIn("大段日志", out)
        self.assertNotIn("调用栈", out)
        self.assertIn("阻断", out)
        self.assertEqual(out.count("保存 ›"), 9)
        self.assertIn("另有 42 条", out)
        self.assertIn("--all", out)
        short = self.summary("--limit", "2")
        self.assertIn("阻断", short)
        self.assertNotIn("跳过0", short)
        full = self.summary("--all")
        self.assertEqual(full.count("保存 ›"), 51)
        self.assertNotIn("另有", full)

    def test_partial_report_warnings_survive_summary_only(self):
        self.report["config"]["reporter"] = [["list"], ["json", {"onlyFailures": True}]]
        self.report["suites"] = []
        out = self.summary()
        self.assertIn("onlyFailures", out)
        self.assertIn("没有用例明细", out)
        self.report["stats"]["expected"] = 4
        self.report["errors"] = [{"message": "收集失败"}]
        out = self.summary("--limit", "0")
        self.assertIn("expected 汇总 4，明细 0", out)
        self.assertIn("全局错误 1", out)
        self.assertNotIn("收集失败", out)
        self.assertIn("另有 1 条", out)

    def test_bad_input_reports_cli_error(self):
        self.path.write_text("{", encoding="utf-8")
        result = self.cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("无法读取", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        result = self.cli("--limit", "-1")
        self.assertIn("--limit 不能小于 0", result.stderr)


if __name__ == "__main__":
    unittest.main()
