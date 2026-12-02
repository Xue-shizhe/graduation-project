# -*- coding: utf-8 -*-
"""SKU-110K 预训练：在密集货架数据上训练 YOLO11s，得到"通用商品定位"底座。

用法:
    python scripts/train_sku110k.py --epochs 30
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sandbox_compat  # noqa: F401  先打补丁，再导入 ultralytics

from ultralytics import YOLO

ROOT = r"X:\pythonProject\Graduation project"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--device", default="0")
    ap.add_argument("--model", default=os.path.join(ROOT, "yolo11s.pt"))
    ap.add_argument("--data", default=os.path.join(ROOT, "configs", "sku110k.yaml"))
    ap.add_argument("--name", default="sku110k_pretrain")
    ap.add_argument("--fraction", type=float, default=1.0, help="使用训练集比例(测速用)")
    args = ap.parse_args()

    if not os.path.exists(args.data):
        raise SystemExit("dataset yaml not found: " + args.data)

    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        workers=0,
        fraction=args.fraction,
        project=os.path.join(ROOT, "runs", "detect"),
        name=args.name,
        exist_ok=True,
        plots=False,
        verbose=True,
    )
    print("PRETRAIN_DONE")


if __name__ == "__main__":
    main()
