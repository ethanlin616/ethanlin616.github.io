#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重制站点二维码海报（900x1282，比例接近 A4，可直接满幅打印）。

保留原海报中已验证可扫的二维码位图（URL 未变），只重绘文案：
- 科目字样：数学 / 物理上下两行，同字体同字号（便于打印粘贴）
- 线下区域：通州及周边（不再出现具体小区名）
- 打印优化：次要文字加深、URL 用深橙提高灰度打印对比

用法：python3 src/make_qr_poster.py
输出：站点二维码-github.io.png + 二维码海报-A4打印版.pdf（满幅 A4，直接打印）
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "站点二维码-github.io.png"
PDF_OUT = ROOT / "二维码海报-A4打印版.pdf"
QR_BOX = (158, 403, 742, 987)   # 从原图裁出含二维码的白色方块，像素不改

MED = "/System/Library/Fonts/STHeiti Medium.ttc"
LGT = "/System/Library/Fonts/STHeiti Light.ttc"
W, H = 900, 1282

INK = (10, 22, 40)
GRAY = (82, 90, 102)          # 打印灰度下仍清晰
ORANGE = (255, 107, 0)
ORANGE_DARK = (199, 68, 0)    # URL 用深橙，黑白打印不糊
BORDER = (233, 236, 241)
CARD = (247, 248, 250)
TITLE_SIZE = 56               # 两行标题同字号


def font(path, size):
    return ImageFont.truetype(path, size)


def center(draw, y, text, f, fill):
    box = draw.textbbox((0, 0), text, font=f)
    draw.text(((W - (box[2] - box[0])) / 2 - box[0], y), text, font=f, fill=fill)


def main():
    # 原图仅用于取二维码位图；若不存在则报错，避免生成不可扫的码
    if not OUT.exists():
        raise SystemExit("缺少原海报，无法提取已验证的二维码位图")
    src = Image.open(OUT).convert("RGB")
    qr = src.crop(QR_BOX)

    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)

    # 顶部橙色药丸：文字用深色，黑白打印时不会因橙色变浅而看不清
    d.rounded_rectangle((261, 56, 639, 112), radius=28, fill=ORANGE)
    center(d, 61, "林老师 · 北京一对一提分", font(MED, 27), INK)

    # 物理 / 数学上下并列，同字体同字号
    tf = font(MED, TITLE_SIZE)
    center(d, 168, "初中物理 · 高中物理", tf, INK)
    center(d, 240, "小学数学 · 初中数学", tf, INK)

    # 分隔线
    d.line((245, 318, 605, 318), fill=(214, 219, 226), width=2)

    # 二维码卡片（浅灰圆角 + 内嵌白色二维码）
    d.rounded_rectangle((96, 352, 804, 1042), radius=26, fill=CARD, outline=BORDER, width=2)
    im.paste(qr, (QR_BOX[0], QR_BOX[1]))

    # 底部说明
    center(d, 1088, "扫码打开招生主页", font(MED, 36), INK)
    center(d, 1145, "https://ethanlin616.github.io", font(MED, 29), ORANGE_DARK)
    center(d, 1198, "通州及周边可线下 · 其他区线上", font(MED, 26), GRAY)

    im.save(OUT)
    print(f"[ok] {OUT.name} 已更新：{W}x{H}")

    # 附赠 A4 满幅打印版（海报比例 0.702 与 A4 的 0.707 接近，拉伸可忽略）
    try:
        import pymupdf
        doc = pymupdf.open()
        page = doc.new_page(width=595.28, height=841.89)  # A4 210x297mm，单位 pt
        page.insert_image(page.rect, filename=str(OUT))
        doc.save(PDF_OUT)
        doc.close()
        print(f"[ok] {PDF_OUT.name} 已生成：A4 满幅，可直接打印")
    except ImportError:
        print("[skip] 未安装 pymupdf，跳过 A4 PDF；PNG 按比例打印即可")


if __name__ == "__main__":
    main()
