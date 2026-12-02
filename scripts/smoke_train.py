# -*- coding: utf-8 -*-
"""GPU 训练链路冒烟测试：COCO 预训练 YOLO11s 在 coco8 上跑 1 epoch，验证 CUDA 正常。"""
import torch
from ultralytics import YOLO

print("torch:", torch.__version__)
print("cuda available:", torch.cuda.is_available())
print("device:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu")

model = YOLO("yolo11s.pt")
results = model.train(
    data="coco8.yaml",
    epochs=1,
    imgsz=640,
    batch=8,
    device=0,
    project="runs_smoke",
    name="coco8",
    exist_ok=True,
    verbose=True,
)
print("SMOKE_OK")
