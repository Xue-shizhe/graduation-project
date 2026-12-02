# -*- coding: utf-8 -*-
import urllib.request, json, time

def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

base = "https://www.modelscope.cn/api/v1/datasets/OmniData/SKU110K"
tree_url = base + "/repo/tree?Revision=master&Path=&PageNumber=1&PageSize=100"
try:
    data = json.loads(get(tree_url).decode("utf-8", "replace"))
    files = data.get("Data", {}).get("Files", [])
    print("files:", len(files))
    for f in files[:30]:
        print(" ", f.get("Type"), f.get("Path") or f.get("Name"), f.get("Size"))
except Exception as e:
    print("tree FAIL", type(e).__name__, str(e)[:150])

# speed test on a file via resolve url
def speed(url, nbytes=8*1024*1024, tag=""):
    req = urllib.request.Request(url, headers={"Range": f"bytes=0-{nbytes-1}", "User-Agent": "Mozilla/5.0"})
    t = time.time()
    try:
        r = urllib.request.urlopen(req, timeout=40)
        d = r.read(); dt = time.time() - t
        mb = len(d)/1024/1024
        print(f"[{tag}] {mb:.2f}MB in {dt:.1f}s = {mb/dt:.2f} MB/s")
    except Exception as e:
        print(f"[{tag}] FAIL {type(e).__name__}: {str(e)[:120]}")
