# SKU-110K 预训练报告

日期：2026-11-06
项目：面向中小型厨具零售门店的商品价格快速识别系统

---

## 1. 目标

在 SKU-110K 密集货架数据集上预训练 YOLO11s，让模型掌握"在杂乱场景中定位商品"的通用能力，作为后续**厨具检测微调**的初始化权重（对应开题报告"分层训练策略"第一层）。

---

## 2. 环境

| 项 | 值 |
|---|---|
| Python | 3.11.5（`X:\python\python.exe`） |
| PyTorch | 2.5.1+cu121 |
| Ultralytics | 8.4.143 |
| GPU | NVIDIA GeForce RTX 4060 Laptop（8GB） |
| 显存占用 | 约 3.2 GB |

**环境适配记录（复现时注意）**
- ultralytics 自带下载器走 `curl`，在本机 schannel 报错 → 改用 `tools/fetch.py`（urllib）。
- 沙盒禁止多进程命名管道，`cache_labels` 会 WinError 5 → 用 `scripts/sandbox_compat.py` 把 ThreadPool 串行化。
- 数据集原始包中少量 JPEG 损坏，ultralytics 自动修复/跳过，不影响训练。

---

## 3. 数据

| 划分 | 图片数 | 标注框数 |
|---|---|---|
| train | 8216 | 1,208,482 |
| val | 588 | 90,968 |
| test | 2935 | 431,419 |

- 类别：1 类 `object`
- 数据集路径：`datasets/SKU-110K/`（含 `images/`、`labels/`、`train.txt`、`val.txt`、`test.txt`）

---

## 4. 训练配置

- 模型：`yolo11s.pt`（COCO 预训练）
- epochs：10
- imgsz：640
- batch：8
- device：0（CUDA）
- workers：0（沙盒兼容）
- optimizer：AdamW（ultralytics 自动选择）
- 训练时长：**1.842 小时**（约 11 分钟/轮）

---

## 5. 每轮指标（验证集）

| epoch | mAP@0.5 | mAP@0.5:0.95 | 累计耗时(s) |
|---|---|---|---|
| 1 | 0.8286 | 0.4715 | 717 |
| 2 | 0.8401 | 0.4900 | 1375 |
| 3 | 0.8616 | 0.5053 | 2042 |
| 4 | 0.8743 | 0.5161 | 2682 |
| 5 | 0.8791 | 0.5263 | 3344 |
| 6 | 0.8867 | 0.5291 | 4008 |
| 7 | 0.8859 | 0.5365 | 4667 |
| 8 | 0.8955 | 0.5452 | 5303 |
| 9 | 0.8987 | 0.5491 | 5974 |
| 10 | **0.9054** | **0.5549** | 6631 |

---

## 6. 测试集最终结果

| 指标 | 值 |
|---|---|
| Precision | **0.904** |
| Recall | **0.845** |
| mAP@0.5 | **0.912** |
| mAP@0.5:0.95 | **0.562** |

- 测试集：2935 张图 / 431,419 个框
- 推理速度：约 **7.9 ms/图**（GPU，含预处理/后处理约 9 ms）
- 结果文件：`runs/detect/sku110k_test/result.json`

---

## 7. 产物

| 文件 | 说明 |
|---|---|
| `runs/detect/sku110k_pretrain/weights/best.pt` | 最佳权重（19.1 MB，已剥离优化器） |
| `runs/detect/sku110k_pretrain/weights/last.pt` | 最后一轮权重 |
| `runs/detect/sku110k_pretrain/results.csv` | 逐轮指标 |
| `runs/detect/sku110k_test/result.json` | 测试集指标 |

---

## 8. 结论

- 10 轮足够：mAP@0.5 从 0.829 涨到 0.912，第 8 轮后增速明显放缓，已接近收敛。
- 该模型是**单类"商品定位器"**，只负责"找到商品框"，不做品类分类；正好匹配系统架构中"检测 → 裁剪 → 分类"的第一阶段。
- 后续厨具数据微调时，用 `best.pt` 初始化，而不是 COCO 的 `yolo11s.pt`。

---

## 9. 下一步

1. 门店实拍并标注厨具数据（按 `docs/数据采集与标注规范.md`）
2. 用 `best.pt` 初始化，微调厨具检测（单类 product）
3. 训练 20 类细粒度分类模型（MobileNetV3 / EfficientNet-B0）
4. OCR 模块（PP-OCR）验证与微调
5. 端侧导出（ONNX → NCNN）与 Android 集成
