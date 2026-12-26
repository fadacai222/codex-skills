"""美术团队常用视觉辅助工具：moodboard / safezone / brandcheck / imgcheck。

  python -B -X utf8 visual_tools.py moodboard out.png --item a.png "图一" --item b.png "图二"
  python -B -X utf8 visual_tools.py safezone in.png out_dir --platform meta-9x16
  python -B -X utf8 visual_tools.py brandcheck logo.svg out_dir --colors "#111111,#FFFFFF,#0A58CA"
  python -B -X utf8 visual_tools.py imgcheck a.png b.jpg --to-webp out_dir --quality 85
"""

from __future__ import annotations

import argparse
import html
import io
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps

RESVG_FALLBACK = Path.home() / "scoop" / "shims" / "resvg.exe"
MSYH_FONT = Path(r"C:\Windows\Fonts\msyh.ttc")
NOTO_FONT = Path(__file__).resolve().parent.parent / "library" / "assets" / "fonts" / "notosanssc" / "NotoSansSC-VF.ttf"

PLATFORMS = {
    "meta-4x5": {
        "ratio": 4 / 5,
        "label": "Meta 4:5",
        "margins": (0.06, 0.06, 0.06, 0.06),  # top, right, bottom, left
        "note": "四周 6% 安全边距",
    },
    "meta-9x16": {
        "ratio": 9 / 16,
        "label": "Meta 9:16",
        "margins": (0.14, 0.06, 0.35, 0.06),
        "note": "上 14% / 下 35% / 左右 6%",
    },
    "xhs-3x4": {
        "ratio": 3 / 4,
        "label": "小红书 3:4",
        "margins": (0.06, 0.06, 0.12, 0.06),
        "pagination_bottom": 0.06,
        "note": "四周 6%，底部 12%（含分页点）",
    },
    "douyin-9x16": {
        "ratio": 9 / 16,
        "label": "抖音 9:16",
        "margins": (0.12, 0.15, 0.32, 0.06),
        "note": "上 12% / 下 32% / 左 6% / 右 15%",
    },
    "wechat-cover": {
        "ratio": 900 / 383,
        "label": "公众号头图 900:383",
        "center_square": True,
        "note": "居中 1:1 裁切安全框",
    },
    "ecom-1x1": {
        "ratio": 1 / 1,
        "label": "电商 1:1",
        "margins": (0.05, 0.05, 0.05, 0.05),
        "note": "四周 5% 安全边距",
    },
}


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in (MSYH_FONT, NOTO_FONT):
        if candidate.is_file():
            try:
                return ImageFont.truetype(str(candidate), size)
            except OSError:
                continue
    return ImageFont.load_default()


def find_resvg() -> str | None:
    found = shutil.which("resvg")
    if found:
        return found
    if RESVG_FALLBACK.is_file():
        return str(RESVG_FALLBACK)
    return None


def parse_hex_color(raw: str) -> tuple[int, int, int] | None:
    s = raw.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s)
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def _lin(ch: int) -> float:
        s = ch / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def wcag_contrast(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)
    bright, dark = (l1, l2) if l1 >= l2 else (l2, l1)
    return (bright + 0.05) / (dark + 0.05)


def wcag_grade(ratio: float) -> str:
    if ratio >= 7.0:
        return "AAA"
    if ratio >= 4.5:
        return "AA正文"
    if ratio >= 3.0:
        return "AA大字/控件"
    return "不达标"


def rel_href(target: Path, base_dir: Path) -> str:
    try:
        rel = Path(os.path.relpath(target.resolve(), base_dir.resolve()))
        return "/".join(quote(part, safe="") for part in rel.parts)
    except ValueError:
        return target.resolve().as_uri()


def wrap_label(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    max_width: int,
    max_lines: int = 2,
) -> list[str]:
    clean = " ".join(text.splitlines()).strip()
    if not clean:
        return [""]
    lines: list[str] = []
    cur = ""
    i = 0
    while i < len(clean):
        ch = clean[i]
        trial = cur + ch
        tw = draw.textbbox((0, 0), trial, font=font)[2]
        if tw <= max_width or not cur:
            cur = trial
            i += 1
            continue
        lines.append(cur)
        cur = ""
        if len(lines) == max_lines - 1:
            break
    if i < len(clean):
        rest = clean[i:]
        if draw.textbbox((0, 0), rest, font=font)[2] <= max_width:
            lines.append(rest)
        else:
            ell = "…"
            buf = ""
            for ch in rest:
                if draw.textbbox((0, 0), buf + ch + ell, font=font)[2] <= max_width or not buf:
                    buf += ch
                else:
                    break
            lines.append(buf + ell)
    elif cur:
        lines.append(cur)
    return lines[:max_lines]


def cmd_moodboard(args: argparse.Namespace) -> int:
    items = args.item
    if not items:
        raise ValueError("至少需要传入一组 --item <图片> <标注>。")
    if args.cols < 1:
        raise ValueError("--cols 必须 >= 1。")
    if args.width < 320:
        raise ValueError("--width 必须 >= 320。")

    resolved_items: list[tuple[Path, str]] = []
    for img_str, label in items:
        p = Path(img_str).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"找不到图片：{p}")
        resolved_items.append((p, label))

    out_png = args.out_png.expanduser().resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)

    cols = min(args.cols, len(resolved_items))
    rows = math.ceil(len(resolved_items) / cols)
    pad = 36
    gap = 28
    card_pad = 16
    label_h = 62
    canvas_w = args.width
    cell_w = (canvas_w - pad * 2 - gap * (cols - 1)) // cols
    if cell_w < 80 + card_pad * 2:
        raise ValueError(f"单列宽度过窄（{cell_w}px），请增大 --width 或减小 --cols。")
    img_box_w = cell_w - card_pad * 2
    img_box_h = int(img_box_w * 0.75)
    cell_h = card_pad + img_box_h + label_h

    canvas_h = pad * 2 + rows * cell_h + (rows - 1) * gap
    canvas = Image.new("RGB", (canvas_w, canvas_h), "#F2F2F0")
    draw = ImageDraw.Draw(canvas)
    font = load_font(19)

    for idx, (img_path, label) in enumerate(resolved_items):
        r, c = divmod(idx, cols)
        x0 = pad + c * (cell_w + gap)
        y0 = pad + r * (cell_h + gap)
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], fill="#FFFFFF", outline="#E2E2DE", width=1)

        box_x = x0 + card_pad
        box_y = y0 + card_pad
        draw.rectangle([box_x, box_y, box_x + img_box_w, box_y + img_box_h], fill="#F7F7F5")

        with Image.open(img_path) as raw:
            im = ImageOps.exif_transpose(raw).convert("RGBA")
            scale = min(img_box_w / im.width, img_box_h / im.height)
            new_w = max(1, round(im.width * scale))
            new_h = max(1, round(im.height * scale))
            resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
            px = box_x + (img_box_w - new_w) // 2
            py = box_y + (img_box_h - new_h) // 2
            canvas.paste(resized.convert("RGB"), (px, py), resized.split()[3])

        wrapped = wrap_label(draw, label, font, img_box_w, max_lines=2)
        line_h = 24
        text_y = box_y + img_box_h + (label_h - len(wrapped) * line_h) // 2
        for li, line in enumerate(wrapped):
            bbox = draw.textbbox((0, 0), line, font=font)
            tw = bbox[2] - bbox[0]
            tx = x0 + max(card_pad, (cell_w - tw) // 2)
            draw.text((tx, text_y + li * line_h), line, fill="#222222", font=font)

    canvas.save(out_png)

    board_html = out_png.parent / "board.html"
    cards_html = []
    for img_path, label in resolved_items:
        href = html.escape(rel_href(img_path, out_png.parent), quote=True)
        esc_label = html.escape(label)
        cards_html.append(
            f'<figure><div class="frame"><img src="{href}" alt="{esc_label}" loading="lazy"></div>'
            f"<figcaption>{esc_label}</figcaption></figure>"
        )
    board_src = html.escape(quote(out_png.name, safe=""), quote=True)
    html_doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>情绪板</title>
<style>
  *{{box-sizing:border-box}}
  body{{margin:0;padding:28px;background:#F2F2F0;color:#222;font:15px/1.5 system-ui,"Microsoft YaHei",sans-serif}}
  h1{{margin:0 0 18px;font-size:20px;font-weight:650}}
  .overview{{width:100%;height:auto;display:block;border:1px solid #E2E2DE;background:#FFF;margin-bottom:24px}}
  .grid{{display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:20px}}
  figure{{margin:0;background:#FFF;border:1px solid #E2E2DE;padding:12px}}
  .frame{{aspect-ratio:4/3;background:#F7F7F5;display:flex;align-items:center;justify-content:center;overflow:hidden}}
  .frame img{{max-width:100%;max-height:100%;object-fit:contain}}
  figcaption{{text-align:center;margin-top:10px;font-size:14px}}
  @media(max-width:760px){{.grid{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<h1>情绪板（{len(resolved_items)} 项）</h1>
<img class="overview" src="{board_src}" alt="情绪板总览">
<div class="grid">
{"".join(cards_html)}
</div>
</body>
</html>
"""
    board_html.write_text(html_doc, encoding="utf-8")
    print(f"情绪板已保存：{out_png}（{canvas_w}x{canvas_h}）")
    print(f"配套网页：{board_html}")
    return 0


def cmd_safezone(args: argparse.Namespace) -> int:
    in_path = args.input_img.expanduser().resolve()
    if not in_path.is_file():
        raise FileNotFoundError(f"找不到输入图片：{in_path}")
    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = PLATFORMS[args.platform]

    with Image.open(in_path) as raw:
        has_alpha = raw.mode in ("RGBA", "LA", "PA") or (
            raw.mode in ("P", "L", "RGB") and "transparency" in raw.info
        )
        im = ImageOps.exif_transpose(raw).convert("RGBA")
        if has_alpha:
            base = Image.new("RGBA", im.size, (242, 242, 240, 255))
            im = Image.alpha_composite(base, im)
    w, h = im.size
    actual_ratio = w / h
    target_ratio = spec["ratio"]
    err = abs(actual_ratio - target_ratio) / target_ratio

    print(
        f"原图：{w}x{h}，实际比例：{actual_ratio:.4f}，目标比例（{args.platform}）：{target_ratio:.4f}，"
        f"误差：{err * 100:.2f}%"
    )
    if err > 0.03:
        print(
            f"WARNING: 实际比例与 {args.platform} 目标比例误差 {err * 100:.2f}% > 3%，"
            "不要直接硬裁，请按目标比例重新排版"
        )

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    red_fill = (220, 38, 38, 92)
    amber_fill = (234, 88, 12, 72)
    green_stroke = (22, 163, 74, 235)
    stroke_w = max(2, min(w, h) // 160)
    font = load_font(max(16, min(w, h) // 32))
    small_font = load_font(max(13, min(w, h) // 42))

    if spec.get("center_square"):
        side = min(w, h)
        sx0 = (w - side) // 2
        sx1 = sx0 + side
        sy0 = (h - side) // 2
        sy1 = sy0 + side
        if sx0 > 0:
            od.rectangle([0, 0, sx0, h], fill=red_fill)
            od.rectangle([sx1, 0, w, h], fill=red_fill)
        if sy0 > 0:
            od.rectangle([0, 0, w, sy0], fill=red_fill)
            od.rectangle([0, sy1, w, h], fill=red_fill)
        od.rectangle([sx0, sy0, sx1 - 1, sy1 - 1], outline=green_stroke, width=stroke_w)
        label_txt = "居中 1:1 安全框"
        od.text((sx0 + 10, sy0 + 10), label_txt, fill=(255, 255, 255, 255), font=font)
    else:
        mt, mr, mb, ml = spec["margins"]
        top_px = round(h * mt)
        right_px = round(w * mr)
        bottom_px = round(h * mb)
        left_px = round(w * ml)
        sx0, sy0 = left_px, top_px
        sx1, sy1 = w - right_px, h - bottom_px

        if top_px > 0:
            od.rectangle([0, 0, w, top_px], fill=red_fill)
        if bottom_px > 0:
            od.rectangle([0, h - bottom_px, w, h], fill=red_fill)
        if left_px > 0:
            od.rectangle([0, top_px, left_px, h - bottom_px], fill=red_fill)
        if right_px > 0:
            od.rectangle([w - right_px, top_px, w, h - bottom_px], fill=red_fill)

        if "pagination_bottom" in spec:
            page_top = h - bottom_px
            page_bot = h - round(h * spec["pagination_bottom"])
            od.rectangle([sx0, page_top, sx1, page_bot], fill=amber_fill)
            od.text((sx0 + 8, max(page_top + 4, 0)), "分页指示点避让区", fill=(255, 255, 255, 255), font=small_font)

        od.rectangle([sx0, sy0, max(sx0, sx1 - 1), max(sy0, sy1 - 1)], outline=green_stroke, width=stroke_w)
        od.text((sx0 + 10, sy0 + 10), f"{spec['label']} 安全区", fill=(255, 255, 255, 255), font=font)
        if top_px >= 28:
            od.text((10, 6), f"避让：{spec['note']}", fill=(255, 255, 255, 255), font=small_font)

    composed = Image.alpha_composite(im, overlay)
    safe_out = out_dir / f"{args.platform}-safezone.png"
    composed.convert("RGB").save(safe_out)

    thumb_w = 360
    thumb_h = max(1, round(h * (thumb_w / w)))
    thumb = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
    thumb_out = out_dir / f"{args.platform}-thumb360.png"
    thumb.save(thumb_out)

    print(f"安全区标注：{safe_out}")
    print(f"360px 缩略图：{thumb_out}")
    return 0


def render_svg_square(resvg: str, svg_path: Path, size: int, tmp_dir: Path) -> Image.Image:
    out_png = tmp_dir / f"icon-{size}.png"
    cmd_w = [resvg, "-w", str(size), str(svg_path), str(out_png)]
    res = subprocess.run(cmd_w, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0 or not out_png.is_file():
        raise RuntimeError(f"resvg 渲染失败（{size}px）：{res.stderr.strip()}")
    with Image.open(out_png) as im:
        rendered = im.convert("RGBA")
        rw, rh = rendered.size
    if rh > size:
        cmd_h = [resvg, "-h", str(size), str(svg_path), str(out_png)]
        res = subprocess.run(cmd_h, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not out_png.is_file():
            raise RuntimeError(f"resvg 渲染失败（按高 {size}px）：{res.stderr.strip()}")
        with Image.open(out_png) as im:
            rendered = im.convert("RGBA")
            rw, rh = rendered.size
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(rendered, ((size - rw) // 2, (size - rh) // 2))
    return canvas


def cmd_brandcheck(args: argparse.Namespace) -> int:
    svg_path = args.svg_path.expanduser().resolve()
    if not svg_path.is_file():
        raise FileNotFoundError(f"找不到 SVG：{svg_path}")
    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    resvg = find_resvg()
    if not resvg:
        raise RuntimeError(f"找不到 resvg（PATH 及回退路径 {RESVG_FALLBACK} 均不可用）。")

    raw_colors = [c.strip() for c in (args.colors or "").split(",") if c.strip()]
    valid_colors: list[tuple[str, tuple[int, int, int]]] = []
    for raw in raw_colors:
        rgb = parse_hex_color(raw)
        if rgb is None:
            print(f"WARNING: 忽略非法 hex 色值：{raw}", file=sys.stderr)
            continue
        norm = f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
        valid_colors.append((norm, rgb))

    brand_hex = valid_colors[0][0] if valid_colors else "#0A58CA"
    brand_rgb = valid_colors[0][1] if valid_colors else (10, 88, 202)
    sizes = (16, 32, 64, 128)

    with tempfile.TemporaryDirectory(prefix="brandcheck-") as tmp:
        tmp_dir = Path(tmp)
        icons = {sz: render_svg_square(resvg, svg_path, sz, tmp_dir) for sz in sizes}

    board_w, board_h = 980, 690
    board = Image.new("RGB", (board_w, board_h), "#F2F2F0")
    draw = ImageDraw.Draw(board)
    title_font = load_font(22)
    label_font = load_font(16)
    small_font = load_font(14)

    draw.text((32, 22), f"标识尺寸与底色检查：{svg_path.name}", fill="#111111", font=title_font)

    rows = [
        ("浅底 #FFFFFF", (255, 255, 255), "#222222"),
        ("深底 #111111", (17, 17, 17), "#EEEEEE"),
        (f"主色 {brand_hex}", brand_rgb, "#FFFFFF" if relative_luminance(brand_rgb) < 0.35 else "#111111"),
    ]
    col_x = [210, 350, 520, 740]
    row_y0 = 76
    row_h = 152

    for sz, cx in zip(sizes, col_x, strict=True):
        draw.text((cx + sz // 2 - 18, row_y0 - 24), f"{sz}px", fill="#444444", font=small_font)

    for idx, (label, bg_rgb, txt_color) in enumerate(rows):
        y = row_y0 + idx * (row_h + 12)
        draw.rectangle([32, y, board_w - 32, y + row_h], fill=bg_rgb, outline="#D4D4D0", width=1)
        draw.text((54, y + row_h // 2 - 10), label, fill=txt_color, font=label_font)
        for sz, cx in zip(sizes, col_x, strict=True):
            icon = icons[sz]
            iy = y + (row_h - sz) // 2
            rgba_bg = Image.new("RGBA", (sz, sz), bg_rgb + (255,))
            rgba_bg.alpha_composite(icon)
            board.paste(rgba_bg.convert("RGB"), (cx, iy))

    # 64px 圆形头像裁切预览（浅/深双底）
    avatar_y = row_y0 + len(rows) * (row_h + 12) + 8
    draw.rectangle([32, avatar_y, board_w - 32, board_h - 24], fill="#E9E9E6", outline="#D4D4D0", width=1)
    draw.text((54, avatar_y + 34), "64px 圆形头像裁切预览", fill="#222222", font=label_font)
    mask = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 63, 63], fill=255)
    for offset, (alabel, bg_rgb) in enumerate([("浅底", (255, 255, 255)), ("深底", (17, 17, 17))]):
        ax = 340 + offset * 180
        ay = avatar_y + 16
        circ = Image.new("RGBA", (64, 64), bg_rgb + (255,))
        circ.alpha_composite(icons[64])
        board.paste(circ.convert("RGB"), (ax, ay), mask)
        draw.ellipse([ax, ay, ax + 63, ay + 63], outline="#999999", width=1)
        draw.text((ax + 78, ay + 22), alabel, fill="#333333", font=small_font)

    out_png = out_dir / "mark-check.png"
    board.save(out_png)
    print(f"标识验证板：{out_png}")

    if len(valid_colors) >= 2:
        lines = [
            "# 品牌配色 WCAG 2.2 对比度矩阵",
            "",
            "计算基于未四舍五入的相对亮度与对比度阈值（`>=7.0` AAA、`>=4.5` AA正文、`>=3.0` AA大字/控件、`<3.0` 不达标）。",
            "",
            "| 前景 | 背景 | 对比度（原始值） | 等级 |",
            "|---|---|---|---|",
        ]
        for i in range(len(valid_colors)):
            for j in range(i + 1, len(valid_colors)):
                h1, rgb1 = valid_colors[i]
                h2, rgb2 = valid_colors[j]
                ratio = wcag_contrast(rgb1, rgb2)
                grade = wcag_grade(ratio)
                lines.append(f"| `{h1}` | `{h2}` | {ratio:.4f}:1 | {grade} |")
        matrix_path = out_dir / "contrast-matrix.md"
        matrix_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"对比度矩阵：{matrix_path}")
    else:
        print("未生成对比度矩阵：--colors 合法 hex 色值少于 2 个。")
    return 0


def detect_icc_info(im: Image.Image) -> tuple[bool, int, bool, str]:
    icc = im.info.get("icc_profile")
    if not icc:
        return False, 0, False, "无"
    desc = ""
    try:
        prof = ImageCms.ImageCmsProfile(io.BytesIO(icc))
        desc = (ImageCms.getProfileDescription(prof) or "").strip()
    except (OSError, ValueError, RuntimeError, ImageCms.PyCMSError):
        desc = ""
    probe = desc.lower() if desc else icc.decode("latin-1", errors="ignore").lower()
    negated = any(tok in probe for tok in ("non-srgb", "not srgb", "non srgb"))
    is_srgb = ("srgb" in probe) and not negated
    status = f"有（{len(icc)}B，{'sRGB' if is_srgb else '非sRGB或未知'}）"
    if desc:
        status = f"有（{len(icc)}B，{desc}）"
    return True, len(icc), is_srgb, status


def cmd_imgcheck(args: argparse.Namespace) -> int:
    to_webp = args.to_webp.expanduser().resolve() if args.to_webp else None
    if not (1 <= args.quality <= 100):
        raise ValueError("--quality 须在 1–100 之间。")
    paths = [Path(raw).expanduser().resolve() for raw in args.paths]
    if to_webp:
        sources: dict[str, Path] = {}
        for p in paths:
            name = p.stem.casefold()
            if name in sources:
                raise ValueError(f"输出文件名冲突：{sources[name]} 和 {p} 都会导出为 {p.stem}.webp，请改名或分目录导出。")
            sources[name] = p
        to_webp.mkdir(parents=True, exist_ok=True)

    for p in paths:
        if not p.is_file():
            raise FileNotFoundError(f"找不到文件：{p}")
        size_kib = p.stat().st_size / 1024.0
        with Image.open(p) as im:
            w, h = im.size
            fmt = im.format or "未知"
            mode = im.mode
            has_alpha = mode in ("RGBA", "LA", "PA") or (
                mode in ("P", "L", "RGB") and "transparency" in im.info
            )
            has_icc, _icc_len, is_srgb, icc_desc = detect_icc_info(im)
            exif = im.getexif()
            orientation = exif.get(274) if exif else None
            orient_note = f"{orientation}（需旋转纠正）" if orientation and orientation != 1 else (str(orientation) if orientation else "1/无")

            print(
                f"{p.name} | {w}x{h} | 格式={fmt} | 模式={mode} | "
                f"透明={'是' if has_alpha else '否'} | ICC={icc_desc} | "
                f"Orientation={orient_note} | 体积={size_kib:.1f} KiB"
            )

            if to_webp:
                frame = ImageOps.exif_transpose(im)
                icc_bytes = im.info.get("icc_profile")
                target_mode = "RGBA" if has_alpha else "RGB"
                if has_icc and not is_srgb and icc_bytes:
                    try:
                        src_prof = ImageCms.ImageCmsProfile(io.BytesIO(icc_bytes))
                        dst_prof = ImageCms.createProfile("sRGB")
                        alpha_band = None
                        work = frame
                        if has_alpha:
                            rgba = frame.convert("RGBA")
                            alpha_band = rgba.split()[3]
                            work = rgba.convert("RGB")
                        elif work.mode not in ("RGB", "CMYK", "L"):
                            work = work.convert("RGB")
                        conv = ImageCms.profileToProfile(work, src_prof, dst_prof, outputMode="RGB")
                        if alpha_band is not None:
                            conv = conv.convert("RGBA")
                            conv.putalpha(alpha_band)
                        frame = conv
                    except (OSError, ValueError, RuntimeError, ImageCms.PyCMSError) as exc:
                        print(f"  WARNING: {p.name} 未完成非 sRGB→sRGB ICC 转换（{exc}），输出已剥离原 ICC，可能偏色")
                        frame = frame.convert(target_mode)
                elif has_icc and not is_srgb:
                    print(f"  WARNING: {p.name} 含非 sRGB 标志但缺少 ICC 数据，输出已剥离原 ICC，可能偏色")
                    frame = frame.convert(target_mode)
                else:
                    frame = frame.convert(target_mode)

                out_file = to_webp / f"{p.stem}.webp"
                frame.info.clear()
                frame.save(out_file, format="WEBP", quality=args.quality, method=6)
                out_kib = out_file.stat().st_size / 1024.0
                print(f"  -> WebP 已导出：{out_file}（{out_kib:.1f} KiB，EXIF 已剥离）")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_mb = sub.add_parser("moodboard", help="生成等尺度对齐的情绪板 PNG 及配套 board.html")
    p_mb.add_argument("out_png", type=Path)
    p_mb.add_argument("--item", action="append", nargs=2, metavar=("IMAGE", "LABEL"), required=True)
    p_mb.add_argument("--cols", type=int, default=3)
    p_mb.add_argument("--width", type=int, default=1600)
    p_mb.set_defaults(func=cmd_moodboard)

    p_sz = sub.add_parser("safezone", help="叠加平台安全区遮罩并生成 360px 缩略图")
    p_sz.add_argument("input_img", type=Path)
    p_sz.add_argument("out_dir", type=Path)
    p_sz.add_argument("--platform", choices=list(PLATFORMS.keys()), required=True)
    p_sz.set_defaults(func=cmd_safezone)

    p_bc = sub.add_parser("brandcheck", help="SVG 标识多尺寸/底色验证板及 WCAG 2.2 对比度矩阵")
    p_bc.add_argument("svg_path", type=Path)
    p_bc.add_argument("out_dir", type=Path)
    p_bc.add_argument("--colors", default="", help='逗号分隔 hex 色值，例如 "#111111,#FFFFFF,#0A58CA"')
    p_bc.set_defaults(func=cmd_brandcheck)

    p_ic = sub.add_parser("imgcheck", help="检查图片元数据并可选批量转 WebP")
    p_ic.add_argument("paths", nargs="+")
    p_ic.add_argument("--to-webp", type=Path, help="输出 WebP 目录")
    p_ic.add_argument("--quality", type=int, default=85)
    p_ic.set_defaults(func=cmd_imgcheck)
    return parser


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
