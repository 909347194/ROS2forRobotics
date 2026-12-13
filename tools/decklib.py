"""LearningCPP 课件生成库：学术蓝单板 + 原生形状 + C++ token 着色。

与 README.md 第 7 节《制作规范》对齐，供各讲生成脚本复用。
所有坐标单位为英寸，页面 13.33 x 7.5。
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_THEME_COLOR
import re

# ---------- 调色板（与 01/02 讲一致）----------
C = {
    "white": "FFFFFF", "bg": "FFFFFF",
    "navy": "0E3F8C",        # PART 章节页深蓝底
    "cover_bg": "FFFFFF",
    "blue": "1E4FA8",        # 主色
    "blue2": "3D7BD9",       # 关键页分隔线
    "pale_blue": "8FB3E8",   # 次要标注（深底上）
    "ink": "1A2230",         # 正文主色
    "gray": "4A5568",        # 次要文字
    "gray_foot": "6E7A8A",   # 页脚
    "amber": "FFC107",       # 强调（深底上）
    "amber2": "F2A33C",      # 强调（浅底上）
    "note_bg": "FFF6E8",     # 黄底提示
    "note_ink": "8A5A00",
    "card_bg": "F7F9FC",     # 浅卡片底
    "callout_bg": "F0F5FC",  # 蓝底
    "line": "E3E9F2",
    # 代码深色主题 GitHub-dark 风格
    "code_bg": "0E1116",
    "kw": "F97583",          # 关键字
    "type": "B392F0",        # 类型/函数
    "num": "79B8FF",         # 数字
    "str": "9ECBFF",         # 字符串
    "comment": "6A737D",     # 注释
    "code_txt": "E1E4E8",    # 普通
    "code_ws": "E5E7EB",
}
FONT = "Microsoft YaHei"
MONO = "Menlo"

W, H = 13.333, 7.5
M = 0.62          # 左右边距
CW = 12.08        # 内容宽度
EMU = 914400


def _rgb(hexs):
    return RGBColor.from_string(hexs)


def new_deck():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    return prs


def blank(prs, color=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.background.fill
    bg.solid()
    bg.fore_color.rgb = _rgb(color or C["bg"])
    return s


def rect(s, x, y, w, h, fill=None, line=None, radius=False, line_w=0.75):
    shp = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = _rgb(line); shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    if radius:
        try:
            shp.adjustments[0] = 0.08
        except Exception:
            pass
    return shp



def _md(runs):
    """把 **粗体** 标记展开成普通 run 序列。"""
    out = []
    for t, opt in runs:
        if "**" in t:
            parts = t.split("**")
            for i, seg in enumerate(parts):
                if not seg:
                    continue
                o = dict(opt)
                if i % 2 == 1:
                    o["bold"] = True
                out.append((seg, o))
        else:
            out.append((t, opt))
    return out


def text(s, x, y, w, h, runs, size=13.5, color=None, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=FONT,
         line_spacing=1.15, space_after=0, wrap=True, margins=(0, 0, 0, 0)):
    """runs: str 或 [(text, {size,color,bold,font}), ...] 或 list[str]"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    ml, mt, mr, mb = margins
    tf.margin_left = Inches(ml); tf.margin_top = Inches(mt)
    tf.margin_right = Inches(mr); tf.margin_bottom = Inches(mb)
    if isinstance(runs, str):
        runs = [(runs, {})]
    elif isinstance(runs, list) and runs and isinstance(runs[0], str):
        runs = [(r, {}) for r in runs]
    runs = _md(runs)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    p.space_after = Pt(space_after)
    for t, opt in runs:
        r = p.add_run(); r.text = t
        f = r.font
        f.name = opt.get("font", font)
        f.size = Pt(opt.get("size", size))
        f.bold = opt.get("bold", bold)
        f.color.rgb = _rgb(opt.get("color", color or C["ink"]))
    return tb


def paras(s, x, y, w, h, items, size=13.5, color=None, gap=6,
          anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0), line_spacing=1.15):
    """items: list of (runs, para_options) 或 list of runs"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    ml, mt, mr, mb = margins
    tf.margin_left = Inches(ml); tf.margin_top = Inches(mt)
    tf.margin_right = Inches(mr); tf.margin_bottom = Inches(mb)
    for i, it in enumerate(items):
        runs, po = (it if isinstance(it, tuple) else (it, {}))
        if isinstance(runs, str):
            runs = [(runs, {})]
        elif runs and isinstance(runs[0], str):
            runs = [(r, {}) for r in runs]
        runs = _md(runs)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = po.get("align", PP_ALIGN.LEFT)
        p.line_spacing = po.get("line_spacing", line_spacing)
        p.space_after = Pt(po.get("space_after", gap))
        p.space_before = Pt(po.get("space_before", 0))
        for t, opt in runs:
            r = p.add_run(); r.text = t
            f = r.font
            f.name = opt.get("font", FONT)
            f.size = Pt(opt.get("size", po.get("size", size)))
            f.bold = opt.get("bold", po.get("bold", False))
            f.color.rgb = _rgb(opt.get("color", po.get("color", color or C["ink"])))
    return tb


# ---------- 页面骨架 ----------
def cover(prs, num, title, tagline, strip, points):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=C["white"])
    # 左侧主信息
    text(s, 0.62, 1.85, 7.83, 0.21, f"MODULE A · 入门 · {num}",
         size=12, color=C["blue"], bold=True)
    text(s, 0.62, 2.05, 7.83, 1.3, num, size=72, color="E6EFF8", bold=True)
    text(s, 0.62, 3.41, 7.83, 0.72, title, size=37.5, color=C["ink"], bold=True)
    text(s, 0.62, 4.33, 7.83, 0.40, tagline, size=15.75, color=C["gray"])
    rect(s, 0.62, 4.98, 7.88, 0.68, fill=C["callout_bg"], radius=True)
    text(s, 0.83, 5.15, 7.46, 0.34, strip, size=12.75, color=C["ink"])
    # 右侧要点卡片
    y0 = 1.67 if len(points) >= 5 else 2.05
    step = 0.86 if len(points) >= 5 else 1.05
    for i, (h, sub) in enumerate(points):
        y = y0 + i * step
        rect(s, 8.96, y, 3.75, 0.72, fill=C["card_bg"], radius=True)
        text(s, 9.12, y + 0.27, 0.19, 0.19, f"{i+1:02d}", size=11.25, color=C["blue"], bold=True)
        text(s, 9.46, y + 0.15, 3.08, 0.22, h, size=12.75, color=C["ink"], bold=True)
        text(s, 9.46, y + 0.39, 3.08, 0.20, sub, size=9.75, color=C["gray"])
    return s


def contents(prs, subtitle, items):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=C["white"])
    text(s, 0.62, 2.83, 3.12, 0.21, "CONTENTS", size=12, color=C["blue"], bold=True)
    text(s, 0.62, 3.17, 3.12, 0.70, "本讲目录", size=30, color=C["ink"], bold=True)
    rect(s, 0.62, 4.07, 0.67, 0.04, fill=C["blue"])
    text(s, 0.62, 4.32, 3.12, 0.60, subtitle, size=13.5, color=C["gray"])
    y = 2.05
    for i, (h, sub) in enumerate(items):
        rect(s, 4.33, y, 8.38, 0.54, fill=C["card_bg"], radius=True)
        text(s, 4.33, y + 0.02, 0.58, 0.38, f"{i+1:02d}", size=16.5, color=C["blue"], bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 5.17, y + 0.04, 6.0, 0.29, h, size=16.5, color=C["ink"], bold=True)
        text(s, 11.10, y + 0.11, 1.55, 0.21, sub, size=9.75, color=C["gray"], align=PP_ALIGN.RIGHT)
        y += 0.72
    return s


def start_page(prs, num, prev_title, prev_a, prev_b, strip, goals, oneline):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=C["white"])
    text(s, 0.62, 0.62, 12.08, 0.19, f"{num} · 起点", size=11.25, color=C["blue"], bold=True)
    text(s, 0.62, 0.92, 12.08, 0.51, "上一讲回顾与本讲目标", size=25.5, color=C["ink"], bold=True)
    rect(s, 0.62, 1.59, 12.08, 0.012, fill=C["blue"])
    text(s, 0.62, 1.88, 5.71, 0.25, prev_title, size=13.5, color=C["blue"], bold=True)
    text(s, 0.62, 2.27, 5.71, 0.75, prev_a, size=13.5, color=C["ink"])
    text(s, 0.62, 3.15, 5.71, 0.45, prev_b, size=13.5, color=C["ink"])
    rect(s, 0.62, 3.74, 5.71, 0.66, fill=C["callout_bg"], radius=True)
    text(s, 0.79, 3.91, 5.38, 0.34, strip, size=12.75, color=C["blue"])
    rect(s, 6.67, 1.88, 0.012, 4.59, fill=C["line"])
    text(s, 7.01, 1.88, 5.70, 0.25, "本讲结束你能做到", size=13.5, color=C["blue"], bold=True)
    y = 2.27
    for g in goals:
        text(s, 7.01, y, 0.17, 0.23, "✓", size=12, color=C["blue"], bold=True)
        text(s, 7.30, y, 5.41, 0.34, g, size=12.75, color=C["ink"])
        y += 0.47
    text(s, 0.62, 6.66, 12.08, 0.22, oneline, size=11.25, color=C["gray_foot"])
    return s


def part_page(prs, part, title, items, note, lecture="A03 · 流程控制与函数"):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=C["navy"])
    text(s, 0.62, 2.21, 12.08, 0.23, f"PART {part}", size=13.5, color=C["pale_blue"], bold=True)
    text(s, 0.62, 2.60, 12.08, 0.93, title, size=48, color=C["white"], bold=True)
    rect(s, 0.62, 3.82, 0.83, 0.04, fill=C["amber"])
    text(s, 0.62, 4.20, 12.08, 0.47, items, size=16.5, color="C9D9F0")
    text(s, 0.62, 5.08, 12.08, 0.21, note, size=12, color=C["pale_blue"])
    text(s, 0.62, 6.92, 6.0, 0.2, f"对应教材 {lecture}", size=10, color="7FA0CF")
    return s


def head(s, part_label, title, keypage=False):
    text(s, 0.62, 0.62, 12.08, 0.19, part_label, size=11.25,
         color=C["pale_blue"] if keypage else C["blue"], bold=True)
    text(s, 0.62, 0.92, 12.08, 0.51, title, size=25.5, color=C["white"] if keypage else C["ink"], bold=True)
    rect(s, 0.62, 1.59, 12.08, 0.02, fill=C["blue2"] if keypage else C["blue"])


def keypage_bg(s):
    rect(s, 0, 0, W, H, fill=C["navy"])


def callout(s, x, y, w, h, runs, tone="amber", size=12.0, radius=True):
    bg = C["note_bg"] if tone == "amber" else C["callout_bg"]
    ink = C["note_ink"] if tone == "amber" else C["blue"]
    rect(s, x, y, w, h, fill=bg, radius=radius)
    if isinstance(runs, str):
        runs = [(runs, {})]
    elif runs and isinstance(runs[0], str):
        runs = [(r, {}) for r in runs]
    text(s, x + 0.15, y + 0.05, w - 0.3, h - 0.1, runs, size=size, color=ink,
         anchor=MSO_ANCHOR.MIDDLE)


# ---------- 代码 token 着色 ----------
KW = {"if","else","switch","case","default","break","continue","for","while","do",
      "return","void","int","double","float","long","short","char","bool","const",
      "auto","struct","class","static","inline","sizeof","true","false","nullptr",
      "unsigned","signed","template","typename","using","new","delete","try","catch",
      "throw","public","private","protected","virtual","override","final"}
TYPE_HINT = {"std","cout","endl","cin","abs","fabs","min","max","size","printf"}


def _tokenize(code):
    """返回 [(token, kind)]，kind ∈ kw/type/num/str/comment/ws/txt/op"""
    out = []
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if c == "\n":
            out.append(("\n", "nl")); i += 1
        elif c in " \t":
            j = i
            while j < n and code[j] in " \t": j += 1
            out.append((code[i:j], "ws")); i = j
        elif code.startswith("//", i):
            j = code.find("\n", i)
            j = n if j < 0 else j
            out.append((code[i:j], "comment")); i = j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2); j = n if j < 0 else j + 2
            out.append((code[i:j], "comment")); i = j
        elif c == '"':
            j = i + 1
            while j < n:
                if code[j] == "\\": j += 2; continue
                if code[j] == '"': j += 1; break
                j += 1
            out.append((code[i:j], "str")); i = j
        elif c == "'":
            j = i + 1
            while j < n and code[j] != "'":
                j += 2 if code[j] == "\\" else 1
            j = min(j + 1, n)
            out.append((code[i:j], "str")); i = j
        elif c.isdigit():
            j = i
            while j < n and (code[j].isalnum() or code[j] in "._"): j += 1
            out.append((code[i:j], "num")); i = j
        elif c.isalpha() or c == "_":
            j = i
            while j < n and (code[j].isalnum() or code[j] == "_"): j += 1
            w = code[i:j]
            if w in KW: k = "kw"
            elif w in TYPE_HINT or (j < n and code[j] == "("): k = "type"
            else: k = "txt"
            out.append((w, k)); i = j
        else:
            j = i
            while j < n and code[j] in "+-*/%=<>!&|^~?:;,()[]{}.#": j += 1
            if j == i: j = i + 1
            out.append((code[i:j], "op")); i = j
    return out


# Python 关键字 / 内建（与 C++ 分开，避免污染 C++ 着色）
KW_PY = {"def", "class", "import", "from", "as", "return", "if", "else",
         "elif", "for", "while", "in", "not", "and", "or", "is", "None",
         "True", "False", "lambda", "with", "try", "except", "finally",
         "raise", "yield", "pass", "break", "continue", "global", "self"}
TYPE_HINT_PY = {"print", "len", "str", "int", "float", "list", "dict",
                "super", "range", "enumerate", "zip", "isinstance", "open"}


def _tokenize_py(code):
    """Python 版 tokenizer：# 注释、f-string 前缀、Python 关键字。"""
    out = []
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if c == "\n":
            out.append(("\n", "nl")); i += 1
        elif c in " \t":
            j = i
            while j < n and code[j] in " \t": j += 1
            out.append((code[i:j], "ws")); i = j
        elif c == "#":
            j = code.find("\n", i); j = n if j < 0 else j
            out.append((code[i:j], "comment")); i = j
        elif code.startswith(("'''", '"""'), i):
            q = code[i:i+3]; j = code.find(q, i+3); j = n if j < 0 else j+3
            out.append((code[i:j], "str")); i = j
        elif c in "\"'":
            j = i + 1
            while j < n:
                if code[j] == "\\": j += 2; continue
                if code[j] == c: j += 1; break
                j += 1
            out.append((code[i:j], "str")); i = j
        elif c.isdigit():
            j = i
            while j < n and (code[j].isalnum() or code[j] in "._"): j += 1
            out.append((code[i:j], "num")); i = j
        elif c.isalpha() or c == "_":
            j = i
            while j < n and (code[j].isalnum() or code[j] == "_"): j += 1
            w = code[i:j]
            if w in KW_PY: k = "kw"
            elif w in TYPE_HINT_PY or (j < n and code[j] == "("): k = "type"
            else: k = "txt"
            out.append((w, k)); i = j
        else:
            j = i
            while j < n and code[j] in "+-*/%=<>!&|^~?:;,()[]{}.@": j += 1
            if j == i: j = i + 1
            out.append((code[i:j], "op")); i = j
    return out


KIND_COLOR = {"kw":C["kw"], "type":C["type"], "num":C["num"], "str":C["str"],
              "comment":C["comment"], "ws":C["code_ws"], "txt":C["code_txt"],
              "op":C["kw"]}

# 浅色代码主题（浅底深字，避免大面积黑底）：与 README 7.3 示例色值一致
KIND_COLOR_LIGHT = {"kw":"1E4FA8", "type":"0F766E", "num":"7C3AED",
                    "str":"B45309", "comment":"8B97A8", "ws":"C7CFDA",
                    "txt":"1A2230", "op":"1E4FA8"}


def code_block(s, x, y, w, h, code, size=10.5, gutter=True, highlight=None,
               theme="dark", line_pt=None, lang="cpp"):
    """代码框，按 token 着色。theme='dark' 深底浅字（默认）/ 'light' 浅底深字。
    highlight: 需高亮的行号集合（1-based），加左侧竖条。
    line_pt: 给定则按精确磅值设行距（跨平台可预测），行高 = line_pt/72 英寸。
    lang: 'cpp'（默认）/ 'py'（Python tokenizer，识别 # 注释与 Python 关键字）。"""
    tok_fn = _tokenize_py if lang == "py" else _tokenize
    light = theme == "light"
    bg = "F5F7FA" if light else C["code_bg"]
    cmap = KIND_COLOR_LIGHT if light else KIND_COLOR
    gutter_col = "9AA5B1" if light else "5A6675"
    accent = C["amber2"] if light else C["amber"]
    rect(s, x, y, w, h, fill=bg, line=C["line"] if light else None, radius=False)
    lines = code.split("\n")
    tb = s.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.10),
                              Inches(w - 0.3), Inches(h - 0.16))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for li, line in enumerate(lines):
        p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
        p.line_spacing = Pt(line_pt) if line_pt else 1.0
        p.space_after = Pt(0)
        if gutter:
            r = p.add_run(); r.text = f"{li+1:>2} "
            r.font.name = MONO; r.font.size = Pt(size - 1.2)
            r.font.color.rgb = _rgb(gutter_col)
        for tok, kind in tok_fn(line):
            if kind == "nl": continue
            r = p.add_run(); r.text = tok
            r.font.name = MONO; r.font.size = Pt(size)
            r.font.color.rgb = _rgb(cmap[kind])
        if highlight and (li + 1) in highlight:
            r = p.add_run(); r.text = "  ◀"
            r.font.name = FONT; r.font.size = Pt(size - 1)
            r.font.color.rgb = _rgb(accent)
    if highlight:
        for ln in highlight:
            if 1 <= ln <= len(lines):
                ly = y + 0.10 + (ln - 1) * ((line_pt or size * 1.02) / 72)
                rect(s, x, ly - 0.02, 0.05, size * 1.15 / 72, fill=accent)
    return tb


def bullet_card(s, x, y, w, h, num, title, body, accent=None):
    rect(s, x, y, w, h, fill=C["card_bg"], radius=True)
    rect(s, x + 0.22, y + 0.24, 0.44, 0.44, fill=accent or C["blue"], radius=True)
    text(s, x + 0.22, y + 0.34, 0.44, 0.24, str(num), size=12, color=C["white"],
         bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.80, y + 0.24, w - 1.0, 0.30, title, size=15, color=C["ink"], bold=True)
    text(s, x + 0.80, y + 0.60, w - 1.0, h - 0.7, body, size=12, color=C["gray"])


def table(s, x, y, w, col_w, rows, size=13.5, row_h=0.57, first_col_blue=True):
    """rows: list of list[str]；第一行为表头。col_w 为各列宽（英寸）。"""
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
            cell.fill.fore_color.rgb = _rgb(C["navy"] if ri == 0 else (C["white"] if ri % 2 else "F7FAFE"))
            cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.05); cell.margin_bottom = Inches(0.05)
            tf = cell.text_frame; tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            r = p.add_run(); r.text = str(val)
            r.font.name = FONT; r.font.size = Pt(size)
            if ri == 0:
                r.font.color.rgb = _rgb(C["white"]); r.font.bold = True
            elif ci == 0 and first_col_blue:
                r.font.color.rgb = _rgb(C["blue"]); r.font.bold = True
            else:
                r.font.color.rgb = _rgb(C["ink"])
    return shp


def pitfalls(prs, items, title="五个常见的坑"):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=C["white"])
    text(s, 0.62, 0.62, 12.08, 0.19, "本讲收尾", size=11.25, color=C["blue"], bold=True)
    text(s, 0.62, 0.92, 12.08, 0.51, title, size=25.5, color=C["ink"], bold=True)
    rect(s, 0.62, 1.59, 12.08, 0.02, fill=C["blue"])
    y = 1.88
    for t, d in items:
        rect(s, 0.62, y, 12.08, 0.82, fill=C["card_bg"], radius=True)
        rect(s, 0.77, y + 0.14, 0.30, 0.30, fill=C["amber2"], radius=True)
        text(s, 0.77, y + 0.16, 0.30, 0.24, "!", size=12, color=C["white"],
             bold=True, align=PP_ALIGN.CENTER)
        text(s, 1.19, y + 0.12, 11.38, 0.26, t, size=13.5, color=C["ink"], bold=True)
        text(s, 1.19, y + 0.40, 11.38, 0.30, d, size=12, color=C["gray"])
        y += 0.95
    return s


def tasks(prs, tasks, note, title="动手任务"):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=C["white"])
    text(s, 0.62, 0.62, 12.08, 0.19, "本讲收尾", size=11.25, color=C["blue"], bold=True)
    text(s, 0.62, 0.92, 12.08, 0.51, title, size=25.5, color=C["ink"], bold=True)
    rect(s, 0.62, 1.59, 12.08, 0.02, fill=C["blue"])
    y = 1.88
    h = 1.97 if len(tasks) == 2 else 2.5
    for i, (t, body, accept) in enumerate(tasks):
        rect(s, 0.67, y, 12.08, h, fill=C["card_bg"], radius=True)
        rect(s, 0.67, y, 12.08, h, fill=None, line=C["line"], radius=True)
        text(s, 0.90, y + 0.22, 11.58, 0.27, f"任务 {i+1} · {t}", size=14.25,
             color=C["blue"], bold=True)
        text(s, 0.90, y + 0.62, 11.58, 0.80, body, size=12.75, color=C["ink"])
        text(s, 0.90, y + 1.45, 11.58, 0.28, accept, size=12, color=C["gray"])
        y += h + 0.18
    text(s, 0.62, 6.57, 12.08, 0.30, note, size=11.25, color=C["gray_foot"])
    return s


def next_page(prs, num, title, lines, chips, module="模块 A 入门"):
    s = blank(prs)
    rect(s, 0, 0, W, H, fill=C["white"])
    text(s, 1.40, 2.66, 1.79, 1.88, f"{num:02d}", size=80, color="E6EFF8", bold=True)
    text(s, 2.02, 4.61, 0.55, 0.23, "NEXT", size=11.25, color=C["blue"], bold=True)
    text(s, 4.46, 2.14, 8.25, 0.21, f"下一讲 · {module}", size=11.25, color=C["blue"], bold=True)
    text(s, 4.46, 2.47, 8.25, 0.70, title, size=34, color=C["ink"], bold=True)
    rect(s, 4.46, 3.38, 0.75, 0.04, fill=C["blue"])
    y = 3.67
    for ln in lines:
        text(s, 4.46, y, 8.25, 0.43, ln, size=13.5, color=C["gray"])
        y += 0.55
    x = 4.46
    for chip in chips:
        w = 0.30 + 0.135 * len(chip) * 2
        rect(s, x, 4.98, w, 0.40, fill=C["callout_bg"], radius=True)
        text(s, x, 5.00, w, 0.36, chip, size=11.25, color=C["blue"], bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        x += w + 0.13
    return s


# ---------- A04 专用：贯穿全课的核心图 ----------
def memory_map(s, x, y, w, addr=True, h=4.55):
    """内存四区纵向分段图（全课复用底图）。返回底部 y。"""
    zones = [
        ("栈区  stack", "局部变量 · 形参 · 返回地址",
         "编译器自动分配/回收", "高地址 0x7fff… ↓ 向下增长", "3D7BD9"),
        ("堆区  heap", "new / malloc 出来的对象",
         "程序员 new / delete，手动管理", "↑ 向上增长", "1E4FA8"),
        ("全局区 / 静态区", "全局变量 · static · 常量",
         "程序启动分配，结束回收", ".data / .bss", "6A5ACD"),
        ("代码区  .text", "函数指令 · 字符串字面量",
         "只读，编译时确定", "低地址 0x55…", "0E3F8C"),
    ]
    zh = h / 4
    for i, (name, store, who, addr_note, col) in enumerate(zones):
        zy = y + i * zh
        rect(s, x, zy, w, zh - 0.06, fill=C["card_bg"], radius=True)
        rect(s, x, zy, 0.09, zh - 0.06, fill=col)
        text(s, x + 0.24, zy + 0.12, w * 0.34, 0.30, name, size=14, color=col, bold=True)
        text(s, x + 0.24, zy + 0.48, w * 0.42, 0.28, store, size=11.25, color=C["ink"])
        text(s, x + 0.24, zy + 0.80, w * 0.42, 0.26, who, size=10.5, color=C["gray"])
        if addr:
            text(s, x + w * 0.58, zy + 0.30, w * 0.40, 0.32, addr_note,
                 size=10.5, color=C["gray"], align=PP_ALIGN.RIGHT)
    return y + h


def pointer_ref_compare(s, x, y, w, h=3.5):
    """指针 vs 引用 对比图：指针是独立盒子，引用是别名贴纸。"""
    colw = w / 2 - 0.12
    # 左：指针
    rect(s, x, y, colw, h, fill=C["card_bg"], radius=True)
    text(s, x + 0.20, y + 0.14, colw - 0.4, 0.30, "指针 p —— 独立的盒子", size=14,
         color=C["blue"], bold=True)
    rect(s, x + 0.30, y + 0.70, 1.55, 0.62, fill=C["white"], line=C["blue"], radius=True)
    text(s, x + 0.38, y + 0.80, 1.40, 0.24, "p (8 字节)", size=11, color=C["blue"], bold=True)
    text(s, x + 0.38, y + 1.06, 1.40, 0.22, "存着 0x1000", size=10, color=C["gray"])
    text(s, x + 2.05, y + 0.88, 0.5, 0.3, "⟶", size=20, color=C["amber2"], bold=True)
    rect(s, x + 2.60, y + 0.70, colw - 2.9, 0.62, fill=C["white"], line=C["line"], radius=True)
    text(s, x + 2.70, y + 0.80, colw - 3.1, 0.24, "x = 42", size=11, color=C["ink"], bold=True)
    text(s, x + 2.70, y + 1.06, colw - 3.1, 0.22, "变量本体", size=10, color=C["gray"])
    text(s, x + 0.30, y + 1.60, colw - 0.6, 1.4,
         "• p 自己占 8 字节，有自己的地址\n• 可以让 p 指向别处：p = &y\n• 可以为空：p = nullptr\n• 解引用才拿到值：*p",
         size=11.25, color=C["ink"], line_spacing=1.35)
    # 右：引用
    rx = x + colw + 0.24
    rect(s, rx, y, colw, h, fill=C["card_bg"], radius=True)
    text(s, rx + 0.20, y + 0.14, colw - 0.4, 0.30, "引用 r —— 别名贴纸", size=14,
         color="6A5ACD", bold=True)
    rect(s, rx + 0.30, y + 0.70, colw - 0.6, 0.62, fill=C["white"], line="6A5ACD", radius=True)
    text(s, rx + 0.42, y + 0.80, colw - 0.9, 0.24, "x（r 直接贴在上面）", size=11,
         color="6A5ACD", bold=True)
    text(s, rx + 0.42, y + 1.06, colw - 0.9, 0.22, "r 与 x 是同一块内存", size=10, color=C["gray"])
    text(s, rx + 0.30, y + 1.60, colw - 0.6, 1.4,
         "• 编译期是指针常量，概念上是别名\n• 不能改绑：r 永远引用 x\n• 不能为空，必须初始化\n• 直接当变量用：r = 10 改的是 x",
         size=11.25, color=C["ink"], line_spacing=1.35)


# ---------- A05/D17 专用：CMake target 依赖图 ----------
def cmake_target_graph(s, x, y, w, h=3.3, lib=True, export=False):
    """库 target → 可执行 target 的箭头图。export=True 用于 D17 加导出层。"""
    ny = y + 0.12
    text(s, x, ny, w, 0.28, "CMake 不是文件列表，是 target 之间的关系",
         size=14, color=C["blue"], bold=True)
    # 左侧：库 target
    ly = y + 0.72
    rect(s, x + 0.30, ly, 3.55, 1.10, fill=C["callout_bg"], line=C["blue"], radius=True)
    text(s, x + 0.50, ly + 0.16, 3.15, 0.28, "目标 A：库", size=13.5, color=C["blue"], bold=True)
    text(s, x + 0.50, ly + 0.52, 3.15, 0.50,
         "add_library(laser ...)\ntarget_include_directories(laser PUBLIC include)",
         size=10, color=C["ink"], line_spacing=1.2)
    # 箭头
    text(s, x + 4.05, ly + 0.35, 1.05, 0.5, "──▶", size=22, color=C["amber2"], bold=True)
    text(s, x + 4.05, ly + 0.80, 1.05, 0.25, "target_link_libraries", size=8.5, color=C["gray"])
    # 右侧：可执行 target
    rect(s, x + 5.25, ly, w - 5.55, 1.10, fill=C["callout_bg"], line=C["blue"], radius=True)
    rx = x + 5.45
    text(s, rx, ly + 0.16, w - 6.0, 0.28, "目标 B：可执行", size=13.5, color=C["blue"], bold=True)
    text(s, rx, ly + 0.52, w - 6.0, 0.50,
         "add_executable(app main.cpp)\ntarget_link_libraries(app PRIVATE laser)",
         size=10, color=C["ink"], line_spacing=1.2)
    # 底部说明
    note_y = ly + 1.35
    rect(s, x + 0.30, note_y, w - 0.6, h - 1.95, fill=C["card_bg"], radius=True)
    text(s, x + 0.50, note_y + 0.14, w - 1.0, h - 2.2,
         "• PUBLIC：头文件路径传给下游，链接 laser 的人也能 #include 到它的头\n"
         "• PRIVATE：只给自己用，下游看不见\n"
         "• 改一个 target 的属性，依赖它的 target 自动跟着变",
         size=11, color=C["ink"], line_spacing=1.35)
    return s


# ---------- SVG 支持：矢量源 → 高分辨率 PNG → 幻灯片 ----------
def add_svg(s, svg_path, x, y, w, h=None, scale=4, png_path=None):
    """把 SVG 画出的矢量图插入幻灯片。

    python-pptx 1.0.2 不支持原生 SVG，因此走 cairosvg 光栅化：
    SVG 作为可编辑的矢量源文件保留在仓库，插入 PPT 的是高分辨率 PNG。

    参数
      svg_path : SVG 文件路径（.svg）
      x, y, w  : 目标位置与宽度（英寸），h 省略则按 SVG 宽高比自动算
      h        : 目标高度（英寸）；给出则按此拉伸，一般省略即可
      scale    : 渲染倍率，默认 4（≈384dpi），投影或放大都清晰
      png_path : 可选，指定临时 PNG 输出路径；默认写到 svg_path + '.png'

    返回插入的 picture shape。
    """
    try:
        import cairosvg
    except ImportError as e:
        raise RuntimeError("插入 SVG 需要 cairosvg：sudo pip3 install cairosvg") from e

    wpx = max(1, int(round(w * 96 * scale)))
    if h is not None:
        hpx = max(1, int(round(h * 96 * scale)))
        kw = dict(output_width=wpx, output_height=hpx)
    else:
        kw = dict(output_width=wpx)

    target = png_path or (str(svg_path) + ".png")
    cairosvg.svg2png(url=str(svg_path), write_to=target, **kw)
    if h is None:
        return s.shapes.add_picture(target, Inches(x), Inches(y), width=Inches(w))
    return s.shapes.add_picture(target, Inches(x), Inches(y),
                                width=Inches(w), height=Inches(h))


# ---------- B07 专用：构造析构时序 / 文件流状态机（轻形式页眉）----------
def dtor_timeline(s, y, rows, x=0.62, w=12.08, row_h=1.25):
    """三条退出路径的构造/析构时间轴。rows: [(场景名, 事件序列[(文字,色)], 结论色), ...]"""
    for i, (name, events, col) in enumerate(rows):
        ry = y + i * row_h
        rect(s, x, ry, w, row_h - 0.13, fill=C["card_bg"], radius=True)
        rect(s, x, ry, 0.08, row_h - 0.13, fill=col)
        text(s, x + 0.22, ry + 0.10, 2.55, 0.30, name, size=13.5, color=col, bold=True)
        # 事件卡片横向排列
        cx = x + 2.90
        for label, tone in events:
            fill = {"ctor": C["callout_bg"], "body": "FFFFFF", "dtor": "FFF1E3"}.get(tone, C["card_bg"])
            tc = {"ctor": C["blue"], "body": C["ink"], "dtor": C["note_ink"]}.get(tone, C["ink"])
            rect(s, cx, ry + 0.28, 1.62, 0.52, fill=fill, line=C["line"], radius=True)
            text(s, cx + 0.06, ry + 0.40, 1.50, 0.28, label, size=10.5, color=tc,
                 bold=(tone == "dtor"), align=PP_ALIGN.CENTER)
            cx += 1.72
    return y + len(rows) * row_h


def stream_state_machine(s, x, y, w, h=3.6):
    """文件流四态 good/eof/fail/bad 与迁移。"""
    states = [("good", "可读写", C["blue"]), ("eof", "读到末尾", C["amber2"]),
              ("fail", "操作失败", "C05621"), ("bad", "流损坏", "8B1A1A")]
    sw = (w - 0.30 * 3) / 4
    for i, (name, desc, col) in enumerate(states):
        sx = x + i * (sw + 0.30)
        rect(s, sx, y, sw, 1.15, fill=C["card_bg"], line=col, radius=True, line_w=1.4)
        text(s, sx + 0.10, y + 0.20, sw - 0.20, 0.34, name, size=18, color=col,
             bold=True, align=PP_ALIGN.CENTER)
        text(s, sx + 0.10, y + 0.62, sw - 0.20, 0.28, desc, size=11, color=C["gray"],
             align=PP_ALIGN.CENTER)
        if i < 3:
            text(s, sx + sw + 0.02, y + 0.38, 0.28, 0.34, "→", size=16, color=C["gray"],
                 align=PP_ALIGN.CENTER)
    text(s, x + 0.10, y + 1.45, w - 0.2, 0.34, "典型迁移（本机 g++ 实测，istringstream \"42 7\"）：",
         size=12.75, color=C["ink"], bold=True)
    rect(s, x + 0.10, y + 1.88, w - 0.2, h - 1.98, fill=C["callout_bg"], radius=True)
    text(s, x + 0.30, y + 2.04, w - 0.6, h - 2.2,
         "读 42 → good=1, eof=0, fail=0\n"
         "读 7（末尾）→ good=0, eof=1, fail=0\n"
         "再读一次（越界）→ good=0, eof=1, fail=1\n"
         "打开文件失败 → fail=1（good=0）",
         size=12, color=C["ink"], line_spacing=1.30)
    return s


def cover_contents(prs, num, title, tagline, parts, module="MODULE B · 核心"):
    """封面 + 目录合一页（新规范）：讲次/标题/定位 + 4-5 个部分，直接进正文。"""
    s = blank(prs)
    rect(s, 0, 0, W, 0.16, fill=C["blue"])
    text(s, 0.72, 0.55, 11.9, 0.34, f"{module} · {num}", size=13, color=C["blue"], bold=True)
    text(s, 0.70, 1.00, 11.9, 1.0, title, size=38, color=C["navy"], bold=True)
    text(s, 0.72, 2.05, 11.9, 0.5, tagline, size=15, color=C["gray"])
    text(s, 0.72, 2.92, 4.0, 0.32, "本讲目录", size=14, color=C["blue"], bold=True)
    for i, (t, sub) in enumerate(parts):
        y = 3.42 + i * 0.72
        rect(s, 0.72, y, 0.52, 0.52, fill=C["blue"], radius=True)
        text(s, 0.72, y + 0.06, 0.52, 0.34, f"{i+1:02d}", size=13, color=C["white"],
             bold=True, align=PP_ALIGN.CENTER)
        text(s, 1.45, y - 0.01, 6.2, 0.36, t, size=15, color=C["ink"], bold=True)
        text(s, 1.45, y + 0.33, 10.8, 0.28, sub, size=11, color=C["gray"])
    return s


def body_head(s, chapter, title, keypage=False, lecture="07"):
    """正文页页眉：本讲 · 当前标题（新规范要求每页标注所属标题）。"""
    if keypage:
        keypage_bg(s)
    rect(s, 0, 0, W, 0.06, fill=C["blue"])
    text(s, 0.62, 0.22, 12.0, 0.26, f"{lecture} · {chapter}", size=11, color=C["blue"], bold=True)
    text(s, 0.62, 0.55, 12.08, 0.52, title, size=23, color=C["navy"], bold=True)
    return 1.18


# ---------- 新规范收尾：在已 body_head 的页面上画内容区（页眉已由 body_head 负责）----------
def pitfalls_list(s, y, items):
    """画「常见错误清单」内容区。items: [(坑, 说明), ...]，返回底部 y。"""
    for t, d in items:
        rect(s, 0.62, y, 12.08, 0.82, fill=C["card_bg"], radius=True)
        rect(s, 0.77, y + 0.14, 0.30, 0.30, fill=C["amber2"], radius=True)
        text(s, 0.77, y + 0.16, 0.30, 0.24, "!", size=12, color=C["white"],
             bold=True, align=PP_ALIGN.CENTER)
        text(s, 1.19, y + 0.12, 11.38, 0.26, t, size=13.5, color=C["ink"], bold=True)
        text(s, 1.19, y + 0.40, 11.38, 0.30, d, size=12, color=C["gray"])
        y += 0.95
    return y


def tasks_list(s, y, items, note):
    """画「动手任务」内容区。items: [(任务名, 要求), ...]，返回底部 y。"""
    h = 2.05 if len(items) == 2 else 2.5
    for i, (t, body) in enumerate(items):
        rect(s, 0.67, y, 12.08, h, fill=C["card_bg"], radius=True)
        rect(s, 0.67, y, 12.08, h, fill=None, line=C["line"], radius=True)
        text(s, 0.90, y + 0.20, 11.58, 0.30, f"任务 {i+1} · {t}", size=14.25,
             color=C["blue"], bold=True)
        text(s, 0.90, y + 0.62, 11.58, h - 0.9, body, size=12.75, color=C["ink"])
        y += h + 0.18
    text(s, 0.67, y + 0.02, 12.08, 0.34, note, size=11.25, color=C["gray_foot"])
    return y


# ---------- D14 专用：C++ 标准演进时间轴 ----------
def standard_timeline(s, x, y, w, items, h=2.9):
    """C++ 标准演进时间轴。items: [(版本, 年份, 关键词, 色), ...]"""
    n = len(items)
    gap = 0.18
    cw = (w - gap * (n - 1)) / n
    # 主轴线
    rect(s, x, y + 0.42, w, 0.035, fill=C["line"])
    for i, (ver, year, kw, col) in enumerate(items):
        cx = x + i * (cw + gap)
        # 年份在上
        text(s, cx, y + 0.02, cw, 0.30, year, size=13, color=C["gray"], bold=True,
             align=PP_ALIGN.CENTER)
        # 圆点
        rect(s, cx + cw / 2 - 0.09, y + 0.36, 0.18, 0.18, fill=col, radius=True)
        # 版本卡片
        rect(s, cx, y + 0.72, cw, h - 0.72, fill=C["card_bg"], radius=True)
        rect(s, cx, y + 0.72, cw, 0.07, fill=col)
        text(s, cx + 0.08, y + 0.90, cw - 0.16, 0.36, ver, size=17, color=col,
             bold=True, align=PP_ALIGN.CENTER)
        text(s, cx + 0.10, y + 1.32, cw - 0.20, h - 1.42, kw, size=10.5,
             color=C["ink"], line_spacing=1.25, align=PP_ALIGN.CENTER)
    return y + h


def feature_two_col(s, y, left_title, left_items, right_title, right_items,
                    x=0.62, w=12.08, col="blue"):
    """左『该用』右『别用』的双栏对照卡片。返回底部 y。"""
    cw = w / 2 - 0.12
    for i, (title, items, tone, tcol) in enumerate([
            (left_title, left_items, "EDF7EF", "1B7A3D"),
            (right_title, right_items, "FFF1F0", "C05621")]):
        cx = x + i * (cw + 0.24)
        rect(s, cx, y, cw, 3.1, fill=C["card_bg"], radius=True)
        rect(s, cx, y, cw, 0.06, fill=tcol)
        text(s, cx + 0.24, y + 0.18, cw - 0.48, 0.32, title, size=14, color=tcol, bold=True)
        paras(s, cx + 0.24, y + 0.62, cw - 0.48, 2.35, items, size=11.5,
              color=C["ink"], gap=6)
    return y + 3.1


# ---------- 页脚：C++ 标准标注（README 硬要求：C++20 页必须标）----------
def std_note(s, label="本页代码需 -std=c++20 编译", color=None):
    """右下角页脚标注编译标准。"""
    text(s, 8.0, 7.12, 4.7, 0.26, label, size=9.5,
         color=color or C["amber2"], bold=True, align=PP_ALIGN.RIGHT)


# ---------- 运行结果输出框（D15/D16 起共用）：左竖色条 + 小标签 + 等宽正文 ----------
def out_block(s, x, y, w, h, lines, size=10.0, label="运行结果（本机实测）",
              accent="1B7A3D", gap=2):
    rect(s, x, y, w, h, fill="F7F9FC", line=C["line"])
    rect(s, x, y, 0.055, h, fill=accent)
    text(s, x + 0.18, y + 0.09, w - 0.3, 0.22, label, size=9.0,
         color=C["gray_foot"], bold=True)
    paras(s, x + 0.18, y + 0.36, w - 0.32, h - 0.44,
          [(ln, {"font": MONO, "size": size, "color": C["ink"]}) for ln in lines],
          gap=gap)
