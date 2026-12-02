# -*- coding: utf-8 -*-
import urllib.request, socket, ssl

socket.setdefaulttimeout(12)

targets = [
    "https://pypi.tuna.tsinghua.edu.cn/simple/",
    "https://download.pytorch.org/whl/cu121/",
    "https://mirrors.aliyun.com/pytorch-wheels/cu121/",
    "https://hf-mirror.com",
    "https://www.modelscope.cn",
    "https://github.com",
]

ctx = ssl.create_default_context()
for u in targets:
    try:
        req = urllib.request.Request(u, method="GET", headers={"User-Agent": "Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=12, context=ctx)
        print(f"OK   {r.status:3d}  {u}")
    except Exception as e:
        print(f"FAIL      {u}  -> {type(e).__name__}: {str(e)[:100]}")
