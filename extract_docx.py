# -*- coding: utf-8 -*-
"""Extract full text (paragraphs + tables) from a .docx in document order."""
import io
import sys
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

path = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None
doc = Document(path)
lines = []

def iter_block_items(parent):
    from docx.oxml.ns import qn
    body = parent.element.body
    for child in body.iterchildren():
        if child.tag == qn('w:p'):
            yield Paragraph(child, parent)
        elif child.tag == qn('w:tbl'):
            yield Table(child, parent)

for block in iter_block_items(doc):
    if isinstance(block, Paragraph):
        text = block.text
        if text.strip():
            lines.append(text)
    elif isinstance(block, Table):
        for row in block.rows:
            cells = []
            seen = set()
            for cell in row.cells:
                if id(cell._tc) in seen:
                    continue
                seen.add(id(cell._tc))
                cells.append(cell.text.replace('\n', ' ').strip())
            line = ' | '.join(cells)
            if line.strip(' |'):
                lines.append('[TBL] ' + line)
        lines.append('--- end table ---')

content = '\n'.join(lines)
if out:
    with io.open(out, 'w', encoding='utf-8') as f:
        f.write(content)
    print('wrote', len(lines), 'lines to', out)
else:
    sys.stdout.write(content)
