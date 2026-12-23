"""按项目汇总 Playwright Test JSON 报告，展开需要复核的执行记录。"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def cases(suites, parents=()):
    for suite in suites:
        titles = parents + (suite["title"],)
        for spec in suite["specs"]:
            name = " › ".join((*titles[1:], spec["title"]))
            for test in spec["tests"]:
                yield f'{spec["file"]}:{spec["line"]} {name}', test
        yield from cases(suite.get("suites", []), titles)


def classify(outcome, expected, attempts):
    if not attempts:
        return "未执行"
    if "interrupted" in attempts:
        return "中断"
    if outcome == "flaky":
        return "重试波动"
    if outcome == "skipped":
        return "跳过"
    if outcome == "expected" and attempts[-1] == expected:
        return "通过" if expected == "passed" else "预期内失败"
    return "不符预期"


def summarize(report):
    totals = Counter()
    projects = defaultdict(Counter)
    review = []
    stats = report["stats"]
    for name, test in cases(report["suites"]):
        project = test["projectId"] or test["projectName"] or "默认项目"
        expected = test["expectedStatus"]
        attempts = [result.get("status", "未知") for result in test["results"]]
        outcome = test["status"]
        label = classify(outcome, expected, attempts)
        totals[outcome] += 1
        projects[project][label] += 1
        if label != "通过" or len(attempts) > 1:
            history = " → ".join(attempts) or "无记录"
            review.append(f"[{project}] {label} {name}  预期 {expected}，实际 {history}")

    print(f'开始 {stats["startTime"]}　用例明细 {sum(totals.values())}　全局错误 {len(report["errors"])}')
    for reporter in report["config"]["reporter"]:
        if reporter[0] == "json" and len(reporter) > 1 and reporter[1].get("onlyFailures"):
            print("JSON 启用了 onlyFailures，普通通过项可能已省略，不能用此报告统计总覆盖范围。")
            break
    for project, counts in projects.items():
        print(f"[{project}]", "　".join(f"{key} {n}" for key, n in counts.items()))
    if not totals:
        print("没有用例明细，请核对是否收集到目标用例或仅导出了失败记录。")
    for key in ("expected", "unexpected", "flaky", "skipped"):
        if totals[key] != stats[key]:
            print(f"{key} 汇总 {stats[key]}，明细 {totals[key]}。请核对报告范围。")
    for line in review:
        print(line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Playwright Test JSON 文件")
    args = parser.parse_args()
    try:
        summarize(json.loads(args.report.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(f"无法读取 Playwright Test JSON 报告，{error}")
