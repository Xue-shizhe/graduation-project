# -*- coding: utf-8 -*-
"""检查 docx 页面/样式/表格/段落格式，输出到文件。"""
import io
import sys
from docx import Document
from docx.shared import Pt

src = sys.argv[1]
out = sys.argv[2]
buf = []


def p(s=""):
    buf.append(str(s))


d = Document(src)
sec = d.sections[0]
p("=== SECTION ===")
p("page  %s x %s" % (sec.page_width, sec.page_height))
p("margins L/R/T/B: %s %s %s %s" % (sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin))
p("header/footer dist: %s %s" % (sec.header_distance, sec.footer_distance))

p("\n=== STYLES ===")
for name in ["Normal", "正文", "首行缩进", "标题"]:
    try:
        st = d.styles[name]
        p("%s: font=%s size=%s" % (name, st.font.name, st.font.size))
    except KeyError:
        p("%s: <none>" % name)

p("\n=== TABLES ===")
for ti, t in enumerate(d.tables):
    p("table %d: rows=%d cols=%d" % (ti, len(t.rows), len(t.columns)))
    for ri, row in enumerate(t.rows):
        cells = []
        for ci, cell in enumerate(row.cells):
            txt = cell.text.replace("\n", " ")
            cells.append("[%d]%d字:%s" % (ci, len(txt), txt[:30]))
        p("  r%d: %s" % (ri, " || ".join(cells)))

p("\n=== 内容单元格段落格式 ===")
for ti, t in enumerate(d.tables):
    for ri, row in enumerate(t.rows):
        for ci, cell in enumerate(row.cells):
            if len(cell.text.strip()) > 200:  # 长内容单元格
                p("--- cell t%d r%d c%d, %d chars, %d paras ---" % (ti, ri, ci, len(cell.text), len(cell.paragraphs)))
                for pi, para in enumerate(cell.paragraphs[:6]):
                    pf = para.paragraph_format
                    r0 = para.runs[0] if para.runs else None
                    p("  p%d len=%d style=%s align=%s indent=%s spacing=%s" % (
                        pi, len(para.text), para.style.name, pf.alignment,
                        pf.first_line_indent, pf.line_spacing))
                    if r0 is not None:
                        p("     run font=%s size=%s bold=%s eastasia=%s" % (
                            r0.font.name, r0.font.size, r0.font.bold,
                            r0._element.rPr.rFonts.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia") if (r0._element.rPr is not None and r0._element.rPr.rFonts is not None) else None))

with io.open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(buf))
print("OK ->", out)
