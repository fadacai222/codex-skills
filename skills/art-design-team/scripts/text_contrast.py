# Copyright 2026 Google LLC
# SPDX-License-Identifier: Apache-2.0
# 改写自 google-gemini/demolab 的 layer_pipeline.mjs check-contrast（提交 19edd06）。
# 改动：移植为 Python/Pillow/NumPy，支持无字底图和局部取样，拒收透明图和越界坐标。
# 许可全文见 ../library/parallax/upstream/LICENSE。
"""检查图上文字与实际底图的对比度，用于海报、广告图、首屏截图。离线运行。

  python -B -X utf8 text_contrast.py poster.png --region "标题|#FFFFFF|120,200,960,320|72|700"
  python -B -X utf8 text_contrast.py poster.png --background blank.png --boxes boxes.json

--region 依次为 名称|文字颜色|左,上,右,下|字号px|字重，后两项可省，按 16px、400 计。
坐标用图片像素。boxes.json 为数组，字段 label color x0 y0 x1 y1 fontSize fontWeight。
退出码：0 全部通过，1 有未通过项或无法分离底色，2 参数或文件有误。
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

WEIGHTS = {"normal": 400, "bold": 700, "bolder": 700, "lighter": 300}
WORST_FACTOR = 0.85
_C = np.arange(256) / 255.0
LINEAR = np.where(_C <= 0.03928, _C / 12.92, ((_C + 0.055) / 1.055) ** 2.4)
LUMA = np.array([0.2126, 0.7152, 0.0722])


def luma(rgb: np.ndarray) -> np.ndarray:
    return LINEAR[rgb] @ LUMA


def parse_color(raw: str) -> tuple[np.ndarray, float]:
    text = str(raw).strip()
    if re.fullmatch(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", text):
        h = text[1:]
        if len(h) <= 4:
            h = "".join(c * 2 for c in h)
        rgb = np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)])
        return rgb, int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    m = re.fullmatch(r"rgba?\(([^)]+)\)", text, re.IGNORECASE)
    if m:
        try:
            parts = [float(v) for v in m[1].split(",")]
        except ValueError:
            parts = []
        if len(parts) in (3, 4) and all(0 <= v <= 255 for v in parts[:3]):
            alpha = parts[3] if len(parts) == 4 else 1.0
            if 0 <= alpha <= 1:
                return np.floor(np.array(parts[:3]) + 0.5).astype(int), alpha
    raise ValueError(f"不支持的颜色：{raw!r}，请用 #RRGGBB 或 rgba()")


def contrast_map(
    patch: np.ndarray, fg: np.ndarray, alpha: float, clean: bool
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """全框只分离一次字色，保留每个底色样本的位置。无字底图保留所有像素。"""
    mask = np.ones(patch.shape[:2], dtype=bool)
    if not clean:
        glyph = fg
        if alpha < 1:
            glyph = alpha * fg + (1 - alpha) * np.median(patch, axis=(0, 1))
        mask = ((patch - glyph) ** 2).sum(axis=2) > 38 * 38
    bg = patch[mask]
    bg_l = luma(bg)
    if alpha < 1:
        fg_l = luma(np.floor(alpha * fg + (1 - alpha) * bg + 0.5).astype(int))
    else:
        fg_l = luma(fg)
    ratios = np.full(mask.shape, np.nan)
    ratios[mask] = (np.maximum(fg_l, bg_l) + 0.05) / (np.minimum(fg_l, bg_l) + 0.05)
    return ratios, bg, bg_l


def starts(length: int, span: int) -> np.ndarray:
    """相邻窗口至少重叠一半，首尾贴边。"""
    end = max(0, length - span)
    return np.linspace(0, end, math.ceil(end / (span // 2)) + 1, dtype=int)


def half_up(value: float) -> int:
    return math.floor(value + 0.5)


def audit(img: np.ndarray, region: dict, args: argparse.Namespace) -> bool:
    img_h, img_w = img.shape[:2]
    label = str(region.get("label") or "文字")
    try:
        fg, alpha = parse_color(region["color"])
        x0, y0, x1, y1 = (half_up(float(region[k])) for k in ("x0", "y0", "x1", "y1"))
        raw_size = region.get("fontSize")
        size = 16 if raw_size in (None, "") else float(str(raw_size).lower().removesuffix("px"))
        raw_weight = str(region.get("fontWeight") or 400).lower()
        weight = WEIGHTS.get(raw_weight) or float(raw_weight)
    except KeyError as exc:
        raise ValueError(f"{label}：缺少字段 {exc}") from exc
    if not (0 <= x0 < x1 <= img_w and 0 <= y0 < y1 <= img_h):
        raise ValueError(f"{label}：坐标 {x0},{y0},{x1},{y1} 不在 {img_w}×{img_h} 的图片内")
    if x1 - x0 < 2 or y1 - y0 < 2:
        raise ValueError(f"{label}：文字框至少 2×2 像素")
    if not math.isfinite(size) or size <= 0:
        raise ValueError(f"{label}：字号须为正数")

    large = size >= 24 or (size >= 18.66 and weight >= 700)
    need = args.min_ratio or (3.0 if large else 4.5)
    floor = need * WORST_FACTOR
    title = f"{label}  {size:g}px  框 {x0},{y0},{x1},{y1}"
    ratios, bg, bg_l = contrast_map(img[y0:y1, x0:x1], fg, alpha, args.background is not None)
    w, h = x1 - x0, y1 - y0
    # 窗口约为 1/3 字号，能单独检查长价格中的一位数字。未给字号时按紧贴文字的短边取样。
    span = max(3, half_up((size if raw_size not in (None, "") else min(w, h)) / 3))
    xs = starts(w, span)
    cell_min = math.inf
    for y in starts(h, span):
        for x in xs:
            cell = ratios[y : y + span, x : x + span]
            samples = cell[~np.isnan(cell)]
            # 至少要有相当于短边一排的样本，避免只用几个深色杂点推断整片浅色底。
            if samples.size < min(cell.shape):
                print(
                    f"[未通过] {title}  局部 ({x0 + x},{y0 + y}) 无法区分文字与底色，"
                    "请用 --background 提供无字底图"
                )
                return False
            cell_min = min(cell_min, float(np.median(samples)))

    med, p15 = np.nanpercentile(ratios, (50, 15))
    bottom = ratios[min(h - 2, half_up(h * 0.7)) :]
    if np.count_nonzero(~np.isnan(bottom)) < min(bottom.shape):
        print(f"[未通过] {title}  末行无法区分文字与底色，请用 --background 提供无字底图")
        return False
    last = np.nanpercentile(bottom, 20)

    reasons = []
    for name, got, want in (
        ("整体", med, need),
        ("最差 15%", p15, floor),
        ("最差分区", cell_min, floor),
        ("末行", last, floor),
    ):
        if got < want:
            reasons.append(f"{name} {got:.2f}:1，要求 {want:.2f}:1")
    if not args.allow_busy_bg and (std := bg_l.std()) > args.max_luma_std:
        reasons.append(f"底图明暗跨度大（{std:.2f}，上限 {args.max_luma_std:.2f}）")

    print(
        f"[{'未通过' if reasons else '通过'}] {title}  "
        f"整体 {med:.2f}:1  最差分区 {cell_min:.2f}:1  末行 {last:.2f}:1"
    )
    if reasons:
        color = np.floor(np.median(bg, axis=0) + 0.5).astype(int)
        print(f"  底图中位色 #{''.join(f'{v:02X}' for v in color)}；" + "；".join(reasons))
    return not reasons


def parse_region(spec: str) -> dict:
    parts = [p.strip() for p in spec.split("|")]
    coords = parts[2].split(",") if 3 <= len(parts) <= 5 else []
    if len(coords) != 4:
        raise ValueError(f"--region 格式有误：{spec!r}")
    region = {"label": parts[0], "color": parts[1]}
    region.update(zip(("x0", "y0", "x1", "y1"), coords, strict=True))
    region.update(zip(("fontSize", "fontWeight"), parts[3:], strict=False))
    return region


def load_image(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)
        if im.convert("RGBA").getchannel("A").getextrema()[0] < 255:
            raise ValueError("图片含透明区域，请先合成到实际底色再检查")
        return np.asarray(im.convert("RGB"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("image", type=Path)
    parser.add_argument("--background", type=Path, help="同尺寸、同位置的无字底图")
    parser.add_argument("--region", action="append", default=[])
    parser.add_argument("--boxes", action="append", type=Path, default=[])
    parser.add_argument("--min-ratio", type=float, help="统一改用此对比度要求")
    parser.add_argument("--max-luma-std", type=float, default=0.2)
    parser.add_argument("--allow-busy-bg", action="store_true", help="不检查底图明暗跨度")
    args = parser.parse_args()
    try:
        regions = [parse_region(s) for s in args.region]
        for path in args.boxes:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            regions += data["boxes"] if isinstance(data, dict) else data
        if not regions:
            raise ValueError("至少给一个 --region 或 --boxes")
        img = load_image(args.image)
        if args.background is not None:
            bg = load_image(args.background)
            if bg.shape != img.shape:
                raise ValueError("无字底图与成图尺寸不一致")
            img = bg
        results = [audit(img, r, args) for r in regions]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    print(f"{sum(results)}/{len(results)} 项通过")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
