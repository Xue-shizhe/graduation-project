# -*- coding: utf-8 -*-
"""在 SKU-110K 测试集上评估预训练模型，并把结果写入报告。"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sandbox_compat  # noqa: F401

from ultralytics import YOLO

ROOT = r"X:\pythonProject\Graduation project"
WEIGHTS = os.path.join(ROOT, "runs", "detect", "sku110k_pretrain", "weights", "best.pt")
DATA = os.path.join(ROOT, "configs", "sku110k.yaml")

model = YOLO(WEIGHTS)
metrics = model.val(
    data=DATA,
    split="test",
    imgsz=640,
    batch=8,
    device=0,
    workers=0,
    project=os.path.join(ROOT, "runs", "detect"),
    name="sku110k_test",
    exist_ok=True,
    plots=False,
)

result = {
    "precision": float(metrics.box.p),
    "recall": float(metrics.box.r),
    "map50": float(metrics.box.map50),
    "map50_95": float(metrics.box.map),
}
print("TEST_RESULT_JSON " + json.dumps(result))
with open(os.path.join(ROOT, "runs", "detect", "sku110k_test", "result.json"), "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("EVAL_DONE")
