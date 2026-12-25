"""在项目根目录用已安装的 Playwright Test 定向运行一个文件，保留独立报告。"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright_report import cases, summarize


def local_cli():
    for folder in (Path.cwd(), *Path.cwd().parents):
        for package in ("@playwright/test", "playwright"):
            cli = folder / "node_modules" / package / "cli.js"
            if cli.is_file():
                return cli
    raise ValueError("未找到项目本地的 Playwright Test，请使用项目原测试入口")


def check_target(report, spec):
    # 项目依赖里的准备步骤成功，不能代替目标文件的断言。
    root = Path(report["config"]["rootDir"])
    suites = [s for s in report["suites"] if (root / s["file"]).resolve() == spec]
    tests = [test for _, test in cases(suites)]
    if not tests:
        raise ValueError("报告中没有目标文件的用例，请核对文件、行号和项目")
    if report["errors"] or any(
        test["expectedStatus"] != "passed" or test["status"] != "expected" or
        [r["status"] for r in test["results"]] != ["passed"]
        for test in tests
    ):
        raise ValueError("目标存在跳过、重试或非普通通过项，或报告有全局错误")


def run(args):
    spec = args.spec.resolve()
    if not spec.is_file():
        raise ValueError(f"找不到测试文件 {spec}")
    # Playwright 的位置参数是正则，避免同名文件或方括号等扩大范围。
    selector = "^" + re.escape(spec.as_posix()) + "$"
    if args.line is not None:
        selector += f":{args.line}"
    cmd = ["node", str(local_cli()), "test", selector, "--reporter=json"]
    if args.project:
        cmd.append(f"--project={args.project}")
    if args.config:
        cmd.append(f"--config={args.config}")
    out = Path(tempfile.mkdtemp(prefix="qa-playwright-", dir=os.environ.get("CODEX_BUILD_KEEP") or None))
    report_path = out / "report.json"
    log = out / "run.log"
    cmd.append(f"--output={out / 'artifacts'}")
    env = dict(os.environ, PLAYWRIGHT_JSON_OUTPUT_FILE=str(report_path),
               PLAYWRIGHT_JSON_ONLY_FAILURES="false")
    print(f"本次证据 {out}", flush=True)
    with log.open("wb") as stream:
        result = subprocess.run(cmd, check=False, env=env, stdout=stream, stderr=subprocess.STDOUT)
    if not report_path.is_file():
        raise ValueError(f"未生成本次报告，Playwright 退出码 {result.returncode}，查 {log}")
    report = json.loads(report_path.read_text(encoding="utf-8-sig"))
    summarize(report)
    if result.returncode:
        print(f"Playwright 退出码 {result.returncode}，查 {log} 和 {report_path}", file=sys.stderr)
        return 1
    check_target(report, spec)
    print("目标用例单次通过。按原要求核对断言覆盖的业务结果。")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path, help="实际测试文件路径，不接受匹配表达式")
    parser.add_argument("--line", type=int, help="按 Playwright 声明行筛选，组或参数化声明可匹配多条")
    parser.add_argument("--project", help="Playwright 项目名，默认按配置运行")
    parser.add_argument("--config", help="项目配置文件路径")
    args = parser.parse_args()
    if args.line is not None and args.line < 1:
        parser.error("行号必须为正整数")
    try:
        return run(args)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"需复核：{error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
