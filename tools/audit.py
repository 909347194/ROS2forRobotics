"""课件版面审计：文字实际包围盒与相邻元素碰撞、页密度、图形配比。"""
import math, sys, pathlib
from pptx import Presentation

EMU = 914400
NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

def w_in(t, pt):
    return sum(pt if ord(c) > 0x2E7F else pt * 0.52 for c in t) / 72.0

def text_bbox(sh):
    tf = sh.text_frame
    if not tf.text.strip():
        return None
    bp = tf._txBody.find(NS + "bodyPr")
    wrap = bp.get("wrap", "square") if bp is not None else "square"
    na = tf._txBody.find(".//" + NS + "normAutofit")
    scale = int(na.get("fontScale")) / 100000 if na is not None and na.get("fontScale") else 1.0
    bw = sh.width / EMU
    h = 0.0
    mw = 0.0
    for p in tf.paragraphs:
        pt = next((r.font.size.pt for r in p.runs if r.font.size), 14) * scale
        tw = w_in(p.text or "", pt)
        mw = max(mw, tw)
        h += (pt * 1.3 / 72) if wrap == "none" else \
             max(1, math.ceil(tw / max(bw - 0.12, 0.25))) * pt * 1.3 / 72
    width = mw if wrap == "none" else bw
    return (sh.left / EMU, sh.top / EMU, width, h)

def overlap(a, b, tol=0.04):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    ox = min(ax + aw, bx + bw) - max(ax, bx)
    oy = min(ay + ah, by + bh) - max(ay, by)
    if ox > tol and oy > tol:
        return round(ox * oy, 2)
    return 0

def audit(path):
    prs = Presentation(path)
    res = []
    for i, s in enumerate(prs.slides, 1):
        boxes = []
        chars = pic = tbl = 0
        for sh in s.shapes:
            if sh.shape_type == 13:
                pic += 1
            if sh.has_table:
                tbl += 1
            if sh.has_text_frame:
                chars += len(sh.text_frame.text.strip())
                bb = text_bbox(sh)
                if bb:
                    boxes.append((bb, sh.text_frame.text.strip().split("\n")[0][:22], sh))
        hits = []
        for j, (bb, label, sh) in enumerate(boxes):
            for k, (bb2, label2, sh2) in enumerate(boxes):
                if j >= k:
                    continue
                if sh.width / EMU < 0.3 or sh2.width / EMU < 0.3:
                    continue
                a = overlap(bb, bb2)
                if a > 0.25:
                    hits.append((a, label, label2))
        res.append((i, chars, pic, tbl, sorted(hits, reverse=True)))
    return res

if __name__ == "__main__":
    for p in sys.argv[1:]:
        rows = audit(p)
        n = sum(len(r[4]) for r in rows)
        dense = [r[0] for r in rows if r[1] > 650]
        print(f"\n### {pathlib.Path(p).name}")
        print(f"  文字块重叠 {n} 处；>650 字页 {dense}")
        for i, c, pic, tbl, hits in rows:
            if hits:
                for a, l1, l2 in hits[:2]:
                    print(f"  P{i:02d} 重叠 {a}in² 「{l1}」×「{l2}」")
