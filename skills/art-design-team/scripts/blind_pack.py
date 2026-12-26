"""Package equal-size, sRGB review captures without source labels or EXIF."""

import argparse
import json
import random
import secrets
import shutil
import string
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    print("当前 Python 缺少 Pillow，请改用 Python 3.11 的 python（不要用 py -3）运行。", file=sys.stderr)
    sys.exit(1)

MEDIA_BIN = Path.home() / ".codex" / "skill-tools" / "oil-motion" / "bin"


def find_tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    fallback = MEDIA_BIN / f"{name}.exe"
    if fallback.is_file():
        return str(fallback)
    raise RuntimeError(f"找不到 {name}（PATH 及回退路径 {fallback} 均不可用）。")


def video_size(ffprobe: str, path: Path) -> str:
    cmd = [
        ffprobe, "-v", "error", "-select_streams", "V:0", "-show_entries", "stream=width,height",
        "-of", "csv=s=x:p=0", str(path),
    ]
    res = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
    size = res.stdout.strip()
    if res.returncode or not size or "0" in size.split("x"):
        raise ValueError(f"无法读取视频宽高：{path}。{res.stderr.strip()[-300:]}")
    return size


def strip_video_metadata(ffmpeg: str, src: Path, dst: Path) -> None:
    cmd = [
        ffmpeg,
        "-nostdin",
        "-y",
        "-i",
        str(src),
        "-map_metadata",
        "-1",
        "-map_chapters",
        "-1",
        "-c",
        "copy",
        str(dst),
    ]
    res = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    if res.returncode != 0:
        if dst.exists():
            dst.unlink(missing_ok=True)
        raise RuntimeError(f"ffmpeg 剥离视频元数据失败（退出码 {res.returncode}）：{res.stderr.strip()[-600:]}")


def gallery(groups, views, videos=()):
    """Only numbered output paths belong in the review page."""
    names = {"desktop": "桌面", "phone": "手机", "second": "下一段", "poster": "海报"}
    nav, panels = [], []
    for view in views:
        label = names.get(view, view)
        nav.append(f'<a href="#{view}">{label}</a>')
        pictures = []
        for letter in groups:
            src = f"{letter}/{view}.png"
            pictures.append(
                f'<figure><figcaption>{letter}</figcaption><a href="{src}" target="_blank" '
                f'rel="noopener"><img src="{src}" alt="{letter} · {label}" loading="lazy"></a></figure>'
            )
        panels.append(f'<section id="{view}"><h2>{label}</h2><div>{"".join(pictures)}</div></section>')
    for video in videos:
        label = f"{names.get(video, video)}视频"
        anchor = f"video-{video}"
        nav.append(f'<a href="#{anchor}">{label}</a>')
        clips = []
        for letter, item in groups.items():
            suffix = item["videos"][video].suffix.lower()
            src = f"{letter}/{video}{suffix}"
            clips.append(
                f'<figure><figcaption>{letter}</figcaption>'
                f'<video controls loop muted playsinline preload="metadata" src="{src}" '
                f'style="display:block;width:100%;max-width:100%;margin:auto;outline:1px solid #0001;background:#000"></video>'
                f'</figure>'
            )
        panels.append(f'<section id="{anchor}"><h2>{label}</h2><div>{"".join(clips)}</div></section>')
    page = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    return page.replace("<!--nav-->", "".join(nav)).replace("<!--panels-->", "".join(panels))


def _check_names(names, label):
    if len({v.casefold() for v in names}) != len(names) or not all(v.replace("-", "").isalnum() for v in names):
        raise ValueError(f"{label}名称须唯一，仅使用字母、数字和连字符。")


def collect(folders, views, videos=()):
    if len(folders) > len(string.ascii_uppercase) or len(set(folders)) != len(folders):
        raise ValueError("请给出 1–26 个不同的候选目录。")
    if not views and not videos:
        raise ValueError("请至少提供一个图片视图（--views）或视频视图（--videos）。")
    _check_names(views, "视图")
    _check_names(videos, "视频")
    view_ids = {v.casefold() for v in views}
    collisions = [v for v in videos if f"video-{v}".casefold() in view_ids]
    if collisions:
        raise ValueError(f"视频锚点与图片视图名冲突（video-<视频名>）：{', '.join(collisions)}，请重命名。")
    expected = {}
    video_exts = {}
    video_sizes = {}
    ffprobe = find_tool("ffprobe") if videos else None
    groups = []
    for folder in folders:
        images = {}
        for view in views:
            matches = [p for p in folder.iterdir() if p.stem == view and
                       p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
            if len(matches) != 1:
                raise ValueError(f"{folder} 中视图 {view} 需要一张同名截图。")
            with Image.open(matches[0]) as im:
                if getattr(im, "is_animated", False):
                    raise ValueError("动态素材请单独审阅，不能用第一帧代表。")
                if im.mode.startswith("I") and "transparency" in im.info:
                    raise ValueError(f"{view} 含高位深透明灰阶，请先导出 8 位 RGBA 截图。")
                frame = ImageOps.exif_transpose(im)
                if frame.size != expected.setdefault(view, frame.size):
                    raise ValueError(f"{view} 的视口不一致，请按相同尺寸重拍。")
            images[view] = matches[0]
        clips = {}
        for video in videos:
            matches = [p for p in folder.iterdir() if p.stem == video and
                       p.suffix.lower() in {".mp4", ".webm"}]
            if len(matches) != 1:
                raise ValueError(f"{folder} 中视频 {video} 需要一个同名 .mp4 或 .webm 文件。")
            ext = matches[0].suffix.lower()
            if ext != video_exts.setdefault(video, ext):
                raise ValueError(f"视频 {video} 在各候选中的扩展名不一致（{video_exts[video]} vs {ext}），请统一以防泄露来源。")
            size = video_size(ffprobe, matches[0])
            expected_size = video_sizes.setdefault(video, size)
            if size != expected_size:
                raise ValueError(f"{folder} 中视频 {video} 尺寸为 {size}，同名视频应为 {expected_size}，请按相同尺寸重录。")
            clips[video] = matches[0]
        groups.append({"images": images, "videos": clips})
    random.SystemRandom().shuffle(groups)
    return dict(zip(string.ascii_uppercase, groups, strict=False))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="新建的本轮目录")
    parser.add_argument("folders", type=Path, nargs="+", help="每个目录对应一个候选")
    parser.add_argument("--views", nargs="*", default=["desktop", "phone"])
    parser.add_argument("--videos", nargs="*", default=[])
    parser.add_argument("--key", type=Path, help="答案文件位置，默认在 ~/.codex/blind-keys/")
    args = parser.parse_args()
    try:
        out = args.out.resolve()
        key = (args.key or Path.home() / ".codex" / "blind-keys" /
               f"{out.name}-{secrets.token_hex(4)}.json").resolve()
        # A reviewer given the round folder (or its parent) must not come across the key.
        if key.is_relative_to(out) or out.is_relative_to(key.parent):
            raise ValueError("答案文件不能放在本轮目录内或其上级目录。")
        if key.exists():
            raise ValueError(f"答案文件已存在：{key}")
        ffmpeg = find_tool("ffmpeg") if args.videos else None
        groups = collect([p.resolve() for p in args.folders], args.views, args.videos)
        key_written = False
        args.out.mkdir(parents=True, exist_ok=False)
        try:
            for letter, group in groups.items():
                dest = args.out / "review" / letter
                dest.mkdir(parents=True)
                for view, path in group["images"].items():
                    with Image.open(path) as im:
                        frame = ImageOps.exif_transpose(im)
                        if im.format == "PNG" and frame.mode.startswith("I"):
                            # Scale 16-bit grayscale before Pillow can clip it to 255.
                            frame = frame.convert("I").point(lambda p: (p + 128) / 257).convert("L")
                        frame = frame.convert("RGBA")
                        frame.info.clear()
                        frame.save(dest / (view + ".png"))
                for video, path in group["videos"].items():
                    dst = dest / f"{video}{path.suffix.lower()}"
                    strip_video_metadata(ffmpeg, path, dst)
            (args.out / "review" / "index.html").write_text(
                gallery(groups, args.views, args.videos), encoding="utf-8"
            )
            key.parent.mkdir(parents=True, exist_ok=True)
            key_payload = (
                groups
                if args.videos
                else {letter: group["images"] for letter, group in groups.items()}
            )
            key.write_text(
                json.dumps(key_payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
            )
            key_written = True
        except BaseException:
            if not key_written:
                shutil.rmtree(args.out, ignore_errors=True)
            raise
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))
    kind_label = "图片/视频" if args.videos else "图片"
    print(f"{len(groups)} 份候选。仅交付 {args.out / 'review'} 中的{kind_label}给审稿人。")
    print(f"答案文件（结论冻结前勿打开或外传）：{key}")


if __name__ == "__main__":
    main()
