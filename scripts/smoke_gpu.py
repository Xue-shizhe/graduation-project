# -*- coding: utf-8 -*-
"""不依赖网络的 GPU 冒烟测试 + 沙盒多进程规避。

ultralytics 的 cache_labels 用 multiprocessing ThreadPool，会创建命名管道，
在 DSH 沙盒里被拒（WinError 5）。这里把 ThreadPool 替换为串行实现，并用 workers=0。
"""
import os
import random

from PIL import Image, ImageDraw

import ultralytics.data.base as _ub
import ultralytics.data.dataset as _ud
import ultralytics.data.loaders as _ul


class _SerialPool:
    """ThreadPool 的串行替代：接口兼容，不创建任何进程/管道。"""

    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def imap(self, func, iterable, *a, **k):
        for item in iterable:
            yield func(item)

    def imap_unordered(self, func, iterable, *a, **k):
        for item in iterable:
            yield func(item)

    def map(self, func, iterable, *a, **k):
        return [func(i) for i in iterable]

    def close(self):
        pass

    def join(self):
        pass

    def terminate(self):
        pass


_ub.ThreadPool = _SerialPool
_ud.ThreadPool = _SerialPool
_ul.ThreadPool = _SerialPool

from ultralytics import YOLO  # noqa: E402

root = r"X:\pythonProject\Graduation project"
ds = os.path.join(root, "data", "smoke")
for split in ["train", "val"]:
    os.makedirs(os.path.join(ds, "images", split), exist_ok=True)
    os.makedirs(os.path.join(ds, "labels", split), exist_ok=True)

random.seed(0)


def gen(split, n):
    for i in range(n):
        W = H = 320
        img = Image.new("RGB", (W, H), (30, 30, 30))
        d = ImageDraw.Draw(img)
        lines = []
        for _ in range(random.randint(1, 3)):
            cls = random.randint(0, 1)
            w = random.randint(40, 120)
            h = random.randint(40, 120)
            x = random.randint(0, W - w - 1)
            y = random.randint(0, H - h - 1)
            color = (200, 80, 60) if cls == 0 else (60, 120, 200)
            d.rectangle([x, y, x + w, y + h], fill=color)
            lines.append("%d %.5f %.5f %.5f %.5f" % (
                cls, (x + w / 2) / W, (y + h / 2) / H, w / W, h / H))
        stem = "%s_%03d" % (split, i)
        img.save(os.path.join(ds, "images", split, stem + ".jpg"))
        with open(os.path.join(ds, "labels", split, stem + ".txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


gen("train", 16)
gen("val", 4)

yaml_path = os.path.join(ds, "smoke.yaml")
with open(yaml_path, "w", encoding="utf-8") as f:
    f.write("path: %s\ntrain: images/train\nval: images/val\nnames:\n  0: red\n  1: blue\n"
            % ds.replace("\\", "/"))

model = YOLO("yolo11s.pt")
model.train(
    data=yaml_path, epochs=1, imgsz=320, batch=4, device=0, workers=0,
    project="runs_smoke", name="synth", exist_ok=True, plots=False, verbose=True,
)
print("SMOKE_OK")
