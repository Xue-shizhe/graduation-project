# -*- coding: utf-8 -*-
import urllib.request, json

def get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

urls = [
    ("hf-mirror api", "https://hf-mirror.com/api/datasets/dataset-ninja/sku110k"),
    ("modelscope search", "https://www.modelscope.cn/api/v1/dolphin/datasets?PageSize=20&Query=sku110k"),
    ("modelscope search2", "https://www.modelscope.cn/api/v1/datasets?Name=sku110k"),
]
for tag, u in urls:
    try:
        t = get(u)
        print(f"=== {tag} ===\n{t[:800]}\n")
    except Exception as e:
        print(f"=== {tag} FAIL === {type(e).__name__}: {str(e)[:150]}\n")
