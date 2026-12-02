# -*- coding: utf-8 -*-
"""通用 urllib 下载器（带续传/重试），绕开 ultralytics 的 curl/schannel 问题。"""
import os
import sys
import time
import urllib.request


def fetch(url, dest, retries=8, chunk=1024 * 1024):
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    for attempt in range(1, retries + 1):
        have = os.path.getsize(dest) if os.path.exists(dest) else 0
        headers = {"User-Agent": "Mozilla/5.0"}
        if have:
            headers["Range"] = "bytes=%d-" % have
        try:
            req = urllib.request.Request(url, headers=headers)
            r = urllib.request.urlopen(req, timeout=60)
            status = getattr(r, "status", 200)
            if have and status == 200:
                have = 0
            mode = "ab" if have else "wb"
            with open(dest, mode) as f:
                while True:
                    b = r.read(chunk)
                    if not b:
                        break
                    f.write(b)
            size = os.path.getsize(dest)
            if size < 1000:
                raise RuntimeError("downloaded too small: %d" % size)
            print("OK %s (%d bytes)" % (dest, size), flush=True)
            return dest
        except Exception as e:
            print("attempt %d failed: %s: %s" % (attempt, type(e).__name__, e), flush=True)
            time.sleep(3)
    raise RuntimeError("failed to download " + url)


if __name__ == "__main__":
    fetch(sys.argv[1], sys.argv[2])
