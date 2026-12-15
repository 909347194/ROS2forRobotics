# -*- coding: utf-8 -*-
"""克隆课件现有页的样式，替换文字内容，插入到指定位置。

用途：09 / 11 等没有生成器脚本的讲次，要补新页时不能重写整讲，
      就用本页型做模板克隆，保证新页与同讲其他页的字体、配色、几何完全一致。

用法：
    ins = SlideInserter(pptx_path)
    ins.clone_from(src_index, dst_index)   # 复制 src 页到 dst 位置
    ins.set_text(dst_index, shape_index, "新文字")
    ins.save()
"""
import copy

from pptx import Presentation
from pptx.util import Inches, Pt

NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PNS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


class SlideInserter:
    def __init__(self, path):
        self.path = path
        self.prs = Presentation(path)

    # ---------- 底层：克隆一页 ----------
    def clone_from(self, src_index, dst_index):
        """把 src_index 页复制一份插到 dst_index 位置（0 基）。"""
        src = self.prs.slides[src_index]
        blank = self.prs.slide_layouts[6]

        # 新建空白页，套用与源页相同的版式与背景
        new = self.prs.slides.add_slide(blank)
        # 删掉 layout 自带的占位符
        for shp in list(new.shapes):
            shp._element.getparent().remove(shp._element)

        # 复制背景
        src_cSld = src._element.find(PNS + "cSld")
        if src_cSld is not None:
            bg = src_cSld.find(PNS + "bg")
            if bg is not None:
                new_cSld = new._element.find(PNS + "cSld")
                new_cSld.insert(0, copy.deepcopy(bg))

        # 复制所有形状
        src_tree = src_cSld.find(PNS + "spTree")
        new_tree = new._element.find(PNS + "cSld").find(PNS + "spTree")
        for sp in src_tree:
            if sp.tag in (PNS + "nvGrpSpPr", PNS + "grpSpPr"):
                continue
            new_tree.append(copy.deepcopy(sp))

        # 把新页从末尾移到 dst_index
        sldIdLst = self.prs.slides._sldIdLst
        ids = list(sldIdLst)
        new_id = ids[-1]
        sldIdLst.remove(new_id)
        sldIdLst.insert(dst_index, new_id)
        return dst_index

    # ---------- 改内容 ----------
    def shape(self, slide_index, shape_index):
        return self.prs.slides[slide_index].shapes[shape_index]

    def find_shape(self, slide_index, needle):
        """按文本片段找到形状序号；找不到返回 None。"""
        for i, sh in enumerate(self.prs.slides[slide_index].shapes):
            if sh.has_text_frame and needle in sh.text_frame.text:
                return i
        return None

    def set_text(self, slide_index, shape_index, text, keep_style=True):
        """替换形状内文字；keep_style=True 时沿用第一个 run 的字号/字体/颜色。"""
        sh = self.shape(slide_index, shape_index)
        tf = sh.text_frame
        if not keep_style:
            tf.text = text
            return
        paras = tf.paragraphs
        if not paras:
            tf.text = text
            return
        # 取第一段的第一个 run 作为样式模板
        style = None
        for p in paras:
            if p.runs:
                style = p.runs[0]
                break
        # 清空所有段落，只留第一段
        for p in list(paras)[1:]:
            p._p.getparent().remove(p._p)
        p0 = tf.paragraphs[0]
        for r in list(p0.runs):
            r._r.getparent().remove(r._r)
        run = p0.add_run()
        run.text = text
        if style is not None:
            run.font.size = style.font.size
            run.font.bold = style.font.bold
            run.font.color.rgb = style.font.color.rgb
            rPr = run._r.get_or_add_rPr()
            src_rPr = style._r.find(NS + "rPr")
            if src_rPr is not None:
                for tag in ("latin", "ea", "cs"):
                    el = src_rPr.find(NS + tag)
                    if el is not None:
                        old = rPr.find(NS + tag)
                        if old is not None:
                            rPr.remove(old)
                        rPr.append(copy.deepcopy(el))

    def set_multiline(self, slide_index, shape_index, lines):
        """多行文本：第一行用原样式，其余行复制同一样式。"""
        sh = self.shape(slide_index, shape_index)
        tf = sh.text_frame
        style = None
        for p in tf.paragraphs:
            if p.runs:
                style = p.runs[0]
                break
        for p in list(tf.paragraphs)[1:]:
            p._p.getparent().remove(p._p)
        p0 = tf.paragraphs[0]
        for r in list(p0.runs):
            r._r.getparent().remove(r._r)
        for i, line in enumerate(lines):
            p = p0 if i == 0 else tf.add_paragraph()
            run = p.add_run()
            run.text = line
            if style is not None:
                run.font.size = style.font.size
                run.font.bold = style.font.bold
                run.font.color.rgb = style.font.color.rgb
                rPr = run._r.get_or_add_rPr()
                src_rPr = style._r.find(NS + "rPr")
                if src_rPr is not None:
                    for tag in ("latin", "ea", "cs"):
                        el = src_rPr.find(NS + tag)
                        if el is not None:
                            old = rPr.find(NS + tag)
                            if old is not None:
                                rPr.remove(old)
                            rPr.append(copy.deepcopy(el))

    def remove_shape(self, slide_index, shape_index):
        sh = self.shape(slide_index, shape_index)
        sh._element.getparent().remove(sh._element)

    def copy_shape(self, src_index, src_shape_index, dst_index):
        """把 src 页的某个形状复制到 dst 页末尾，返回 dst 页新形状序号。"""
        src_sp = self.prs.slides[src_index].shapes[src_shape_index]._element
        dst_tree = self.prs.slides[dst_index]._element.find(PNS + "cSld").find(PNS + "spTree")
        new_el = copy.deepcopy(src_sp)
        dst_tree.append(new_el)
        return len(self.prs.slides[dst_index].shapes) - 1

    def set_geom(self, slide_index, shape_index, left=None, top=None,
                 width=None, height=None):
        sh = self.shape(slide_index, shape_index)
        if left is not None:
            sh.left = Inches(left)
        if top is not None:
            sh.top = Inches(top)
        if width is not None:
            sh.width = Inches(width)
        if height is not None:
            sh.height = Inches(height)

    def set_fill(self, slide_index, shape_index, rgb):
        from pptx.dml.color import RGBColor
        sh = self.shape(slide_index, shape_index)
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor.from_string(rgb)

    def save(self):
        self.prs.save(self.path)
