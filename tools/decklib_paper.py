"""LearningCPP 暖白纸感版式库（README 6.1 视觉基线）。

与 decklib.py 的区别只在「皮肤」：底色从纯白换成暖白纸，主色从学术蓝换成墨绿，
强调色只用陶土橙，分区靠 1 px 细线和留白而不是卡片。几何 API 与 decklib 一致，
所以同一页的排版代码可以在两套皮肤之间平移。
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import decklib
from decklib import (W, H, M, CW, EMU, _rgb, blank, rect, text, paras,
                     code_block, callout as _callout_old, std_note,
                     _tokenize, _tokenize_py, KIND_COLOR, KIND_COLOR_LIGHT)
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.text import MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ---------- 暖白纸感调色板 ----------
P = {
    "bg":      "FAF8F4",   # 页面底色
    "ink":     "22201C",   # 主文字
    "sub":     "7A7368",   # 次级文字
    "green":   "2F5D50",   # 墨绿主色
    "orange":  "C4611F",   # 陶土橙强调
    "blue":    "4A6FA5",   # 辅助蓝
    "teal":    "3F8F6B",   # 正向绿
    "faint":   "8A8378",   # 弱化
    "line":    "D8D2C8",   # 细线
    "line2":   "E8E3DA",   # 更浅的线 / 表头下缘
    "codebg":  "F5F2EC",   # 代码浅底（与纸底兼容）
    "wash":    "F2EEE6",   # 极浅底色块（只用于对比行）
}

FONT = "Microsoft YaHei"
MONO = "Consolas"


def new_deck():
    from pptx import Presentation
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    return prs


def page(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, H, fill=P["bg"])
    return s


def hairline(s, y, x=M, w=CW, color=None, h=0.012):
    rect(s, x, y, w, h, fill=color or P["line"])


def title(s, kicker, head, sub=None, kicker_color=None):
    """页眉：小标签 + 陈述句标题（+ 一行口径说明）。"""
    text(s, M, 0.52, CW, 0.20, kicker, size=11.0,
         color=kicker_color or P["orange"], bold=True)
    text(s, M, 0.74, CW, 0.52, head, size=25.5, color=P["green"], bold=True)
    y = 1.30
    if sub:
        text(s, M, y, CW, 0.28, sub, size=13.5, color=P["sub"])
        y += 0.34
    hairline(s, y + 0.06)
    return y + 0.20


def _norm(runs):
    if isinstance(runs, str):
        return [(runs, {})]
    if isinstance(runs, tuple):
        return [(runs[0], runs[1] if len(runs) > 1 else {})]
    out = []
    for r in runs:
        out.append((r, {}) if isinstance(r, str) else (r[0], r[1] if len(r) > 1 else {}))
    return out


def _est_height(runs, w, size, lh=1.42):
    """按字数估行数（中文按 1 em、西文按 0.52 em），返回英寸高度。"""
    plain = "".join(t for t, _ in runs)
    wid = max(1.0, w * 72.0)
    est = 0.0
    for ch in plain:
        est += size if ord(ch) > 127 else size * 0.52
    lines = max(1, int(-(-est // wid)))
    return lines * size * lh / 72.0


def body(s, x, y, w, items, size=13.5, color=None, gap=7, lh=1.42):
    """逐段独立文本框，按估算行高累加 —— 避免多段共框时的重叠。"""
    for it in items:
        runs = _norm(it)
        h = _est_height(runs, w, size, lh)
        text(s, x, y, w, h, runs, size=size, color=color or P["ink"],
             line_spacing=lh)
        y += h + gap / 72.0
    return y


def bullet(s, x, y, w, items, size=13.5, gap=8, mark_color=None):
    """左侧 3 px 竖色条 + 编号的并列条目（不堆卡片）。"""
    color = mark_color or P["orange"]
    tb = []
    for i, it in enumerate(items, 1):
        rect(s, x, y + 0.05, 0.035, 0.20, fill=color)
        text(s, x + 0.16, y, w - 0.16, 0.26, str(i).zfill(2), size=10.5,
             color=color, bold=True)
        text(s, x + 0.52, y - 0.03, w - 0.52, 0.28, it[0], size=size,
             color=P["ink"], bold=True)
        if len(it) > 1 and it[1]:
            text(s, x + 0.52, y + 0.26, w - 0.52, 0.24, it[1], size=11.5,
                 color=P["sub"])
            y += 0.56
        else:
            y += 0.36
        tb.append(y)
    return y


def quote(s, x, y, w, h, runs, tone="orange", size=13.0):
    """一条结论条：左侧 4 px 色条 + 浅底，用于页内结论句。"""
    accent = P["orange"] if tone == "orange" else P["green"]
    rect(s, x, y, w, h, fill=P["wash"])
    rect(s, x, y, 0.05, h, fill=accent)
    if isinstance(runs, str):
        runs = [(runs, {})]
    text(s, x + 0.22, y + 0.06, w - 0.4, h - 0.12, runs, size=size,
         color=P["ink"], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.3)


def table(s, x, y, w, col_w, rows, size=12.5, row_h=0.46, aligns=None,
          head_fill=None, zebra=True, bold_first=True, mono_cols=()):
    from pptx.enum.text import PP_ALIGN as A
    nrows, ncols = len(rows), len(col_w)
    shp = s.shapes.add_table(nrows, ncols, Inches(x), Inches(y),
                             Inches(w), Inches(row_h * nrows))
    tb = shp.table
    for ci, cw in enumerate(col_w):
        tb.columns[ci].width = Inches(cw)
    for ri, row in enumerate(rows):
        tb.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tb.cell(ri, ci)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = _rgb(head_fill or P["green"])
            elif zebra and ri % 2 == 0:
                cell.fill.fore_color.rgb = _rgb(P["wash"])
            else:
                cell.fill.fore_color.rgb = _rgb(P["bg"])
            cell.margin_left = Inches(0.10); cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.02); cell.margin_bottom = Inches(0.02)
            tf = cell.text_frame; tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            if aligns:
                p.alignment = aligns[ci]
            r = p.add_run(); r.text = str(val)
            r.font.name = MONO if (ci in mono_cols and ri > 0) else FONT
            r.font.size = Pt(size)
            if ri == 0:
                r.font.color.rgb = _rgb("FAF8F4"); r.font.bold = True
            elif ci == 0 and bold_first:
                r.font.color.rgb = _rgb(P["ink"]); r.font.bold = True
            else:
                r.font.color.rgb = _rgb(P["ink"])
    # 表头下缘细线
    hairline(s, y + row_h - 0.012, x, w, color=P["line"])
    return shp


def code(s, x, y, w, text_str, size=10.2, line_pt=None, highlight=None,
         theme="light", pad=0.30):
    """浅底代码块（纸感底 + token 着色），自动算高度，返回底部 y。"""
    lp = line_pt or size * 1.32
    lines_ = text_str.split("\n")
    h = len(lines_) * lp / 72 + pad
    rect(s, x, y, w, h, fill=P["codebg"], line=P["line2"])
    tb = s.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.11),
                              Inches(w - 0.30), Inches(h - 0.18))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for li, line in enumerate(lines_):
        p_ = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
        p_.line_spacing = Pt(lp)
        p_.space_after = Pt(0)
        r = p_.add_run(); r.text = f"{li+1:>2} "
        r.font.name = MONO; r.font.size = Pt(size - 1.0)
        r.font.color.rgb = _rgb("A9A294")
        for tok, kind in _tokenize(line):
            if kind == "nl":
                continue
            r = p_.add_run(); r.text = tok
            r.font.name = MONO; r.font.size = Pt(size)
            r.font.color.rgb = _rgb(KIND_COLOR_LIGHT[kind])
        if highlight and (li + 1) in highlight:
            r = p_.add_run(); r.text = "   ◀"
            r.font.name = FONT; r.font.size = Pt(size - 1)
            r.font.color.rgb = _rgb(P["orange"])
    return y + h


def out_block(s, x, y, w, h, lines, size=9.6, label="实测输出", accent=None,
              gap=1.5):
    accent = accent or P["teal"]
    rect(s, x, y, w, h, fill=P["wash"])
    rect(s, x, y, 0.055, h, fill=accent)
    text(s, x + 0.18, y + 0.07, w - 0.3, 0.20, label, size=8.8,
         color=P["faint"], bold=True)
    paras(s, x + 0.18, y + 0.30, w - 0.32, h - 0.38,
          [(ln, {"font": MONO, "size": size, "color": P["ink"]}) for ln in lines],
          gap=gap, line_spacing=1.18)


def figure_note(s, x, y, w, txt, size=11.5):
    text(s, x, y, w, 0.24, txt, size=size, color=P["faint"])


def kpi(s, x, y, w, big, unit, label, color=None, big_size=40):
    text(s, x, y, w, 0.62, [(big, {"size": big_size, "bold": True,
                                   "color": color or P["orange"]}),
                            (unit, {"size": 14, "color": P["sub"]})])
    text(s, x, y + 0.66, w, 0.24, label, size=11.5, color=P["sub"])


def chip(s, x, y, w, h, txt, tone="orange", size=11.0):
    color = {"orange": P["orange"], "green": P["green"],
             "blue": P["blue"], "faint": P["faint"]}[tone]
    rect(s, x, y, w, h, fill=None, line=color, radius=False)
    text(s, x, y + 0.03, w, h - 0.06, txt, size=size, color=color,
         bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def section(prs, num, name, points, lecture="E20"):
    """章节页：大号编号 + 三条要点，靠留白分区。"""
    s = page(prs)
    text(s, M, 1.55, 3.0, 1.6, num, size=110, color=P["line"], bold=True)
    text(s, M, 3.34, 7.4, 0.28, lecture, size=11.5, color=P["orange"], bold=True)
    text(s, M, 3.60, 7.4, 0.62, name, size=30, color=P["green"], bold=True)
    rect(s, M, 4.34, 0.9, 0.035, fill=P["orange"])
    y = 1.62
    for i, (t, d) in enumerate(points, 1):
        text(s, 7.55, y, 0.6, 0.3, str(i).zfill(2), size=11, color=P["faint"], bold=True)
        text(s, 7.95, y - 0.02, 4.6, 0.3, t, size=14.5, color=P["ink"], bold=True)
        text(s, 7.95, y + 0.30, 4.6, 0.5, d, size=11.5, color=P["sub"])
        y += 1.06
    return s


_PAGE_N = {"i": 0}


def closing(s, txt, prs=None, y=6.78, total=27):
    """页脚：一条细线 + 一句本页要点 + 页码。"""
    hairline(s, y, M, CW, color=P["line2"])
    text(s, M, y + 0.10, CW - 1.4, 0.24, txt, size=10.5, color=P["faint"])
    n = len(prs.slides) if prs is not None else 0
    text(s, W - M - 1.2, y + 0.10, 1.2, 0.24, f"{n:02d} / {total}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)
