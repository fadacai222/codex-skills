"""用本轮独占的临时区执行前台构建。完成后回收临时区，--defer 只登记待回收项。"""

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

from cleanup import finish, private_dir
from disk_usage import check_space, linux_mounts
from lifetime import run_command


def prepare(root, peak):
    root = root.resolve()
    if root == root.parent or ".codex-tmp" in (part.lower() for part in root.parts):
        raise ValueError("请指定独立的项目构建目录，不能是盘根或另一任务的临时区")
    base = next(p for p in (root, *root.parents) if p.exists())
    check_space(base, peak)
    root.mkdir(parents=True, exist_ok=True)
    runs, keep = root / ".codex-tmp", root / "keep"
    mounts = linux_mounts()
    for path in (runs, keep):
        path.mkdir(exist_ok=True)
        private_dir(path, mounts)
    job = Path(tempfile.mkdtemp(dir=runs, prefix="run-"))
    scratch = job / "tmp"
    scratch.mkdir()
    env = os.environ.copy()
    for key in ("TEMP", "TMP", "TMPDIR", "CODEX_BUILD_TMP"):
        env[key] = str(scratch)
    env["CODEX_BUILD_KEEP"] = str(keep)
    return job, env


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="项目专用、不会被清空或打包的工作目录")
    parser.add_argument("--peak-gib", type=float, default=0, help="预计新增峰值 GiB")
    parser.add_argument("--defer", action="store_true", help="保留临时文件，只生成清单")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- 前台命令及参数")
    args = parser.parse_args()
    cmd = args.command
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        parser.error("请在 -- 后提供构建命令")
    try:
        job, env = prepare(args.root, args.peak_gib)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"本轮临时区 {job / 'tmp'}", flush=True)
    try:
        code, idle = run_command(cmd, env)
    except KeyboardInterrupt:
        print(f"构建中断，保留待核实目录 {job}", file=sys.stderr)
        return 130
    except OSError as error:
        print(f"无法执行，{error}，保留目录 {job}", file=sys.stderr)
        return 1
    if not idle:
        print(f"仍有子进程或无法确认空闲，不回收 {job}", file=sys.stderr)
        return code
    try:
        finish(job, args.defer)
        if args.peak_gib:
            print(f"收尾后可用 {shutil.disk_usage(args.root).free / 2**30:.2f} GiB")
    except (OSError, ValueError) as error:
        print(f"未完成回收，{error}，请核对 {job}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
