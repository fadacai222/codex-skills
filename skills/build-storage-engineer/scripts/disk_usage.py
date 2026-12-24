"""只读检查构建空间，指定 --top 才盘点项目目录。"""

import argparse
import math
import os
from pathlib import Path
import re
import shutil
import stat
import sys


GIB = 1024 ** 3


def is_link(info):
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def linux_mounts():
    """同一设备的 bind mount 无法用 st_dev 区分。"""
    if sys.platform != "linux":
        return set()
    mounts = set()
    with open("/proc/self/mountinfo", "rb") as lines:
        for line in lines:
            raw = line.split()[4]
            path = re.sub(rb"\\([0-7]{3})", lambda m: bytes([int(m[1], 8)]), raw)
            mounts.add(Path(os.fsdecode(path)))
    return mounts


def check_space(path, peak_gib=0):
    """输出目标卷的容量与预计余量。建议档位不阻断构建。"""
    if not math.isfinite(peak_gib) or peak_gib < 0:
        raise ValueError("--peak-gib 须为非负有限数")
    if not os.fspath(path).strip():
        raise ValueError("请指定目录")
    path = Path(path).absolute()
    info = path.lstat()
    if is_link(info) or not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"请指定真实目录，跳过链接和非目录项 {path}")
    total, _, free = shutil.disk_usage(path)
    left = free / GIB - peak_gib
    high, medium, low = (200, 100, 50) if total >= 200 * GIB else (
        total / GIB * 0.2, total / GIB * 0.1, total / GIB * 0.05
    )
    if left < 0:
        advice = "空间不足"
    elif left < low:
        advice = "余量很低，先腾空间"
    elif left < medium:
        advice = "余量偏低，减少并行写入"
    elif left < high:
        advice = "留意并行写入"
    else:
        advice = "余量充足"
    forecast = f"预计峰值 {peak_gib:g} GiB  预计剩余 {left:.2f} GiB  " if peak_gib else ""
    print(f"{path}  总量 {total / GIB:.2f} GiB  可用 {free / GIB:.2f} GiB  "
          f"{forecast}{advice}", flush=True)
    if left < 0:
        raise ValueError("可用空间不足以容纳预计峰值")


def show_top(path, count):
    root = Path(path).absolute()
    for parent in reversed(root.parents):
        if is_link(parent.lstat()):
            raise ValueError(f"盘点路径经过链接 {parent}")
    root = root.resolve(strict=True)
    mounts = linux_mounts()
    if os.path.ismount(root) or root in mounts:
        raise ValueError("请指定项目子目录，不能盘点整盘或挂载点")

    device = root.stat().st_dev
    seen = set()
    sizes = []
    skipped = duplicates = 0
    for item in sorted(root.iterdir()):
        size = None
        pending = [item]
        while pending:
            child = pending.pop()
            try:
                # Windows 上 DirEntry.stat() 可能不提供硬链接计数和文件编号。
                info = child.lstat()
                if is_link(info) or info.st_dev != device or child in mounts:
                    skipped += 1
                    continue
                if stat.S_ISDIR(info.st_mode):
                    pending.extend(child.iterdir())
                    if child == item:
                        size = 0
                elif stat.S_ISREG(info.st_mode):
                    if info.st_nlink > 1:
                        key = (info.st_dev, info.st_ino)
                        if key in seen:
                            duplicates += 1
                            continue
                        seen.add(key)
                    size = (size or 0) + info.st_size
                else:
                    skipped += 1
            except OSError:
                skipped += 1
        if size is not None:
            sizes.append((item.name, size))

    print("一级子项文件逻辑大小（硬链接按名称顺序只计一次，非可释放空间）")
    for name, size in sorted(sizes, key=lambda row: -row[1])[:count]:
        print(f"{size:>16,} B  {name}")
    print(f"跳过链接、挂载点、特殊或不可读项 {skipped}，重复硬链接 {duplicates}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", metavar="DIR")
    parser.add_argument("--peak-gib", type=float, default=0, help="预计新增写入峰值（GiB）")
    parser.add_argument("--top", type=int, metavar="N", help="递归盘点并列出最大的 N 个一级子项")
    args = parser.parse_args(argv)
    try:
        if args.top is not None and args.top <= 0:
            raise ValueError("--top 须为正整数")
        check_space(args.directory, args.peak_gib)
        if args.top:
            show_top(args.directory, args.top)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
