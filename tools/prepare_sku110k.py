# -*- coding: utf-8 -*-
"""
SKU-110K 准备脚本（断点续传 + 解压 + 标注转换），可重复运行。
下载 -> 解压 -> 重命名 -> CSV转YOLO txt -> 删除压缩包
"""
import os
import sys
import time
import tarfile
import shutil
import urllib.request
import urllib.error

ROOT = r"X:\pythonProject\Graduation project"
DS_DIR = os.path.join(ROOT, "datasets")
ARCHIVE = os.path.join(DS_DIR, "SKU110K_fixed.tar.gz")
EXTRACTED = os.path.join(DS_DIR, "SKU110K_fixed")
TARGET = os.path.join(DS_DIR, "SKU-110K")
LOG = os.path.join(DS_DIR, "prepare.log")
URL = "http://trax-geometry.s3.amazonaws.com/cvpr_challenge/SKU110K_fixed.tar.gz"


def log(msg):
    line = "[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def download():
    os.makedirs(DS_DIR, exist_ok=True)
    if os.path.exists(TARGET) and os.path.isdir(os.path.join(TARGET, "images")):
        log("SKU-110K already prepared, skip download")
        return
    total = None
    attempt = 0
    while True:
        attempt += 1
        have = os.path.getsize(ARCHIVE) if os.path.exists(ARCHIVE) else 0
        headers = {"User-Agent": "Mozilla/5.0"}
        if have:
            headers["Range"] = "bytes=%d-" % have
        try:
            req = urllib.request.Request(URL, headers=headers)
            r = urllib.request.urlopen(req, timeout=60)
            status = getattr(r, "status", 200)
            # 服务器忽略 Range 时回 200 全量，必须重下避免拼接损坏
            if have and status == 200:
                log("server ignored Range, restart from zero")
                have = 0
            cr = r.headers.get("Content-Range")
            if cr and "/" in cr:
                total = int(cr.rsplit("/", 1)[1])
            elif total is None:
                cl = r.headers.get("Content-Length")
                if cl:
                    total = int(cl) + have
            mode = "ab" if have else "wb"
            last_report = have
            with open(ARCHIVE, mode) as f:
                while True:
                    chunk = r.read(1024 * 1024)
                    if not chunk:
                        break
                    f.write(chunk)
                    have += len(chunk)
                    if have - last_report >= 200 * 1024 * 1024:
                        last_report = have
                        pct = (have / total * 100) if total else 0
                        log("downloaded %.2f / %.2f GB (%.1f%%)" % (have / 1e9, (total or 0) / 1e9, pct))
            got = os.path.getsize(ARCHIVE)
            if total and got < total:
                log("incomplete: got %d / %d, retry" % (got, total))
                time.sleep(3)
                continue
            log("download complete: %.2f GB" % (got / 1e9))
            return
        except Exception as e:
            log("attempt %d failed: %s: %s" % (attempt, type(e).__name__, e))
            time.sleep(5)
            if attempt > 300:
                raise


def extract():
    if os.path.exists(TARGET) and os.path.isdir(os.path.join(TARGET, "images")):
        log("already extracted")
        return
    if not os.path.exists(ARCHIVE):
        raise RuntimeError("archive missing")
    log("extracting ...")
    with tarfile.open(ARCHIVE, "r:gz") as t:
        t.extractall(DS_DIR)
    log("extract done")
    src = EXTRACTED
    if not os.path.isdir(src):
        # 兼容可能的目录名差异
        for n in os.listdir(DS_DIR):
            p = os.path.join(DS_DIR, n)
            if os.path.isdir(p) and os.path.isdir(os.path.join(p, "images")):
                src = p
                break
    if os.path.exists(TARGET):
        shutil.rmtree(TARGET)
    os.rename(src, TARGET)
    log("renamed to %s" % TARGET)


def convert():
    import numpy as np
    import pandas as pd

    lab_dir = os.path.join(TARGET, "labels")
    if os.path.isdir(lab_dir) and len(os.listdir(lab_dir)) > 10000:
        log("labels already converted")
        return
    os.makedirs(lab_dir, exist_ok=True)
    names = ["image", "x1", "y1", "x2", "y2", "class", "image_width", "image_height"]
    splits = {"annotations_train.csv": "train", "annotations_val.csv": "val", "annotations_test.csv": "test"}
    for csv_name, split in splits.items():
        p = os.path.join(TARGET, "annotations", csv_name)
        if not os.path.exists(p):
            log("missing %s" % csv_name)
            continue
        log("converting %s ..." % csv_name)
        df = pd.read_csv(p, header=None, names=names)
        w = df["image_width"].to_numpy(dtype="float64")
        h = df["image_height"].to_numpy(dtype="float64")
        xc = ((df["x1"] + df["x2"]) / 2.0) / w
        yc = ((df["y1"] + df["y2"]) / 2.0) / h
        bw = (df["x2"] - df["x1"]) / w
        bh = (df["y2"] - df["y1"]) / h
        out = pd.DataFrame({
            "image": df["image"].to_numpy(),
            "line": ["0 %.5f %.5f %.5f %.5f" % (a, b, c, d) for a, b, c, d in zip(xc, yc, bw, bh)],
        })
        # 写 split 列表
        with open(os.path.join(TARGET, split + ".txt"), "w", encoding="utf-8") as f:
            for s in pd.unique(df["image"].to_numpy()):
                f.write("./images/%s\n" % s)
        # 写标签
        for im, g in out.groupby("image"):
            stem = os.path.splitext(im)[0]
            with open(os.path.join(lab_dir, stem + ".txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(g["line"].tolist()) + "\n")
        log("converted %s: %d boxes" % (csv_name, len(df)))
    # 校验计数
    for split in splits.values():
        p = os.path.join(TARGET, split + ".txt")
        if os.path.exists(p):
            n = sum(1 for _ in open(p, encoding="utf-8"))
            log("%s.txt: %d images" % (split, n))


def cleanup():
    if os.path.exists(ARCHIVE):
        try:
            os.remove(ARCHIVE)
            log("removed archive to free space")
        except Exception as e:
            log("could not remove archive: %s" % e)


if __name__ == "__main__":
    try:
        download()
        extract()
        convert()
        cleanup()
        log("ALL DONE")
    except Exception as e:
        log("FATAL: %s: %s" % (type(e).__name__, e))
        raise
