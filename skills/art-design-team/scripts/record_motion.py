"""录制无人操作主片和动效开关切换短片，截取常规与减少动态画面。

  python -B -X utf8 record_motion.py index.html out_dir
  python -B -X utf8 record_motion.py https://example.com out_dir --views desktop phone --duration 4.0
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900, "is_mobile": False, "has_touch": False},
    "phone": {"width": 390, "height": 844, "is_mobile": True, "has_touch": True},
}
CHROME_FALLBACK = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
FFMPEG_FALLBACK = Path.home() / ".codex" / "skill-tools" / "oil-motion" / "bin" / "ffmpeg.exe"
FFPROBE_FALLBACK = Path.home() / ".codex" / "skill-tools" / "oil-motion" / "bin" / "ffprobe.exe"


def find_tool(name: str, fallback: Path | None = None) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    if fallback and fallback.is_file():
        return str(fallback)
    return None


def resolve_target(target: str) -> str:
    if "://" in target:
        return target
    path = Path(target).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"找不到本地文件：{path}")
    return path.as_uri()


def probe_duration(ffprobe: str | None, media_path: Path) -> float | None:
    if not ffprobe or not media_path.is_file():
        return None
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    try:
        res = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
    except subprocess.TimeoutExpired:
        return None
    if res.returncode != 0:
        return None
    raw = res.stdout.strip()
    if not raw or raw.upper() == "N/A":
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def probe_ffmpeg_duration(ffmpeg: str, media_path: Path) -> float | None:
    if not media_path.is_file():
        return None
    cmd = [ffmpeg, "-nostdin", "-hide_banner", "-i", str(media_path)]
    try:
        res = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
    except subprocess.TimeoutExpired:
        return None
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        return None
    h, mn, s = m.groups()
    return int(h) * 3600 + int(mn) * 60 + float(s)


def get_duration(ffmpeg: str, ffprobe: str | None, media_path: Path) -> float | None:
    dur = probe_duration(ffprobe, media_path)
    if dur is not None:
        return dur
    return probe_ffmpeg_duration(ffmpeg, media_path)


def transcode_mp4(
    ffmpeg: str,
    ffprobe: str | None,
    raw_webm: Path,
    out_mp4: Path,
    trim_sec: float,
    duration: float,
    fps: int,
) -> tuple[float, float | None, str | None]:
    warning: str | None = None
    actual_trim = max(0.0, trim_sec)
    raw_dur = get_duration(ffmpeg, ffprobe, raw_webm)

    def _run(ss: float) -> None:
        cmd = [
            ffmpeg,
            "-nostdin",
            "-y",
            "-ss",
            f"{ss:.3f}",
            "-i",
            str(raw_webm),
            "-t",
            f"{duration:.3f}",
            "-r",
            str(fps),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ]
        res = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        if res.returncode != 0:
            if out_mp4.exists():
                out_mp4.unlink(missing_ok=True)
            raise RuntimeError(f"ffmpeg 转码失败（退出码 {res.returncode}）：{res.stderr.strip()[-600:]}")

    min_ok = min(duration * 0.5, max(0.5, duration - 0.5))
    min_bytes = 1024
    if raw_dur is not None and raw_dur - actual_trim < min_ok:
        fallback_trim = max(0.0, raw_dur - duration)
        warning = (
            f"原始 webm 时长 {raw_dur:.3f}s，原裁剪起点 {actual_trim:.3f}s 会导致输出过短；"
            f"已回退起点为 {fallback_trim:.3f}s。"
        )
        print(f"WARNING: {warning}", file=sys.stderr)
        actual_trim = fallback_trim

    _run(actual_trim)
    out_dur = get_duration(ffmpeg, ffprobe, out_mp4)
    out_size = out_mp4.stat().st_size if out_mp4.is_file() else 0
    bad_output = (out_dur is not None and out_dur < min_ok) or out_size < min_bytes
    if bad_output and actual_trim > 0.0:
        fallback_trim = 0.0 if out_size < min_bytes else max(0.0, (raw_dur - duration) if raw_dur is not None else 0.0)
        if fallback_trim >= actual_trim:
            fallback_trim = 0.0
        warning = (
            f"初次裁剪（{actual_trim:.3f}s）输出异常（dur={out_dur}s, size={out_size}B）；"
            f"已回退起点为 {fallback_trim:.3f}s 重转。"
        )
        print(f"WARNING: {warning}", file=sys.stderr)
        actual_trim = fallback_trim
        _run(actual_trim)
        out_dur = get_duration(ffmpeg, ffprobe, out_mp4)
        out_size = out_mp4.stat().st_size if out_mp4.is_file() else 0

    if out_size < min_bytes or (out_dur is not None and out_dur <= 0.0):
        out_mp4.unlink(missing_ok=True)
        raise RuntimeError(
            f"转码输出无效（dur={out_dur}s, size={out_size}B），已清理损坏文件：{out_mp4}"
        )

    return actual_trim, out_dur, warning


def read_toggle_state(page, toggle_locator) -> dict:
    aria_pressed = toggle_locator.get_attribute("aria-pressed", timeout=3000)
    fx_values = page.locator("[data-fx]").evaluate_all(
        "els => els.map(el => el.getAttribute('data-fx-playing'))"
    )
    return {
        "aria_pressed": aria_pressed,
        "fx_playing": fx_values,
    }


def check_motion_toggle(page) -> dict:
    toggles = page.locator("[data-motion-toggle]")
    if toggles.count() == 0:
        return {"found": False}
    visible = page.locator("[data-motion-toggle]:visible")
    if visible.count() == 0:
        return {"found": True, "skipped": True, "reason": "按钮不可见"}
    target = visible.first
    try:
        if target.is_disabled(timeout=3000):
            return {"found": True, "skipped": True, "reason": "按钮已禁用"}
        initial = read_toggle_state(page, target)
        # 切换片保留点击前的运动和每次点击后的观察时间。
        page.wait_for_timeout(1000)
        target.click(timeout=3000)
        page.wait_for_timeout(2000)
        after_first = read_toggle_state(page, target)
        target.click(timeout=3000)
        page.wait_for_timeout(2000)
        after_second = read_toggle_state(page, target)
        return {
            "found": True,
            "initial": initial,
            "after_first_click": after_first,
            "after_second_click": after_second,
        }
    except Exception as exc:  # noqa: BLE001 - Playwright DOM 交互降级，记录首行原因
        return {"found": True, "skipped": True, "reason": str(exc).splitlines()[0][:240]}


def launch_browser(playwright):
    try:
        return playwright.chromium.launch(channel="chrome", headless=True)
    except Exception as first_exc:
        if not CHROME_FALLBACK.is_file():
            raise RuntimeError(
                f"无法通过 channel='chrome' 启动 Chrome，且回退路径不存在：{CHROME_FALLBACK}"
            ) from first_exc
        return playwright.chromium.launch(executable_path=str(CHROME_FALLBACK), headless=True)


def record_view(
    browser,
    ffmpeg: str,
    ffprobe: str | None,
    url: str,
    out_dir: Path,
    view: str,
    settle: float,
    duration: float,
    fps: int,
    do_toggle: bool,
    do_reduced: bool,
) -> dict:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    spec = VIEWPORTS[view]
    size = {"width": spec["width"], "height": spec["height"]}
    png_path = out_dir / f"{view}.png"
    mp4_path = out_dir / f"{view}.mp4"
    toggle_path: Path | None = None
    reduced_path = out_dir / f"{view}-reduced.png" if do_reduced else None
    console_errors: list[dict[str, str]] = []
    page_errors: list[dict[str, str]] = []
    failed_requests: list[dict[str, str]] = []
    toggle_result: dict | None = None
    phase = "normal"

    def open_page(context):
        page = context.new_page()
        page.on(
            "console",
            lambda msg: console_errors.append(
                {"phase": phase, "text": msg.text, "url": (msg.location or {}).get("url", "")}
            )
            if msg.type == "error"
            else None,
        )
        page.on(
            "pageerror",
            lambda error: page_errors.append({"phase": phase, "text": str(error), "url": page.url}),
        )
        page.on(
            "requestfailed",
            lambda req: failed_requests.append(
                {"phase": phase, "url": req.url, "method": req.method, "failure": str(req.failure or "")}
            ),
        )
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        try:
            page.wait_for_load_state("networkidle", timeout=5000)
        except PlaywrightTimeoutError:
            pass
        ready_at = time.monotonic()
        page.wait_for_timeout(settle * 1000)
        return page, ready_at

    with tempfile.TemporaryDirectory(prefix=f"rec-{view}-") as tmp:
        tmp_dir = Path(tmp)
        context = browser.new_context(
            viewport=size,
            is_mobile=spec["is_mobile"],
            has_touch=spec["has_touch"],
            record_video_dir=str(tmp_dir),
            record_video_size=size,
        )
        context_created_at = time.monotonic()
        try:
            page, ready_at = open_page(context)
            page.screenshot(path=str(png_path))
            rec_start = time.monotonic()
            page.wait_for_timeout(max(0.0, duration) * 1000)
            if do_toggle:
                phase = "toggle"
                toggle_start = time.monotonic()
                toggle_result = check_motion_toggle(page)
                toggle_duration = time.monotonic() - toggle_start
            video_obj = page.video
        finally:
            context.close()

        if video_obj is None:
            raise RuntimeError(f"视图 {view} 未生成录屏文件。")
        raw_webm = Path(video_obj.path())
        trim_sec = max(0.0, rec_start - context_created_at)
        try:
            actual_trim, out_dur, trim_warning = transcode_mp4(
                ffmpeg, ffprobe, raw_webm, mp4_path, trim_sec, duration, fps
            )
            if toggle_result and "after_second_click" in toggle_result:
                toggle_path = out_dir / f"{view}-toggle.mp4"
                _, clip_duration, warning = transcode_mp4(
                    ffmpeg, ffprobe, raw_webm, toggle_path, toggle_start - context_created_at, toggle_duration, fps
                )
                toggle_result["mp4_duration"] = round(clip_duration, 3) if clip_duration is not None else None
                if warning:
                    toggle_result["trim_warning"] = warning
        finally:
            raw_webm.unlink(missing_ok=True)

    if do_reduced and reduced_path is not None:
        phase = "reduced"
        r_context = browser.new_context(
            viewport=size,
            is_mobile=spec["is_mobile"],
            has_touch=spec["has_touch"],
            reduced_motion="reduce",
        )
        try:
            r_page, _ = open_page(r_context)
            r_page.screenshot(path=str(reduced_path))
        finally:
            r_context.close()

    entry = {
        "view": view,
        "viewport": size,
        "mp4": str(mp4_path),
        "toggle_mp4": str(toggle_path) if toggle_path else None,
        "png": str(png_path),
        "reduced_png": str(reduced_path) if reduced_path else None,
        "ready_sec": round(ready_at - context_created_at, 3),
        "trim_sec": round(actual_trim, 3),
        "duration": duration,
        "mp4_duration": round(out_dur, 3) if out_dur is not None else None,
        "mp4_size_bytes": mp4_path.stat().st_size if mp4_path.is_file() else 0,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
        "toggle_check": toggle_result,
    }
    if trim_warning:
        entry["trim_warning"] = trim_warning
    return entry


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("target", help="本地 HTML 路径或 URL")
    parser.add_argument("out_dir", type=Path, help="本轮输出目录，不能含上轮录制结果")
    parser.add_argument("--views", nargs="+", default=["desktop", "phone"], help="视口：desktop / phone")
    parser.add_argument("--settle", type=float, default=2.5, help="首屏静置秒数（默认 2.5）")
    parser.add_argument("--duration", type=float, default=6.0, help="录屏时长秒数（默认 6.0）")
    parser.add_argument("--fps", type=int, default=25, help="输出帧率（默认 25）")
    parser.add_argument(
        "--check-toggle",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="录制 [data-motion-toggle] 两次切换（默认开启），需回看画面确认暂停和恢复",
    )
    parser.add_argument(
        "--reduced-motion",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="另拍 prefers-reduced-motion: reduce 截图（默认开启）",
    )
    args = parser.parse_args()
    unknown = [v for v in args.views if v not in VIEWPORTS]
    if unknown:
        parser.error(f"未知视口：{', '.join(unknown)}（仅支持 {', '.join(VIEWPORTS)}）")
    if args.settle < 0:
        parser.error("--settle 不能为负数。")
    if args.duration <= 0:
        parser.error("--duration 必须大于 0。")
    if args.fps <= 0:
        parser.error("--fps 必须大于 0。")
    return args


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = parse_args()

    try:
        url = resolve_target(args.target)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    ffmpeg = find_tool("ffmpeg", FFMPEG_FALLBACK)
    if not ffmpeg:
        print(f"找不到 ffmpeg（PATH 及回退路径 {FFMPEG_FALLBACK} 均不可用）。", file=sys.stderr)
        return 1
    ffprobe = find_tool("ffprobe", FFPROBE_FALLBACK)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("当前 Python 缺少 playwright，请改用 Python 3.11 的 python 运行。", file=sys.stderr)
        return 1

    out_dir = args.out_dir.resolve()
    outputs = ["motion-report.json"] + [
        f"{view}{suffix}" for view in VIEWPORTS for suffix in (".mp4", "-toggle.mp4", "-reduced.png")
    ]
    if any((out_dir / name).exists() for name in outputs):
        print(f"{out_dir} 已有录制结果，请为本轮指定新目录，一次录完所需视口。", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []

    with sync_playwright() as p:
        browser = launch_browser(p)
        try:
            for view in args.views:
                info = record_view(
                    browser=browser,
                    ffmpeg=ffmpeg,
                    ffprobe=ffprobe,
                    url=url,
                    out_dir=out_dir,
                    view=view,
                    settle=args.settle,
                    duration=args.duration,
                    fps=args.fps,
                    do_toggle=args.check_toggle,
                    do_reduced=args.reduced_motion,
                )
                results.append(info)
                print(
                    f"[{view}] mp4={info['mp4_size_bytes']}B "
                    f"trim={info['trim_sec']}s dur={info['mp4_duration']}s "
                    f"errors={len(info['console_errors']) + len(info['page_errors'])} "
                    f"failed={len(info['failed_requests'])}"
                )
        finally:
            browser.close()

    report = {
        "url": url,
        "generated_at": datetime.now(UTC).isoformat(),
        "views": results,
    }
    report_path = out_dir / "motion-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"报告已写入：{report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
