# -*- coding: utf-8 -*-
"""LearningModernControlEngineering v2：零基础教学版式。

风格：白底工程笔记（深海军蓝 + 钴蓝 + 青绿 + 珊瑚橙），大字号（正文≥20pt，
所有页面文字≥18pt），少密度、一页一个任务，强调“例子 → 公式 → 图解 → 自查”。
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from PIL import Image
from decklib_paper import _est_height

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "tools", "mce_lab", "fig")
OUTDIR = os.path.join(ROOT, "docs", "LearningModernControlEngineering")
os.makedirs(OUTDIR, exist_ok=True)

W, H = 13.333, 7.5
M = 0.66
CW = W - 2 * M

NAVY = "14213D"; BLUE = "1D4ED8"; TEAL = "0F766E"; CORAL = "D9482B"
AMBER = "B45309"; INK = "1B2430"; SUB = "4B5B70"; FAINT = "6B7A90"
LINE = "D8E0EC"; WASH = "EEF4FF"; WASH2 = "EAF6F3"; WASH3 = "FFF4E5"; WHITE = "FFFFFF"
FONT = "Microsoft YaHei"
MATH = "Cambria Math"
TOTAL = 10

TONE = {"blue": BLUE, "teal": TEAL, "coral": CORAL, "amber": AMBER, "navy": NAVY}
WASH_OF = {"blue": WASH, "teal": WASH2, "coral": WASH3, "amber": WASH3, "navy": WASH}

def _rgb(h):
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def new_deck():
    prs = Presentation()
    prs.slide_width = Inches(W); prs.slide_height = Inches(H)
    return prs

def canvas(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = _rgb(WHITE)
    # 顶部细色带作为页面锚点（不承载文字）
    rect(s, 0, 0, W, 0.09, fill=NAVY)
    return s

def rect(s, x, y, w, h, fill=None, line=None, radius=True, line_w=1.0):
    from pptx.enum.shapes import MSO_SHAPE
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                             Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        try:
            shp.adjustments[0] = 0.08
        except Exception:
            pass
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

def text(s, x, y, w, h, runs, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line_spacing=1.28, font=FONT):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(runs, str):
        runs = [(runs, {})]
    p = tf.paragraphs[0]; p.alignment = align
    p.line_spacing = line_spacing
    for txt, kw in runs:
        r = p.add_run(); r.text = txt
        r.font.name = kw.get("font", font)
        r.font.size = Pt(kw.get("size", size))
        r.font.bold = kw.get("bold", bold)
        r.font.color.rgb = _rgb(kw.get("color", color))
    return tb

def _h(runs, w, size, lh=1.3):
    if isinstance(runs, str):
        runs = [(runs, {})]
    return _est_height(runs, w, size, lh)

def pg(prs, kicker, head, sub=None, total=None):
    global TOTAL
    if total: TOTAL = total
    s = canvas(prs)
    # 标签块：小色块 + 课次名
    text(s, M, 0.36, CW, 0.30, [(kicker, {"color": BLUE, "bold": True})], size=18)
    text(s, M, 0.70, CW, 0.62, head, size=29, color=NAVY, bold=True, line_spacing=1.12)
    y = 1.34
    if sub:
        text(s, M, y, CW, 0.34, sub, size=19, color=SUB)
        y += 0.38
    # 细线
    ln = s.shapes.add_shape(1, Inches(M), Inches(y + 0.08), Inches(CW), Pt(0.9))
    ln.fill.solid(); ln.fill.fore_color.rgb = _rgb(LINE); ln.line.fill.background(); ln.shadow.inherit = False
    return s, y + 0.24

def footer(s, prs, label=""):
    n = len(prs.slides)
    ln = s.shapes.add_shape(1, Inches(M), Inches(7.08), Inches(CW), Pt(0.8))
    ln.fill.solid(); ln.fill.fore_color.rgb = _rgb(LINE); ln.line.fill.background(); ln.shadow.inherit = False
    if label:
        text(s, M, 7.14, 9.8, 0.26, label, size=18, color=FAINT)
    text(s, W - M - 1.6, 7.14, 1.6, 0.26, f"{n} / {TOTAL}", size=18, color=FAINT, align=PP_ALIGN.RIGHT)

def notes(s, txt):
    s.notes_slide.notes_text_frame.text = txt

def bullets(s, x, y, w, items, size=20, gap=0.15, lh=1.3, mark_color=BLUE, color=INK):
    """items: str 或 (加粗引导词, 正文)；返回底部 y。"""
    mc = TONE.get(mark_color, mark_color)
    for it in items:
        if isinstance(it, tuple):
            lead, body = it
            runs = [("• ", {"color": mc, "bold": True}),
                    (lead + "：", {"color": mc, "bold": True}),
                    (body, {})]
            plain = "• " + lead + "：" + body
        else:
            runs = [("• ", {"color": mc, "bold": True}), (it, {})]
            plain = "• " + it
        h = _h(runs, w, size, lh)
        text(s, x, y, w, h + 0.04, runs, size=size, color=color, line_spacing=lh)
        y += h + gap
    return y

def para(s, x, y, w, txt, size=20, color=INK, bold=False, lh=1.32, gap=0.0):
    runs = txt if isinstance(txt, list) else [(txt, {})]
    h = _h(runs, w, size, lh)
    text(s, x, y, w, h + 0.04, runs, size=size, color=color, bold=bold, line_spacing=lh)
    return y + h + gap

def subtitle(s, x, y, w, txt, color=BLUE, size=20):
    text(s, x, y, w, 0.34, txt, size=size, color=color, bold=True)
    return y + 0.44

def keybox(s, y, txt, label="一句话记住", tone="blue", size=20, x=M, w=CW):
    c = TONE.get(tone, BLUE); fill = WASH_OF.get(tone, WASH)
    tw = w - 0.50
    runs = [(txt, {"color": INK})] if isinstance(txt, str) else txt
    hh = 0.18 + 0.30 + _h(runs, tw, size, 1.25)
    rect(s, x, y, w, hh, fill=fill, line=None, radius=True)
    text(s, x + 0.24, y + 0.10, tw, 0.26, label, size=18, color=c, bold=True)
    text(s, x + 0.24, y + 0.42, tw, hh - 0.46, runs, size=size, color=INK, line_spacing=1.25)
    return y + hh

def formula(s, x, y, w, lines, size=22, label=None, tone="blue"):
    c = TONE.get(tone, BLUE); fill = WASH_OF.get(tone, WASH)
    top = 0.14 + (0.32 if label else 0.0)
    hh = top + sum(_h(ln, w - 0.50, size, 1.30) for ln in lines) + 0.14
    rect(s, x, y, w, hh, fill=fill, line=None, radius=True)
    if label:
        text(s, x + 0.24, y + 0.10, w - 0.40, 0.26, label, size=18, color=c, bold=True)
    yy = y + top
    for ln in lines:
        runs = ln if not isinstance(ln, str) else [(ln, {"font": MATH})]
        h = _h(runs, w - 0.50, size, 1.30)
        text(s, x + 0.24, yy, w - 0.44, h + 0.04, runs, size=size, color=INK, line_spacing=1.30)
        yy += h
    return y + hh

def img(s, filename, x, y, w):
    path = filename if os.path.isabs(filename) else os.path.join(FIG, filename)
    iw, ih = Image.open(path).size
    h = w * ih / iw
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    return y + h

def center_img(s, filename, y, w=11.9):
    path = filename if os.path.isabs(filename) else os.path.join(FIG, filename)
    iw, ih = Image.open(path).size
    h = w * ih / iw
    x = (W - w) / 2
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    return y + h

def table_v2(s, x, y, w, col_w, rows, size=18, row_h=0.56, bold_first=True,
             aligns=None):
    from pptx.enum.text import PP_ALIGN as A
    if aligns is None:
        aligns = [A.LEFT] * len(col_w)
    nrows, ncols = len(rows), len(col_w)
    shp = s.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(row_h * nrows))
    tb = shp.table
    for ci, cw in enumerate(col_w):
        tb.columns[ci].width = Inches(cw)
    for ri, row in enumerate(rows):
        tb.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = _rgb(NAVY)
            elif ri % 2 == 0:
                cell.fill.fore_color.rgb = _rgb(WASH)
            else:
                cell.fill.fore_color.rgb = _rgb(WHITE)
            cell.margin_left = Inches(0.10); cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03); cell.margin_bottom = Inches(0.03)
            tf = cell.text_frame; tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]; p.alignment = aligns[ci]
            p.line_spacing = 1.15
            r = p.add_run(); r.text = str(val)
            r.font.name = FONT; r.font.size = Pt(size)
            if ri == 0:
                r.font.color.rgb = _rgb(WHITE); r.font.bold = True
            elif ci == 0 and bold_first:
                r.font.color.rgb = _rgb(INK); r.font.bold = True
            else:
                r.font.color.rgb = _rgb(INK)
    return y + row_h * nrows

def qa_table(s, x, y, w, rows, size=18, row_h=0.68):
    data = [["问题", "答题要点"]] + rows
    return table_v2(s, x, y, w, [3.45, w - 3.45], data, size=size, row_h=row_h)

def code_v2(s, x, y, w, lines, size=18, label=None):
    top = 0.42 if label else 0.12
    lp = size * 1.30 / 72.0
    hh = top + len(lines) * lp + 0.12
    rect(s, x, y, w, hh, fill="F4F7FB", line=LINE, radius=True)
    if label:
        text(s, x + 0.20, y + 0.06, w - 0.3, 0.26, label, size=18, color=BLUE, bold=True)
    yy = y + top
    for i, ln in enumerate(lines):
        if isinstance(ln, tuple):
            txt, col = ln
        else:
            txt, col = ln, INK
        text(s, x + 0.22, yy + i * lp, w - 0.32, lp, [(txt, {"font": "Consolas", "color": col})],
             size=size, color=col, line_spacing=1.15)
    return y + hh

def steps(s, x, y, w, items, size=19, row_gap=0.14, num_color=BLUE):
    """垂直编号步骤：左侧数字圆点 + 右侧一句说明。"""
    from pptx.enum.shapes import MSO_SHAPE
    cx = x + 0.18
    for i, it in enumerate(items, 1):
        runs = [(it, {})] if isinstance(it, str) else it
        h = max(0.34, _h(runs, w - 0.62, size, 1.26))
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(0.36), Inches(0.36))
        circ.fill.solid(); circ.fill.fore_color.rgb = _rgb(num_color); circ.line.fill.background()
        circ.shadow.inherit = False
        tf = circ.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = str(i); r.font.size = Pt(18); r.font.name = FONT
        r.font.color.rgb = _rgb(WHITE); r.font.bold = True
        text(s, x + 0.56, y, w - 0.56, h + 0.04, runs, size=size, color=INK, line_spacing=1.26)
        y += h + row_gap
    return y
