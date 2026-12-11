#!/usr/bin/env python3
"""把 9 张图拼成 3x3 九宫格。

用法:
    python3 grid_3x3.py --out ip_grid.png a.png b.png c.png d.png e.png f.png g.png h.png i.png

可选参数:
    --cell 1024        每格边长（默认取所有图中方形化后的最大边长）
    --gap 16           格间距像素
    --bg "#FFFFFF"     间距与底板颜色

行为: 每张图先居中裁成正方形（不拉伸变形），再缩放到统一格边长。
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("需要 Pillow: pip install pillow")


def parse_color(text):
    text = text.strip().lstrip("#")
    if len(text) == 6:
        return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))
    if len(text) == 3:
        return tuple(int(c * 2, 16) for c in text)
    raise argparse.ArgumentTypeError(f"无法识别的颜色: {text}")


def square_crop(img):
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))


def main():
    ap = argparse.ArgumentParser(description="拼 3x3 九宫格")
    ap.add_argument("images", nargs="+", help="9 张图片，顺序即排列顺序")
    ap.add_argument("--out", required=True, help="输出文件路径")
    ap.add_argument("--cell", type=int, default=0, help="每格边长，默认自动取最大")
    ap.add_argument("--gap", type=int, default=16, help="格间距")
    ap.add_argument("--bg", type=parse_color, default=(255, 255, 255), help="间距颜色")
    args = ap.parse_args()

    if len(args.images) != 9:
        sys.exit(f"需要正好 9 张图，当前 {len(args.images)} 张")

    paths = [Path(p) for p in args.images]
    for p in paths:
        if not p.is_file():
            sys.exit(f"文件不存在: {p}")

    tiles = []
    for p in paths:
        img = Image.open(p)
        img = img.convert("RGBA")
        img = square_crop(img)
        tiles.append(img)

    cell = args.cell or max(max(t.size) for t in tiles)
    gap = args.gap
    total = cell * 3 + gap * 4

    canvas = Image.new("RGB", (total, total), args.bg)
    for idx, tile in enumerate(tiles):
        tile = tile.resize((cell, cell), Image.LANCZOS)
        row, col = divmod(idx, 3)
        x = gap + col * (cell + gap)
        y = gap + row * (cell + gap)
        canvas.paste(tile, (x, y), tile if tile.mode == "RGBA" else None)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=95)
    print(f"已生成: {out}  ({total}x{total})")


if __name__ == "__main__":
    main()