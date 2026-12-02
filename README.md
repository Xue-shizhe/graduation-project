# 面向中小型厨具零售门店的商品价格快速识别系统

毕业设计项目：基于计算机视觉，在移动端实现「拍照 → 商品检测 → 品类识别 → 价格匹配」。

## 目录结构

```
├── configs/                 # 数据集/训练配置
│   └── sku110k.yaml
├── scripts/                 # 训练与评估脚本
│   ├── sandbox_compat.py    # 沙盒环境多进程兼容补丁
│   ├── train_sku110k.py     # SKU-110K 预训练
│   ├── eval_sku110k.py      # 测试集评估
│   └── smoke_gpu.py         # GPU 链路冒烟测试
├── tools/
│   ├── fetch.py             # urllib 下载器（绕开 curl/schannel 问题）
│   └── prepare_sku110k.py   # 数据集下载+解压+标注转换
├── docs/
│   ├── 数据采集与标注规范.md
│   └── 预训练报告_SKU-110K.md
└── data/                    # 冒烟测试用合成数据
```

## 环境

| 项 | 版本 |
|---|---|
| Python | 3.11.5 |
| PyTorch | 2.5.1+cu121 |
| Ultralytics | 8.4.143 |
| GPU | RTX 4060 Laptop 8GB |

## 复现

```bash
# 1. 准备 SKU-110K（约 12GB，自动断点续传/解压/转标注）
python tools/prepare_sku110k.py

# 2. 预训练 YOLO11s（10 epoch，约 1.8 小时）
python scripts/train_sku110k.py --epochs 10 --name sku110k_pretrain

# 3. 测试集评估
python scripts/eval_sku110k.py
```

## 预训练结果（SKU-110K 测试集）

| 指标 | 值 |
|---|---|
| Precision | 0.904 |
| Recall | 0.845 |
| mAP@0.5 | **0.912** |
| mAP@0.5:0.95 | 0.562 |

详见 [docs/预训练报告_SKU-110K.md](docs/预训练报告_SKU-110K.md)。

## 说明

- 数据集与模型权重体积大，不入库；按上面脚本自行生成。
- 本机环境存在 `schannel` TLS 与沙盒管道限制，脚本内已做兼容处理（`tools/fetch.py`、`scripts/sandbox_compat.py`）。
