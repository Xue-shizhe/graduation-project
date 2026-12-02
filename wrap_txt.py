# -*- coding: utf-8 -*-
import io, textwrap
p = r"X:\pythonProject\Graduation project\开题报告_文本.txt"
with io.open(p, 'r', encoding='utf-8') as f:
    lines = f.read().split('\n')
# wrap every line that is too long
out = []
for ln in lines:
    if len(ln) <= 120:
        out.append(ln)
    else:
        out.append(textwrap.fill(ln, width=120, break_long_words=True, break_on_hyphens=False))
with io.open(r"X:\pythonProject\Graduation project\开题报告_文本_完整.txt", 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('done')
