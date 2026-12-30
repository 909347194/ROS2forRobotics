# -*- coding: utf-8 -*-
"""LearningModernControlEngineering 共用版式：沿用暖白纸感，内容优先、无封面目录。"""
import os, sys
from decklib_paper import _est_height
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "tools", "mce_lab", "fig")
OUTDIR = os.path.join(ROOT, "docs", "LearningModernControlEngineering")
os.makedirs(OUTDIR, exist_ok=True)
TOTAL = 10

def set_total(n):
    global TOTAL
    TOTAL = n

def pg(prs, kicker, head, sub=None, total=None):
    if total is not None:
        set_total(total)
    s = page(prs)
    y = title(s, kicker, head, sub)
    return s, y

def foot(s, prs, txt):
    closing(s, txt, prs=prs, total=TOTAL)

def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt

def _h(runs, w, size, lh=1.42):
    if isinstance(runs, str):
        runs = [(runs, {})]
    return _est_height(runs, w, size, lh)

def bullets(s, x, y, w, items, size=14.0, gap=0.10, lh=1.38, color=None, mark="•", mark_color=None):
    """每条独立文本框；items 支持 **加粗** 内联标记。返回底部 y。"""
    c = color or P["ink"]; mc = mark_color or P["orange"]
    for i, it in enumerate(items):
        runs = it if not isinstance(it, str) else [(f"{mark}  ", {"color": mc, "bold": True}), (it, {})]
        h = _h(runs, w, size, lh)
        text(s, x, y, w, h, runs, size=size, color=c, line_spacing=lh)
        y += h + gap
    return y

def para(s, x, y, w, txt, size=14.0, lh=1.4, color=None, bold=False):
    runs = txt if not isinstance(txt, str) else [(txt, {})]
    h = _h(runs if isinstance(runs, list) else txt, w, size, lh)
    text(s, x, y, w, h, runs, size=size, color=color or P["ink"], bold=bold, line_spacing=lh)
    return y + h

def col_title(s, x, y, w, txt, tone="green", size=15.0):
    c = {"green": P["green"], "orange": P["orange"], "blue": P["blue"], "teal": P["teal"]}[tone]
    text(s, x, y, w, 0.30, txt, size=size, color=c, bold=True)
    rect(s, x, y + 0.34, 0.55, 0.035, fill=c)
    return y + 0.48

def card(s, x, y, w, h, t, d, tone="green", tsize=14.5, dsize=12.6):
    c = {"green": P["green"], "orange": P["orange"], "blue": P["blue"], "teal": P["teal"], "faint": P["faint"]}[tone]
    rect(s, x, y, w, h, fill=None, line=c, radius=True, line_w=1.0)
    text(s, x + 0.16, y + 0.11, w - 0.30, 0.28, t, size=tsize, color=c, bold=True)
    text(s, x + 0.16, y + 0.44, w - 0.30, h - 0.50, d, size=dsize, color=P["ink"], line_spacing=1.32)

def cards(s, y, items, h=1.42, gap=0.16, total_w=None):
    tw = total_w or CW
    n = len(items)
    cw = (tw - gap * (n - 1)) / n
    x = M
    for t, d, tone in items:
        card(s, x, y, cw, h, t, d, tone)
        x += cw + gap
    return y + h

def formula(s, x, y, w, lines, size=17.0, label=None, tone="orange"):
    acc = P["orange"] if tone == "orange" else P["green"]
    lh = 1.34
    top = 0.10 + (0.24 if label else 0.0)
    hh = top + sum(_h(ln, w - 0.45, size, lh) for ln in lines) + 0.12
    rect(s, x, y, w, hh, fill=P["wash"])
    rect(s, x, y, 0.05, hh, fill=acc)
    if label:
        text(s, x + 0.22, y + 0.06, w - 0.4, 0.22, label, size=10.5, color=P["faint"], bold=True)
    yy = y + top
    for ln in lines:
        runs = ln if not isinstance(ln, str) else [(ln, {"font": "Cambria Math"})]
        h = _h(runs, w - 0.45, size, lh)
        text(s, x + 0.22, yy, w - 0.40, h, runs, size=size, color=P["ink"], line_spacing=lh)
        yy += h
    return y + hh

def img(s, filename, x, y, w):
    path = filename if os.path.isabs(filename) else os.path.join(FIG, filename)
    iw, ih = Image.open(path).size
    h = w * ih / iw
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    return y + h

def quote_bar(s, y, txt, h=0.66, size=14.0, tone="orange"):
    quote(s, M, y, CW, h, txt, tone=tone, size=size)
    return y + h

def std_table(s, x, y, w, col_w, rows, size=12.5, row_h=0.42, aligns=None, bold_first=True):
    from pptx.enum.text import PP_ALIGN as A
    if aligns is None:
        aligns = [A.LEFT] * len(col_w)
    table(s, x, y, w, col_w, rows, size=size, row_h=row_h, aligns=aligns,
          bold_first=bold_first, zebra=True)
    return y + row_h * len(rows)

def qa_table(s, x, y, w, rows, size=12.2, row_h=0.62):
    """两列面试速答表：问题 / 答题要点（rows 不含表头）。"""
    data = [["问题", "答题要点"]] + rows
    return std_table(s, x, y, w, [3.15, w - 3.15], data, size=size, row_h=row_h)

def flow_box(s, x, y, w, h, t, d, tone="green", tsize=13.5, dsize=11.2):
    c = {"green": P["green"], "orange": P["orange"], "blue": P["blue"], "teal": P["teal"], "faint": P["faint"]}[tone]
    rect(s, x, y, w, h, fill=P["wash"], line=None)
    rect(s, x, y, w, 0.04, fill=c)
    text(s, x + 0.12, y + 0.10, w - 0.24, 0.26, t, size=tsize, color=c, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.12, y + 0.36, w - 0.24, h - 0.40, d, size=dsize, color=P["ink"], align=PP_ALIGN.CENTER, line_spacing=1.25)
