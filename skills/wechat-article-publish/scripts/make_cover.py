#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给公众号文章生成 900×383 头图：底图 + 左侧压暗渐变 + 标签/主标题/副标题/高亮句。

用法（仓库根目录执行）：

    python skills/wechat-article-publish/scripts/make_cover.py \
        --bg "articles/2026/12/xxx/images/grid.webp" \
        --tag "COMFYUI · 本地实测" \
        --title "Ideogram 4.6 实测" \
        --subtitle "4090D 上跑 640 张提示词" \
        --highlight "大标题零错字 · 正文两行就崩" \
        --out "skills/wechat-mp-publish/.cache/covers/xxx-cover.jpg"

底图建议选一眼能看出主题的那张（抽样网格、主效果图）。竖构图人像裁 2.35:1 会切掉脸，尽量别用。
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

COVER_SIZE = (900, 383)
FONT_CANDIDATES = {
    "bold": [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf",
             "/System/Library/Fonts/STHeiti Medium.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"],
    "regular": [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc",
                "/System/Library/Fonts/STHeiti Light.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"],
}


def load_font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES[weight]:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    # 实在没有中文字体就退回默认字体，总比报错强
    return ImageFont.load_default(size)


def fit_font(draw: ImageDraw.ImageDraw, text: str, weight: str, size: int, max_width: int) -> ImageFont.FreeTypeFont:
    """从 size 往下缩，直到底边不超出 max_width。"""
    font = load_font(weight, size)
    while size > 12 and draw.textlength(text, font=font) > max_width:
        size -= 2
        font = load_font(weight, size)
    return font


def cover_crop(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    target_w, target_h = size
    ratio = max(target_w / im.width, target_h / im.height)
    resized = im.resize((round(im.width * ratio), round(im.height * ratio)), Image.LANCZOS)
    left = max(0, (resized.width - target_w) // 2)
    top = max(0, (resized.height - target_h) // 3)
    return resized.crop((left, top, left + target_w, top + target_h))


def left_shadow_overlay(size: tuple[int, int], strength: int = 245, reach: float = 0.74) -> Image.Image:
    w, h = size
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for x in range(w):
        alpha = int(strength * max(0.0, 1 - (x / (w * reach)) ** 0.85))
        draw.line([(x, 0), (x, h)], fill=(6, 16, 28, alpha))
    return overlay


def build(args: argparse.Namespace) -> Path:
    src = Path(args.bg)
    if not src.is_file():
        raise SystemExit(f"找不到底图：{src}")
    out = Path(args.out)

    base = cover_crop(Image.open(src).convert("RGB"), COVER_SIZE)
    img = Image.alpha_composite(base.convert("RGBA"), left_shadow_overlay(COVER_SIZE))

    draw = ImageDraw.Draw(img)
    x = 48
    avail = COVER_SIZE[0] - x - 40
    y = 36

    if args.tag:
        f_tag = fit_font(draw, args.tag, "bold", args.tag_size, avail - 30)
        tag_w = draw.textlength(args.tag, font=f_tag)
        draw.rounded_rectangle([x, y, x + tag_w + 30, y + 40], radius=20, fill=args.accent)
        draw.text((x + 15, y + 8), args.tag, font=f_tag, fill=(255, 255, 255))
        y += 46

    if args.title:
        f_title = fit_font(draw, args.title, "bold", args.title_size, avail)
        y = max(y + 24, 118)
        draw.text((x + 2, y + 3), args.title, font=f_title, fill=(0, 0, 0, 120))
        draw.text((x, y), args.title, font=f_title, fill=(255, 255, 255))
        y += int(args.title_size * 1.55)

    if args.subtitle:
        f_sub = fit_font(draw, args.subtitle, "regular", args.sub_size, avail)
        draw.text((x, y), args.subtitle, font=f_sub, fill=(214, 230, 244))
        y += int(args.sub_size * 1.8)

    if args.highlight:
        f_hi = fit_font(draw, args.highlight, "regular", args.sub_size, avail)
        draw.text((x, y), args.highlight, font=f_hi, fill=args.highlight_color)

    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, "JPEG", quality=92, optimize=True)
    return out


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="生成 900×383 公众号头图")
    parser.add_argument("--bg", required=True, help="底图路径（webp/png/jpg）")
    parser.add_argument("--out", required=True, help="输出 JPG 路径")
    parser.add_argument("--tag", default="", help="左上角小标签")
    parser.add_argument("--title", default="", help="主标题")
    parser.add_argument("--subtitle", default="", help="副标题")
    parser.add_argument("--highlight", default="", help="最后一行高亮句")
    parser.add_argument("--accent", default="#07c160", help="标签底色，#07c160 是微信绿")
    parser.add_argument("--highlight-color", default="#ffca60", help="高亮句颜色")
    parser.add_argument("--title-size", type=int, default=56)
    parser.add_argument("--sub-size", type=int, default=25)
    parser.add_argument("--tag-size", type=int, default=19)
    return parser.parse_args()


if __name__ == "__main__":
    path = build(parse_args())
    print(f"封面已生成：{path}（{path.stat().st_size} 字节，900×383）")