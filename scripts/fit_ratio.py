#!/usr/bin/env python3
"""把生成的图片统一到指定画幅（默认 3:4），用于修正出图比例不一致。

用法:
    python3 fit_ratio.py --in in.png --out out.png --ratio 3:4 --width 1080

策略:
    auto   先尝试居中裁切（若内容不被切到），否则用边缘底色竖向延展 + 接缝羽化 + 轻微纸纹噪点
    crop   强制裁切
    pad    强制延展
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageFilter, ImageDraw
    import numpy as np
except ImportError:
    sys.exit("需要 Pillow 和 numpy")


def parse_ratio(text):
    a, b = text.split(":")
    return float(a) / float(b)


def edge_color(arr):
    edges = np.concatenate([
        arr[0:6].reshape(-1, 3), arr[-6:].reshape(-1, 3),
        arr[:, 0:6].reshape(-1, 3), arr[:, -6:].reshape(-1, 3),
    ])
    return tuple(int(np.median(edges[:, i])) for i in range(3))


def do_crop(im, ratio):
    w, h = im.size
    if w / h > ratio:            # 太宽，裁两侧
        new_w = int(h * ratio)
        left = (w - new_w) // 2
        return im.crop((left, 0, left + new_w, h))
    else:                         # 太高，裁上下
        new_h = int(w / ratio)
        top = (h - new_h) // 2
        return im.crop((0, top, w, top + new_h))


def do_pad(im, ratio):
    w, h = im.size
    arr = np.asarray(im).astype(np.int16)
    bg = edge_color(arr)

    if w / h > ratio:             # 需要加高
        target_h = int(w / ratio)
        canvas = Image.new("RGB", (w, target_h), bg)
        off = (target_h - h) // 2
        canvas.paste(im, (0, off))
        seams = [off, off + h]
    else:                         # 需要加宽
        target_w = int(h * ratio)
        canvas = Image.new("RGB", (target_w, h), bg)
        off = (target_w - w) // 2
        canvas.paste(im, (off, 0))
        seams = None

    blurred = canvas.filter(ImageFilter.GaussianBlur(20))
    mask = Image.new("L", canvas.size, 0)
    d = ImageDraw.Draw(mask)
    if seams:
        for y in seams:
            d.rectangle([0, y - 26, canvas.size[0], y + 26], fill=255)
    else:
        for x in (off, off + w):
            d.rectangle([x - 26, 0, x + 26, canvas.size[1]], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(14))
    canvas = Image.composite(blurred, canvas, mask)

    ca = np.asarray(canvas).astype(np.float32)
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 2.2, (ca.shape[0], ca.shape[1], 1)).repeat(3, axis=2)
    canvas = Image.fromarray(np.clip(ca + noise, 0, 255).astype(np.uint8))
    return canvas


def main():
    ap = argparse.ArgumentParser(description="统一画幅")
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", dest="dst", required=True)
    ap.add_argument("--ratio", default="3:4", help="目标宽高比，默认 3:4")
    ap.add_argument("--width", type=int, default=1080, help="输出宽度，默认 1080")
    ap.add_argument("--mode", choices=["auto", "crop", "pad"], default="auto")
    args = ap.parse_args()

    src = Path(args.src)
    if not src.is_file():
        sys.exit(f"文件不存在: {src}")

    ratio = parse_ratio(args.ratio)
    im = Image.open(src).convert("RGB")
    w, h = im.size

    if abs(w / h - ratio) < 0.005:
        out_img = im
    elif args.mode == "crop":
        out_img = do_crop(im, ratio)
    elif args.mode == "pad":
        out_img = do_pad(im, ratio)
    else:
        out_img = do_pad(im, ratio)   # 默认延展，不切掉角色或尾巴

    out_h = int(round(args.width / ratio))
    out_img = out_img.resize((args.width, out_h), Image.LANCZOS)

    dst = Path(args.dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out_img.save(dst, quality=95)
    print(f"已输出 {dst}  ({args.width}x{out_h})")


if __name__ == "__main__":
    main()