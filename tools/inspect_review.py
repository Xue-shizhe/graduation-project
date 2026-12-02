# -*- coding: utf-8 -*-
"""读取 docx 的正文 + 批注(comments) + 修订(tracked changes) + 高亮/彩色标记。"""
import io
import os
import sys
import zipfile
from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

src = sys.argv[1]
out_text = sys.argv[2]
out_review = sys.argv[3]

z = zipfile.ZipFile(src)
names = z.namelist()


def read_xml(name):
    return etree.fromstring(z.read(name)) if name in names else None


doc = read_xml("word/document.xml")

# ---------- 正文（段落 + 表格，按文档顺序） ----------
lines = []


def text_of(el):
    return "".join(t.text or "" for t in el.iter(W + "t"))


body = doc.find(W + "body")
for child in body.iterchildren():
    if child.tag == W + "p":
        t = text_of(child)
        if t.strip():
            lines.append(t)
    elif child.tag == W + "tbl":
        for tr in child.iter(W + "tr"):
            cells = []
            for tc in tr.iter(W + "tc"):
                txt = " ".join(text_of(p) for p in tc.iter(W + "p"))
                cells.append(txt.strip())
            row = " | ".join(c for c in cells if c)
            if row.strip(" |"):
                lines.append("[TBL] " + row)
        lines.append("--- end table ---")

with io.open(out_text, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

# ---------- 批注 ----------
review = []

comments = read_xml("word/comments.xml")
comments_map = {}
if comments is not None:
    for c in comments.iter(W + "comment"):
        cid = c.get(W + "id")
        author = c.get(W + "author")
        date = c.get(W + "date")
        ctext = " ".join("".join(t.text or "" for t in p.iter(W + "t")) for p in c.iter(W + "p"))
        comments_map[cid] = (author, date, ctext.strip())
        review.append("【批注 id=%s】%s %s：%s" % (cid, author or "", date or "", ctext.strip()))

# 批注锚定的正文
if comments_map:
    anchored = {}
    active = []
    for el in doc.iter():
        if el.tag == W + "commentRangeStart":
            active.append(el.get(W + "id"))
        elif el.tag == W + "commentRangeEnd":
            cid = el.get(W + "id")
            if cid in active:
                active.remove(cid)
        elif el.tag == W + "t" and active:
            for cid in active:
                anchored.setdefault(cid, []).append(el.text or "")
    review.append("")
    review.append("=== 批注锚定文本 ===")
    for cid, (author, date, ctext) in comments_map.items():
        span = "".join(anchored.get(cid, []))
        review.append("【id=%s】原文：%s" % (cid, span[:300]))

# ---------- 修订 ----------
review.append("")
review.append("=== 修订（tracked changes）===")
ins = list(doc.iter(W + "ins"))
dels = list(doc.iter(W + "del"))
review.append("新增(ins) 数量：%d" % len(ins))
for e in ins[:50]:
    txt = "".join(t.text or "" for t in e.iter(W + "t"))
    if txt.strip():
        review.append("  [INS] " + txt.strip()[:200])
review.append("删除(del) 数量：%d" % len(dels))
for e in dels[:50]:
    txt = "".join(t.text or "" for t in e.iter(W + "t"))
    if txt.strip():
        review.append("  [DEL] " + txt.strip()[:200])

# ---------- 高亮 / 彩色文字 ----------
review.append("")
review.append("=== 高亮/彩色标记 ===")
for r in doc.iter(W + "r"):
    rpr = r.find(W + "rPr")
    if rpr is None:
        continue
    hl = rpr.find(W + "highlight")
    color = rpr.find(W + "color")
    txt = "".join(t.text or "" for t in r.iter(W + "t"))
    if not txt.strip():
        continue
    if hl is not None:
        review.append("  [高亮 %s] %s" % (hl.get(W + "val"), txt.strip()[:150]))
    elif color is not None and color.get(W + "val") not in ("auto", "000000", None):
        review.append("  [颜色 %s] %s" % (color.get(W + "val"), txt.strip()[:150]))

with io.open(out_review, "w", encoding="utf-8") as f:
    f.write("\n".join(review))

print("parts:", [n for n in names if n.startswith("word/") and n.endswith(".xml")])
print("TEXT ->", out_text)
print("REVIEW ->", out_review)
