# -*- coding: utf-8 -*-
"""图元库：在 decklib_paper 的暖白纸皮肤上画框图。

只用 pptx 原生形状（矩形/圆角/箭头/椭圆），不用图片 ——
技术图必须像素级可控，AI 生成的示意图会画错箭头方向。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import decklib_paper as DP
from decklib_paper import P, FONT, MONO
from decklib import rect, text, _rgb
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

_TONE = {
    "green":  P["green"],
    "orange": P["orange"],
    "blue":   P["blue"],
    "teal":   P["teal"],
    "faint":  P["faint"],
    "line":   P["line"],
}


def _tone(t):
    return _TONE.get(t, t)


def shape(s, kind, x, y, w, h, fill=None, line=None, line_w=0.9):
    shp = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = _rgb(line); shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def box(s, x, y, w, h, title, sub=None, tone="green", fill=None,
        tsize=12.5, ssize=10.0, dash=False, align=PP_ALIGN.CENTER):
    """带边框的方框；有 sub 时标题上移、副标题在下。"""
    c = _tone(tone)
    shp = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h,
                fill=fill or P["bg"], line=c, line_w=1.0)
    if dash:
        from pptx.enum.dml import MSO_LINE_DASH_STYLE
        shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if sub:
        text(s, x + 0.10, y + h / 2 - 0.40, w - 0.20, 0.30, title, size=tsize,
             color=c, bold=True, align=align)
        text(s, x + 0.10, y + h / 2 - 0.06, w - 0.20, 0.40, sub, size=ssize,
             color=P["sub"], align=align)
    else:
        text(s, x + 0.08, y, w - 0.16, h, title, size=tsize, color=c,
             bold=True, align=align, anchor=MSO_ANCHOR.MIDDLE)


def arrow(s, x, y, w, h=0.16, color=None):
    shape(s, MSO_SHAPE.RIGHT_ARROW, x, y, w, h, fill=color or P["faint"])


def varrow(s, x, y, h, w=0.16, color=None):
    shape(s, MSO_SHAPE.DOWN_ARROW, x, y, w, h, fill=color or P["faint"])


def chain(s, x, y, w, h, items, gap=0.42, tone=("green",), tsize=11.5, ssize=9.4):
    """横向流程：每个 item 是 (标题, 副标题或 None)，中间自动加箭头。"""
    n = len(items)
    bw = (w - gap * (n - 1)) / n
    cx = x
    for i, it in enumerate(items):
        t = tone[i % len(tone)] if isinstance(tone, (list, tuple)) else tone
        box(s, cx, y, bw, h, it[0], it[1], tone=t, tsize=tsize, ssize=ssize)
        if i < n - 1:
            arrow(s, cx + bw + 0.09, y + h / 2 - 0.08, gap - 0.18, 0.16)
        cx += bw + gap
    return y + h


def vchain(s, x, y, w, h, items, gap=0.34, tone=("green",), tsize=11.5, ssize=9.4):
    """纵向流程。"""
    n = len(items)
    bh = (h - gap * (n - 1)) / n
    cy = y
    for i, it in enumerate(items):
        t = tone[i % len(tone)] if isinstance(tone, (list, tuple)) else tone
        box(s, x, cy, w, bh, it[0], it[1], tone=t, tsize=tsize, ssize=ssize)
        if i < n - 1:
            varrow(s, x + w / 2 - 0.08, cy + bh + 0.06, gap - 0.12, 0.16)
        cy += bh + gap
    return y + h


def note(s, x, y, w, txt, size=11.0, color=None, align=PP_ALIGN.LEFT):
    text(s, x, y, w, 0.24, txt, size=size, color=color or P["faint"], align=align)


def indent_tree(s, x, y, rows, row_h=0.34, trunk_x=None, name_w=2.1,
                desc_size=10.4, size=11.4):
    """树状目录图：左侧一根竖干线，每个 row 是 (路径, 说明, tone)。"""
    trunk_x = x + 0.12 if trunk_x is None else trunk_x
    n = len(rows)
    rect(s, trunk_x, y + 0.10, 0.022, row_h * (n - 1) + 0.10, fill=P["line"])
    for i, r in enumerate(rows):
        path, desc = r[0], r[1]
        tone = r[2] if len(r) > 2 else "green"
        cy = y + i * row_h
        rect(s, trunk_x, cy + 0.13, 0.22, 0.016, fill=P["line"])
        text(s, trunk_x + 0.26, cy, name_w, row_h - 0.04, path, size=size,
             color=_tone(tone), bold=True)
        text(s, trunk_x + 0.26 + name_w, cy + 0.02, 12.6 - (trunk_x + 0.26 + name_w),
             row_h - 0.04, desc, size=desc_size, color=P["sub"])
    return y + row_h * n
