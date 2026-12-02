# -*- coding: utf-8 -*-
import time, urllib.request, importlib.util

print("polars:", bool(importlib.util.find_spec("polars")))

def speed(url, nbytes=8*1024*1024, tag=""):
    req = urllib.request.Request(url, headers={
        "Range": f"bytes=0-{nbytes-1}",
        "User-Agent": "Mozilla/5.0",
    })
    t = time.time()
    try:
        r = urllib.request.urlopen(req, timeout=40)
        data = r.read()
        dt = time.time() - t
        mb = len(data) / 1024 / 1024
        print(f"[{tag}] got {mb:.2f} MB in {dt:.1f}s = {mb/dt:.2f} MB/s  Content-Range={r.headers.get('Content-Range')}")
    except Exception as e:
        print(f"[{tag}] FAIL {type(e).__name__}: {str(e)[:120]}")

speed("http://trax-geometry.s3.amazonaws.com/cvpr_challenge/SKU110K_fixed.tar.gz", tag="S3 (official)")
speed("https://hf-mirror.com/datasets/dataset-ninja/sku110k/resolve/main/README.md", nbytes=200000, tag="hf-mirror README")
