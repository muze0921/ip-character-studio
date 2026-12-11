#!/usr/bin/env python3
"""交付前一致性审计：清点素材、检查画幅、生成拼版预览图供自查。

用法:
    python3 check_package.py --dir ./<IP名>_IP资产包

输出:
    1. 终端打印每张图的尺寸与比例，标出 01_IP形象 里比例不一致的图
    2. 在目录下生成 _预览_contact_sheet.png，所有图带编号拼成一张
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("需要 Pillow")

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/arphic/uming.ttc",
]
THUMB_W = 420
COLS = 4
PAD = 18
LABEL_H = 46


def load_font(size=18):
    for path in FONT_CANDIDATES:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", dest="root", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        sys.exit(f"目录不存在: {root}")

    imgs = sorted([p for p in root.rglob("*")
                   if p.suffix.lower() in IMAGE_EXT and not p.name.startswith("_")])
    if not imgs:
        sys.exit("目录里没有图片")

    font = load_font(18)
    print(f"{'序号':<5}{'比例':<8}{'尺寸':<14}路径")
    ratios = {}
    for i, p in enumerate(imgs, 1):
        with Image.open(p) as im:
            w, h = im.size
        r = w / h
        ratios[p] = r
        flag = ""
        if "01_IP形象" in str(p) and abs(r - 0.75) > 0.02:
            flag = "  ← 不是 3:4，需校正"
        print(f"{i:<5}{r:<8.3f}{f'{w}x{h}':<14}{p.relative_to(root)}{flag}")

    bad = [p for p, r in ratios.items() if "01_IP形象" in str(p) and abs(r - 0.75) > 0.02]
    print()
    if bad:
        print(f"⚠ 01_IP形象 里有 {len(bad)} 张不是 3:4，交付前用 fit_ratio.py 校正")
    else:
        print("✓ 01_IP形象 画幅全部为 3:4")

    # 拼版
    rows = (len(imgs) + COLS - 1) // COLS
    sheet_w = COLS * (THUMB_W + PAD) + PAD
    sheet_h = rows * (THUMB_W + LABEL_H + PAD) + PAD
    sheet = Image.new("RGB", (sheet_w, sheet_h), (247, 244, 238))
    draw = ImageDraw.Draw(sheet)

    for i, p in enumerate(imgs):
        with Image.open(p) as im:
            im = im.convert("RGB")
            scale = THUMB_W / im.width
            thumb = im.resize((THUMB_W, max(1, int(im.height * scale))), Image.LANCZOS)
        col, row = i % COLS, i // COLS
        x = PAD + col * (THUMB_W + PAD)
        y = PAD + row * (THUMB_W + LABEL_H + PAD)
        sheet.paste(thumb, (x, y))
        label = f"{i + 1}. {p.name}"
        draw.text((x, y + thumb.height + 6), label[:26], fill=(40, 40, 40), font=font)

    out = root / "_预览_contact_sheet.png"
    sheet.save(out, quality=92)
    print(f"\n拼版预览已生成: {out}")


if __name__ == "__main__":
    main()