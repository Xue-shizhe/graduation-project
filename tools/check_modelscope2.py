# -*- coding: utf-8 -*-
import urllib.request, json, time

def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

base = "https://www.modelscope.cn/api/v1/datasets/OmniData/SKU110K"

for p in ["raw", "sample"]:
    try:
        d = json.loads(get(f"{base}/repo/tree?Revision=master&Path={p}&PageNumber=1&PageSize=200"))
        files = d.get("Data", {}).get("Files", [])
        print(f"=== {p} ({len(files)} entries) ===")
        for f in files[:40]:
            print("  ", f.get("Type"), f.get("Path") or f.get("Name"), f.get("Size"))
    except Exception as e:
        print(f"=== {p} FAIL ===", type(e).__name__, str(e)[:120])

for name in ["quickstart.md", "metafile.yaml"]:
    try:
        print(f"\n=== {name} ===\n", get(f"{base}/repo?Revision=master&FilePath={name}")[:600])
    except Exception as e:
        print(f"=== {name} FAIL ===", type(e).__name__, str(e)[:120])
