"""预览一次已结束构建的遗留文件。--apply 只回收该次登记且未变化的临时文件。"""

import argparse
import json
import os
from pathlib import Path
import stat
import sys

from disk_usage import is_link, linux_mounts


def private_dir(path, mounts):
    info = path.lstat()
    if (not stat.S_ISDIR(info.st_mode) or is_link(info)
            or path in mounts or os.path.ismount(path)):
        raise ValueError(f"保留非普通目录或挂载点 {path}")


def snapshot(job, *, pending=False):
    """只收录本次 tmp 下的普通文件。任何边界不明就保留整轮。"""
    if job.resolve(strict=True) != job:
        raise ValueError("运行目录入口已变化")
    mounts = linux_mounts()
    for folder in (job.parent, job, job / "tmp"):
        private_dir(folder, mounts)
    expected = {"tmp", "pending.json"} if pending else {"tmp"}
    if {entry.name for entry in job.iterdir()} != expected:
        raise ValueError("运行目录内还有其他内容，整轮保留")
    files, dirs = {}, []
    todo = [job / "tmp"]
    while todo:
        folder = todo.pop()
        dirs.append(folder)
        for path in folder.iterdir():
            info = path.lstat()
            if is_link(info) or path in mounts:
                raise ValueError(f"临时区包含链接或挂载 {path}")
            if stat.S_ISDIR(info.st_mode):
                private_dir(path, mounts)
                todo.append(path)
            elif stat.S_ISREG(info.st_mode):
                files[path.relative_to(job).as_posix()] = [info.st_size, info.st_mtime_ns]
            else:
                raise ValueError(f"保留特殊文件 {path}")
    return files, dirs


def reclaim(job, files, dirs):
    # 路径来自当前目录枚举。只移除已核对的普通文件及随后为空的目录。
    for name, expected in files.items():
        path = job / name
        info = path.lstat()
        if (is_link(info) or not stat.S_ISREG(info.st_mode)
                or [info.st_size, info.st_mtime_ns] != expected):
            raise ValueError(f"文件有变化，停止回收 {path}")
        path.unlink()
    for folder in reversed(dirs):
        folder.rmdir()


def finish(job, defer):
    files, dirs = snapshot(job)
    if not defer:
        try:
            reclaim(job, files, dirs)
            job.rmdir()
            print(f"已回收本轮临时区，移除 {len(files)} 个文件")
            return
        except (OSError, ValueError) as error:
            print(f"回收未完成，{error}", file=sys.stderr)
            if not (job / "tmp").is_dir():
                return
    # 只为延期或无法完整回收的任务留清单，不记录命令行和环境变量。
    with (job / "pending.json").open("x", encoding="utf-8") as stream:
        json.dump({"job": str(job), "files": files,
                   "dirs": [p.relative_to(job).as_posix() for p in dirs]},
                  stream, ensure_ascii=False)
    print(f'保留本轮目录，预览请运行 python -B -X utf8 "{Path(__file__).resolve()}" "{job}"')


def review(job, apply=False):
    if job.parent.name != ".codex-tmp" or not job.name.startswith("run-"):
        raise ValueError("只接受 run_build.py 输出的独立运行目录")
    job = job.absolute()
    if job.resolve(strict=True) != job:
        raise ValueError("路径含链接或非原始入口")
    record = job / "pending.json"
    if not record.is_file() or is_link(record.lstat()):
        raise ValueError("未找到已结束任务的清单，保留目录")
    data = json.loads(record.read_text(encoding="utf-8"))
    if data["job"] != str(job):
        raise ValueError("目标与原始运行目录不一致")
    files, dirs = snapshot(job, pending=True)
    recorded = set(data["dirs"])
    for folder in dirs:
        if folder.relative_to(job).as_posix() not in recorded:
            raise ValueError(f"发现新增目录，整轮保留 {folder}")
    changed = [name for name, meta in files.items() if data["files"].get(name) != meta]
    if changed:
        raise ValueError(f"发现 {len(changed)} 个新增或变化文件，整轮保留，如 {changed[0]}")
    total = sum(meta[0] for meta in files.values())
    size = f"{total:,} B" if total < 2**20 else f"{total / 2**20:.2f} MiB"
    print(f"目标 {job / 'tmp'}，普通文件 {len(files)} 个，逻辑大小 {size}")
    if not apply:
        print(f"仅预览，明细见 {record}")
        return
    reclaim(job, files, dirs)
    record.unlink()
    job.rmdir()
    print("已回收该次临时区")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("--apply", action="store_true", help="执行已获授权的这一次回收")
    args = parser.parse_args()
    try:
        review(args.job, args.apply)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"未完成，{error}", file=sys.stderr)
        sys.exit(1)
