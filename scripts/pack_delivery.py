#!/usr/bin/env python3
"""把 IP 资产打成可交付的压缩包。

目录约定（缺哪项跳过哪项，不报错）:

    <工作目录>/
    ├── 01_IP形象/       基准图、年龄变体等角色图
    ├── 02_衍生物料/     九宫格、穿搭表情、文创效果图
    ├── 03_设定档案/     设定卡 .md（会同时生成 .pdf）

用法:
    python3 pack_delivery.py --dir ./鹿岑_IP资产包 --name 鹿岑_IP资产包
    # 续做增量包（不建 01/02/03 标准目录，只打现有内容）
    python3 pack_delivery.py --dir ./鹿岑_增量_20261215 --name 鹿岑_增量_20261215 --incremental

输出: 同级目录下的 <name>.zip，内含上述结构与设定卡 PDF。
"""

import argparse
import subprocess
import zipfile
import sys
from pathlib import Path

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def ensure_dirs(root):
    for name in ("01_IP形象", "02_衍生物料", "03_设定档案"):
        (root / name).mkdir(parents=True, exist_ok=True)


def make_pdf(root):
    md_dir = root / "03_设定档案"
    md_files = sorted(md_dir.glob("*.md"))
    if not md_files:
        print("未找到设定卡 .md，跳过 PDF 生成")
        return
    script = Path(__file__).with_name("md_to_pdf.py")
    for md in md_files:
        pdf = md.with_suffix(".pdf")
        try:
            subprocess.run([sys.executable, str(script), "--in", str(md),
                            "--out", str(pdf), "--title", md.stem],
                           check=True, capture_output=True, text=True)
            print(f"已生成 {pdf.name}")
        except subprocess.CalledProcessError as e:
            print(f"PDF 生成失败（{md.name}）：{e.stderr.strip()[:200]}")


def count_images(root):
    total = 0
    for p in root.rglob("*"):
        if p.suffix.lower() in IMAGE_EXT and not p.name.startswith("_"):
            total += 1
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", dest="workdir", required=True, help="待打包的工作目录")
    ap.add_argument("--name", dest="name", required=True, help="交付包名（不含扩展名）")
    ap.add_argument("--no-pdf", action="store_true", help="跳过 PDF 生成")
    ap.add_argument("--incremental", action="store_true",
                    help="增量包模式：不创建 01/02/03 标准目录")
    args = ap.parse_args()

    root = Path(args.workdir)
    if not root.is_dir():
        sys.exit(f"目录不存在: {root}")

    if not args.incremental:
        ensure_dirs(root)
    if not args.no_pdf:
        make_pdf(root)

    imgs = count_images(root)
    if imgs == 0:
        print("警告：目录内没有任何图片，交付包可能不完整")

    zip_path = root.parent / f"{args.name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(root.rglob("*")):
            if f.is_dir() or "__pycache__" in f.parts:
                continue
            if f.name.startswith("_"):          # 跳过审计预览图等内部文件
                continue
            zf.write(f, f.relative_to(root))
    archive = str(zip_path)
    size_mb = Path(archive).stat().st_size / 1024 / 1024
    tag = "增量包" if args.incremental else "交付包"
    print(f"已打包{tag}: {archive}（{imgs} 张图，{size_mb:.1f} MB）")


if __name__ == "__main__":
    main()
