# -*- coding: utf-8 -*-
"""按段落导出指定单元格全文（带小标题识别与字数）。"""
import io
import sys
from docx import Document

src = sys.argv[1]
out = sys.argv[2]
buf = []
d = Document(src)
t = d.tables[1]


def dump(cell, tag):
    buf.append("\n########## %s : %d chars, %d paras ##########" % (tag, len(cell.text), len(cell.paragraphs)))
    for i, para in enumerate(cell.paragraphs):
        txt = para.text
        buf.append("\n--- P%02d (%d字) ---\n%s" % (i, len(txt), txt))


dump(t.rows[1].cells[1], "背景与意义")
dump(t.rows[2].cells[1], "主要研究内容")

with io.open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(buf))
print("OK")
