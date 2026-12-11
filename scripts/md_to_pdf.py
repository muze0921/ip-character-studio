#!/usr/bin/env python3
"""把简易 Markdown 转成中文 PDF（支持标题、段落、表格、引用、列表、代码块）。

用法:
    python3 md_to_pdf.py --in 设定卡.md --out 设定卡.pdf --title "IP 设定卡"

依赖: reportlab + 系统里的 Noto CJK 字体。
"""

import argparse
import os
import re
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (ListFlowable, ListItem, PageBreak, Paragraph,
                               Preformatted, SimpleDocTemplate, Spacer, Table,
                               TableStyle)

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/arphic/uming.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


def register_font():
    for path in FONT_CANDIDATES:
        if os.path.isfile(path):
            try:
                pdfmetrics.registerFont(TTFont("CJK", path, subfontIndex=0))
                return "CJK"
            except Exception:
                continue
    sys.exit("找不到可用的中文字体，请安装 Noto CJK")


CJK = re.compile(r"[\u4e00-\u9fff]")


def inline(text):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    def code(m):
        body = m.group(1)
        # 含中文不能用 Courier，否则会变成方块
        if CJK.search(body):
            return f"<font color='#8B4A3B'>{body}</font>"
        return f"<font face='Courier' color='#8B4A3B'>{body}</font>"

    return re.sub(r"`(.+?)`", code, text)


def build(md_path, out_path, title, font):
    styles = {
        "h1": ParagraphStyle("h1", fontName=font, fontSize=20, leading=28,
                             spaceAfter=6, wordWrap="CJK"),
        "h2": ParagraphStyle("h2", fontName=font, fontSize=14, leading=20,
                             spaceBefore=12, spaceAfter=6, wordWrap="CJK",
                             textColor=colors.HexColor("#A93B2E")),
        "h3": ParagraphStyle("h3", fontName=font, fontSize=12, leading=18,
                             spaceBefore=8, spaceAfter=4, wordWrap="CJK"),
        "body": ParagraphStyle("body", fontName=font, fontSize=10.5, leading=17,
                               spaceAfter=5, wordWrap="CJK"),
        "quote": ParagraphStyle("quote", fontName=font, fontSize=10.5, leading=18,
                                leftIndent=8, textColor=colors.HexColor("#444444"),
                                wordWrap="CJK", spaceBefore=4, spaceAfter=4),
        "cell": ParagraphStyle("cell", fontName=font, fontSize=9, leading=13, wordWrap="CJK"),
        "code": ParagraphStyle("code", fontName=font, fontSize=8.5, leading=13, wordWrap="CJK"),
    }

    story = []
    lines = open(md_path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        if not line.strip() or line.strip() in ("---", "***", "___"):
            i += 1
            continue

        if line.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            story.append(Preformatted("\n".join(buf), styles["code"],
                                      maxLineLength=90))
            story.append(Spacer(1, 6))
            continue

        if line.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].replace("|", "").strip()) <= set("-: "):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not set("".join(cells)) <= set("-: "):
                    rows.append(cells)
                i += 1
            ncol = max(len(r) for r in rows)
            data = [[Paragraph(inline(c), styles["cell"]) for c in r] for r in rows]
            table = Table(data, colWidths=[170 * mm / ncol] * ncol, repeatRows=1)
            table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F5F1EA")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(table)
            story.append(Spacer(1, 8))
            continue

        if line.startswith("### "):
            story.append(Paragraph(inline(line[4:]), styles["h3"]))
        elif line.startswith("## "):
            story.append(Paragraph(inline(line[3:]), styles["h2"]))
        elif line.startswith("# "):
            story.append(Paragraph(inline(line[2:]), styles["h1"]))
        elif line.startswith(">"):
            story.append(Paragraph(inline(line.lstrip("> ").strip()), styles["quote"]))
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(ListItem(Paragraph(inline(lines[i][2:]), styles["body"])))
                i += 1
            story.append(ListFlowable(items, bulletType="bullet", start="•",
                                      leftIndent=14, bulletFontName=font))
            continue
        elif re.match(r"^\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append(ListItem(Paragraph(inline(re.sub(r"^\d+\. ", "", lines[i])), styles["body"])))
                i += 1
            story.append(ListFlowable(items, bulletType="1", leftIndent=16,
                                      bulletFontName=font))
            continue
        else:
            story.append(Paragraph(inline(line), styles["body"]))
        i += 1

    doc = SimpleDocTemplate(out_path, pagesize=A4,
                            leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm,
                            title=title)
    doc.build(story)
    print(f"已生成 PDF: {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", dest="dst", required=True)
    ap.add_argument("--title", default="IP 设定卡")
    args = ap.parse_args()
    font = register_font()
    build(args.src, args.dst, args.title, font)


if __name__ == "__main__":
    main()
