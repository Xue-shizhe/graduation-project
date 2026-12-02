# -*- coding: utf-8 -*-
"""清除 docx 中的批注锚点与修订标记，得到干净提交版。"""
import sys
from docx import Document
from docx.oxml.ns import qn

path = sys.argv[1]
d = Document(path)
body = d.element.body

# 1) 删除批注范围锚点
for tag in ("w:commentRangeStart", "w:commentRangeEnd"):
    for el in body.findall(".//" + qn(tag)):
        el.getparent().remove(el)

# 2) 删除含 commentReference 的 run
for r in body.findall(".//" + qn("w:r")):
    if r.find(qn("w:commentReference")) is not None:
        r.getparent().remove(r)

# 3) 接受修订：w:ins 展开为普通内容
for ins in body.findall(".//" + qn("w:ins")):
    parent = ins.getparent()
    idx = parent.index(ins)
    for child in list(ins):
        parent.insert(idx, child)
        idx += 1
    parent.remove(ins)

# 4) 拒绝删除：移除 w:del
for dele in body.findall(".//" + qn("w:del")):
    dele.getparent().remove(dele)

# 5) 断开批注部件关系，使 comments.xml 不再保存
for rId, rel in list(d.part.rels.items()):
    if "comments" in rel.reltype:
        d.part.drop_rel(rId)

d.save(path)
print("cleaned:", path)

# 校验
d2 = Document(path)
left_c = sum(1 for _ in d2.element.body.findall(".//" + qn("w:commentReference")))
left_i = sum(1 for _ in d2.element.body.findall(".//" + qn("w:ins")))
left_d = sum(1 for _ in d2.element.body.findall(".//" + qn("w:del")))
print("remaining comments=%d ins=%d del=%d" % (left_c, left_i, left_d))
