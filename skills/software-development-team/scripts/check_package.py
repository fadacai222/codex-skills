"""按源 package.json 只读核对 npm 根版本、候选包版本和 ZIP 必需文件。"""

import argparse
import json
import lzma
import sys
import zlib
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def nonblank(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("不能为空或仅含空白字符")
    return value


def manifest(path, archive=None):
    try:
        data = archive.read(path) if archive else Path(path).read_bytes()
        return json.loads(data)
    except (OSError, ValueError, KeyError, BadZipFile, RuntimeError, zlib.error, lzma.LZMAError) as exc:
        raise ValueError(f"{path} 无法读取清单，{exc}") from exc


def version(data, location, expected=None):
    actual = data.get("version") if isinstance(data, dict) else None
    if not isinstance(actual, str) or not actual.strip() or (expected and actual != expected):
        found = "缺失" if actual is None else repr(actual)
        raise ValueError(f"{location} 的 version 期望 {expected or '非空字符串'}，实际 {found}")
    return actual


def check(args):
    expected = version(manifest(args.source), args.source)
    print(f"版本来源 {args.source} = {expected}")
    if args.lock:
        lock = manifest(args.lock)
        version(lock, args.lock, expected)
        if "packages" in lock:
            packages = lock["packages"]
            root = packages.get("") if isinstance(packages, dict) else None
            version(root, f'{args.lock} packages[""]', expected)
        print(f"根版本通过 {args.lock}")
    if args.unpacked:
        version(manifest(args.unpacked), args.unpacked, expected)
        print(f"解包版本通过 {args.unpacked}")
    if args.zip:
        path, member = args.zip
        print(f"候选包 {path}")
        with ZipFile(path) as archive:
            version(manifest(member, archive), member, expected)
            for name in args.require:
                try:
                    if archive.getinfo(name).is_dir():
                        raise ValueError(f"需要文件，实际为目录 {name}")
                except KeyError:
                    raise ValueError(f"缺少必需文件 {name}") from None
        print(f"包内版本通过 {member}，已核对必需文件 {len(args.require)} 个")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=nonblank, help="源 package.json")
    parser.add_argument("--lock", type=nonblank, help="npm 锁文件")
    parser.add_argument("--unpacked", type=nonblank, help="候选产物解包后的 package.json")
    parser.add_argument("--zip", type=nonblank, nargs=2, metavar=("ZIP", "MEMBER"),
                        help="ZIP 文件和包内 package.json 路径")
    parser.add_argument("--require", type=nonblank, action="append", default=[],
                        help="ZIP 内必需的文件路径，可重复")
    args = parser.parse_args()
    if args.require and not args.zip:
        parser.error("--require 需要 --zip")
    if not (args.lock or args.unpacked or args.zip):
        parser.error("请指定 --lock、--unpacked 或 --zip")
    try:
        check(args)
    except (ValueError, OSError, BadZipFile) as exc:
        sys.exit(f"检查失败：{exc}")


if __name__ == "__main__":
    main()
