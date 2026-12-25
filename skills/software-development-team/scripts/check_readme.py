"""Read-only checks for local images in a GitHub README in a commit, index or worktree."""
import argparse
import io
import os
import posixpath
import re
import subprocess
import sys
import warnings
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    from markdown_it import MarkdownIt
    from PIL import Image
except ImportError as exc:
    sys.exit(f"缺少依赖 {exc.name}，请在工具环境安装 markdown-it-py 和 Pillow。")


def nonblank(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("不能为空或仅含空白字符")
    return value


class GitFiles:
    """Read one Git source, preserving repository path casing."""

    def __init__(self, repo, index, ref, worktree):
        self.root = Path(repo).resolve(strict=True)
        self.root = Path(self.git("rev-parse", "--show-toplevel").decode().strip())
        self.files = {}
        if worktree:
            self.version = "worktree"
            entries = self.git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
            for name in entries.split(b"\0"):
                if name:
                    self.files[name.decode("utf-8", "surrogateescape")] = None
            return
        if index:
            self.version = "index"
            entries = self.git("ls-files", "-z", "--stage")
        else:
            self.version = self.git("rev-parse", "--verify", "--end-of-options",
                                    (ref or "HEAD") + "^{commit}").decode().strip()
            entries = self.git("ls-tree", "--full-tree", "-rz", self.version)
        for entry in entries.split(b"\0"):
            if not entry:
                continue
            meta, name = entry.split(b"\t", 1)
            fields = meta.decode().split()
            if index and fields[2] != "0":
                raise ValueError("暂存区存在未解决的冲突。")
            if fields[0] in {"100644", "100755"}:
                self.files[name.decode("utf-8", "surrogateescape")] = fields[1 if index else 2]

    def git(self, *args):
        env = {k: v for k, v in os.environ.items()
               if k not in {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"}}
        env.update(GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")
        p = subprocess.run(["git", "-C", str(self.root), *args], check=False, capture_output=True,
                           env=env, timeout=30)
        if p.returncode:
            raise ValueError(p.stderr.decode("utf-8", "replace").strip() or "Git 读取失败")
        return p.stdout

    def homepage(self):
        for folder in (".github", "", "docs"):
            matches = [f for f in self.files if posixpath.dirname(f) == folder
                       and re.fullmatch(r"readme(?:\.(?:md|markdown|mdown|mkd|rst|txt|adoc|rdoc|org|textile))?",
                                        posixpath.basename(f), re.IGNORECASE)
                       and (self.files[f] is not None or (self.root / f).is_file())]
            if len(matches) > 1:
                raise ValueError(f"同目录有多个首页候选 {matches}，核对 GitHub 后用 --readme 指定。")
            if matches:
                return matches[0]
        raise ValueError("当前 Git 版本缺少仓库首页 README。")

    def blob(self, path):
        if path not in self.files:
            similar = next((x for x in self.files if x.casefold() == path.casefold()), None)
            detail = f"大小写不符，实际为 {similar}" if similar else "路径不存在或没有纳入该版本"
            raise ValueError(f"{path}：{detail}")
        oid = self.files[path]
        if oid is None:
            file = self.root / path
            if not file.is_file():
                raise ValueError(f"{path} 工作区文件不存在。")
            size = file.stat().st_size
        else:
            size = int(self.git("cat-file", "-s", oid))
        if size > 32 * 1024 * 1024:
            raise ValueError(f"{path} 超出本工具的 32 MiB 单文件读取上限，请另行核验。")
        data = file.read_bytes() if oid is None else self.git("cat-file", "blob", oid)
        if not data or data.startswith(b"version https://git-lfs.github.com/spec/"):
            raise ValueError(f"{path} 是空文件或 LFS 指针，无法核实实际内容。")
        return data


class Pictures(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            values = dict(attrs)
            self.images.append(((values.get("src") or "").strip(),
                                (values.get("alt") or "").strip()))


def local_path(src, readme):
    parts = urlsplit(src)
    if parts.scheme.lower() in {"http", "https"} or src.startswith("//"):
        return None
    path = unquote(parts.path)
    if not path or parts.scheme or "\\" in path or re.match(r"^/?[a-zA-Z]:", path):
        raise ValueError("请改用仓库内的相对路径和正斜杠。")
    base = "" if path.startswith("/") else posixpath.dirname(readme)
    result = posixpath.normpath(posixpath.join(base, path.lstrip("/")))
    if result == ".." or result.startswith("../"):
        raise ValueError("图片路径已超出仓库。")
    return result


def verify_image(data, path, required):
    if path.lower().endswith(".svg") and not required:
        print(f"需预览 SVG 内容：{path}")
        return
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as img:
                img.verify()
            with Image.open(io.BytesIO(data)) as img:
                img.load()
                return img.size
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as exc:
        raise ValueError(f"{path} 无法完整解码，请换用有效的 PNG、JPEG 或 WebP 图像。") from exc


def check(args):
    tree = GitFiles(args.repo, args.index, args.ref, args.worktree)
    entry = args.readme or tree.homepage()
    if not entry.lower().endswith((".md", ".markdown", ".mdown", ".mkd")):
        raise ValueError(f"{entry} 并非受支持的 Markdown 文件，需按原格式核对首页。")
    print(f"检查 {tree.version} / {entry}")
    raw = tree.blob(entry)
    if not raw.strip() or len(raw) > 500 * 1024:
        raise ValueError("README 为空或超过 GitHub 展示上限，需核实实际显示范围。")
    html = MarkdownIt("commonmark", {"html": True}).enable("table").render(raw.decode("utf-8-sig"))
    parser = Pictures()
    parser.feed(html)
    parser.close()
    required = set(args.shot or [])
    seen, valid, errors = set(), set(), []
    remote = 0
    for src, alt in parser.images:
        try:
            path = local_path(src, entry)
            if path is None:
                remote += 1
                continue
            seen.add(path)
            if path in required and not alt:
                raise ValueError(f"{path} 缺少截图说明（alt）。")
            if path not in valid:
                size = verify_image(tree.blob(path), path, path in required)
                print(f"本地图：{path}" + (f"  {size[0]}x{size[1]}" if size else ""))
                valid.add(path)
        except ValueError as exc:
            errors.append(str(exc))
    errors.extend(f"README 正文未嵌入必需截图：{p}" for p in sorted(required - seen))
    if errors:
        raise ValueError("\n".join(errors))
    print(f"本地引用检查通过。必需截图 {len(required)} 张，另有 {remote} 个外部引用未联网检查。")
    if args.worktree:
        print("工作区预验收包含未暂存内容，发布前需核对实际提交。")
    print("仍需核对界面版本、隐私和目标页面的实际渲染。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=nonblank, default=".", help="本地 Git 仓库")
    parser.add_argument("--readme", type=nonblank, help="指定仓库根相对路径，默认按首页优先级选择")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--ref", type=nonblank, help="本地提交或标签，默认 HEAD")
    source.add_argument("--index", action="store_true", help="仅查暂存区")
    source.add_argument("--worktree", action="store_true", help="预验收工作区，包括未被忽略的新文件")
    ui = parser.add_mutually_exclusive_group(required=True)
    ui.add_argument("--shot", type=nonblank, action="append", help="必需截图的仓库根相对路径，可重复")
    ui.add_argument("--no-ui", action="store_true", help="项目没有图形界面")
    try:
        check(parser.parse_args())
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"检查失败：{exc}")


if __name__ == "__main__":
    main()
