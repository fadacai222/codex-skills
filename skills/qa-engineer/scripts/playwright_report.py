"""按项目汇总 Playwright Test JSON 报告，展开需要复核的执行记录。"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


DEFAULT_LIMIT = 10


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
    if outcome == "skipped" or (outcome == "expected" and attempts[-1] == "skipped"):
        return "跳过"
    if outcome == "expected" and attempts[-1] == expected:
        if expected == "failed":
            return "预期内失败"
        if expected == "passed":
            return "通过" if len(attempts) == 1 else "重试后通过"
    return "不符预期"


def global_error(error):
    location = error.get("location")
    where = f'{location["file"]}:{location["line"]} ' if location else ""
    message = error.get("message") or error.get("value") or "详见原报告"
    first = message.strip().split("\n", 1)[0].rstrip()
    return f'全局错误 {where}{first[:120]}{"…" if len(first) > 120 else ""}'


def summarize(report, limit=DEFAULT_LIMIT):
    totals = Counter()
    projects = defaultdict(Counter)
    errors = report["errors"]
    urgent = [global_error(error) for error in errors[:limit]]
    review = []
    pending = len(errors)
    stats = report["stats"]
    for name, test in cases(report["suites"]):
        project = test["projectId"] or test["projectName"] or "默认项目"
        expected = test["expectedStatus"]
        attempts = [result.get("status", "未知") for result in test["results"]]
        outcome = test["status"]
        label = classify(outcome, expected, attempts)
        totals[outcome] += 1
        projects[project][label] += 1
        if label == "通过":
            continue
        pending += 1
        group = urgent if label in ("不符预期", "中断") else review
        if limit is None or len(group) < limit:
            history = " → ".join(attempts) or "无记录"
            group.append(f"[{project}] {label} {name}  预期 {expected}，实际 {history}")

    print(f'开始 {stats["startTime"]}　用例明细 {sum(totals.values())}　全局错误 {len(errors)}')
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
    for line in (urgent + review)[:limit]:
        print(line)
    if limit is not None and pending > limit:
        print(f"另有 {pending - limit} 条复核记录，使用 --all 查看全部。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Playwright Test JSON 文件")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--limit", type=int, default=DEFAULT_LIMIT,
                         help="最多显示几条复核记录，默认 %(default)s 条，0 仅汇总")
    options.add_argument("--all", action="store_const", const=None, dest="limit", help="显示全部复核记录")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 0:
        parser.error("--limit 不能小于 0")
    try:
        summarize(json.loads(args.report.read_text(encoding="utf-8-sig")), args.limit)
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
        parser.error(f"无法读取 Playwright Test JSON 报告，{error}")
