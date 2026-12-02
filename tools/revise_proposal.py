# -*- coding: utf-8 -*-
"""按导师批注重写开题报告正文：压缩篇幅、统一字体/缩进、补环境说明、精简创新点。"""
import sys
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = r"X:\pythonProject\Graduation project\开题报告_hjm_v1.docx"
DST = r"X:\pythonProject\Graduation project\开题报告_修改版.docx"

BODY_PT = 10.5   # 五号
INDENT_PT = 21   # 2 汉字 @10.5pt

BG = [
    ("h", "选题背景"),
    ("p", "在数字经济与实体经济深度融合的背景下，计算机视觉、自助结算、电子价签等数字化工具已在大型连锁商超与品牌专卖店广泛应用，但厨具零售市场的主体仍是分布于社区、乡镇的中小型个体门店。这类门店经营规模小、信息化预算有限，数字化水平明显低于连锁门店。"),
    ("p", "中小型厨具门店单店SKU常达数百款，同品类在尺寸、材质、品牌、套装规格上差异显著，价格跨度大、定价规则复杂。门店多为个体经营，常由家属或临时人员看店，价格管理依赖纸质价签与人工记忆：价签易污损、丢失、错放，调价需逐张更换；临时店员难以熟记全部规格与价格，易出现报错价、错收款，既影响顾客体验，也造成利润损失与价格纠纷。"),
    ("p", "现有方案与门店需求存在错位：B端货架稽核与智能收银系统部署成本高、按年收费，个体门店难以承担；扫码查价依赖商品条码，遇条码遮挡或无包装商品无法使用，且不支持自建价格库；通用识别应用多面向消费者比价，与门店自主定价不符。"),
    ("p", "因此，面向中小型厨具门店的低成本、轻量化价格快速识别方案仍较缺乏，具有明确的现实需求与应用价值。"),
    ("h", "目的和意义"),
    ("p", "本课题拟设计并实现一套基于计算机视觉的商品价格快速识别系统，采用轻量化后端与移动端Web前端相结合的架构。用户通过手机浏览器拍摄商品，系统自动完成商品检测、SKU识别与价格匹配，返回名称、规格与价格；同时为店主提供可视化价格库管理，支持自主维护商品信息与定价，无需专用硬件与高额部署成本。"),
    ("p", "在理论层面，本课题聚焦厨具零售垂直场景，针对金属反光强、同款多规格视觉相似度高、标注样本有限等问题，优化目标检测与细粒度分类算法，提出“视觉识别+文本辅助”的多模态融合策略，可为同类小品类零售识别提供参考。在实践层面，系统以低成本架构解决临时店员查价慢、价签维护难等问题，助力小型门店低成本数字化升级。"),
]

RESEARCH = [
    ("h", "主要内容"),
    ("p", "系统采用前后端分离的轻量化架构。服务端负责数据管理、业务逻辑与算法推理，包含四个模块：①商品信息管理，提供SKU增删改查，维护名称、规格、分类、价格与样图；②用户与权限管理，区分店主与店员权限；③识别记录管理，保存识别请求与结果，支持查询统计；④算法服务，部署检测与OCR模型，接收图片并返回识别结果。移动端提供四个模块：①拍照识别，调用摄像头拍摄上传并展示名称、规格与价格；②商品查询，按分类或关键词检索；③识别历史，查看当前账号历史记录；④OCR辅助，提取包装规格文字并展示识别依据。"),
    ("h", "核心算法"),
    ("p", "算法体系以计算机视觉为核心，结合迁移学习、多模态融合与轻量化推理，核心模型基于PyTorch训练，包含五部分。"),
    ("p", "（1）基于改进YOLO11的商品检测。以YOLO11s为基础，采用分层训练：先用SKU-110K密集货架数据预训练，学习通用商品定位能力；再以公开厨具数据与自建门店数据微调，针对金属反光与不规则形状优化损失函数与锚框策略。"),
    ("p", "（2）基于迁移学习的细粒度分类。以大规模商品数据预训练的骨干网络为底座，冻结底层特征，仅微调顶层分类头，降低小样本过拟合，实现多SKU细粒度分类。"),
    ("p", "（3）基于PaddleOCR的文字识别。采用PaddleOCR 3.7.0（PP-OCRv6）中文预训练模型，针对小字体、倾斜与反光表面进行微调，提取规格、型号与价格文字，为融合提供文本支撑。"),
    ("p", "（4）视觉-文本多模态融合。将视觉分类置信度与OCR规格匹配结果进行决策级加权融合：视觉置信度较高时以视觉为主，OCR匹配到明确规格时提高对应类别权重；权重系数由验证集网格搜索确定，并通过消融实验验证融合效果。"),
    ("p", "（5）后端模型服务化与推理优化。将模型导出为ONNX，基于ONNX Runtime部署；通过模型量化、请求批处理与接口并发优化降低时延，使移动端Web请求的端到端响应控制在1秒以内。"),
    ("p", "开发与运行环境：算法在Windows 11系统下，使用PyCharm与Python 3.11.5解释器开发；深度学习框架为PyTorch 2.5.1（CUDA 12.1），检测模型基于Ultralytics 8.4.143，OCR采用PaddleOCR 3.7.0（PP-OCRv6）；模型以ONNX格式导出，推理引擎为ONNX Runtime 1.31；服务端采用Python 3.11与FastAPI，前端为HTML5/JavaScript响应式页面；训练与测试硬件为Intel i7-13620H处理器、16GB内存、NVIDIA RTX 4060 Laptop显卡（8GB显存）。"),
    ("h", "难点和拟解决的关键问题"),
    ("p", "（1）金属反光导致鲁棒性差。不锈钢厨具反光强，不同光照与角度下外观差异大，易漏检误分类。拟通过随机高光、亮度对比度扰动、色彩抖动与局部遮挡等数据增强，并引入轻量注意力模块强化轮廓与纹理特征，弱化高光影响。"),
    ("p", "（2）同款不同规格细粒度区分难。26/28/30cm等尺寸外观高度相似，纯视觉难以区分。拟采用“视觉为主、文本为辅”的融合方案，用OCR提取包装规格文字并与视觉结果决策级融合；规格缺失时向用户展示候选规格供选择。"),
    ("p", "（3）小样本泛化不足。门店真实标注样本有限，易过拟合。拟采用分层迁移学习：通用货架数据训练骨干，公开厨具数据迁移，自建小样本微调。"),
    ("p", "（4）Web访问响应性能约束。移动端Web受网络与后端算力限制。拟采用轻量模型、结构化剪枝与INT8量化，配合推理加速与图片压缩传输，将单请求响应控制在1秒内。"),
    ("h", "创新点"),
    ("p", "（1）面向厨具场景的视觉-文本多模态融合识别。针对金属反光与同款多规格外观相似问题，构建视觉分类与PP-OCR文本识别的决策级加权融合机制，以验证集网格搜索确定权重，用规格文本弥补纯视觉在细粒度区分上的不足，并通过消融实验验证其对mAP@0.5与Top-1准确率的提升。"),
    ("p", "（2）面向移动Web的轻量化推理优化。将检测与分类模型经ONNX导出与INT8量化后部署，对比量化前后的模型体积与单请求推理耗时，在精度损失可控的前提下降低端到端响应时延，支撑普通手机浏览器在1秒内完成识别。"),
    ("h", "预期成果"),
    ("p", "（1）一套厨具零售商品价格快速识别原型系统，具备拍照识别、价格库管理、OCR辅助与历史查询功能，可在手机浏览器访问。"),
    ("p", "（2）经厨具场景优化的检测与分类模型各1个，在自建测试集上目标检测mAP@0.5不低于85%，Top-1分类准确率不低于90%，单请求响应小于1秒。"),
    ("p", "（3）符合学校规范的本科毕业设计（论文）1篇。"),
    ("p", "（4）配套工程文档一套，含需求分析、系统设计、模型训练与测试报告。"),
]


def style_run(run, size=BODY_PT):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:eastAsia"), "宋体")


def clear_cell(cell):
    for p in list(cell.paragraphs):
        p._element.getparent().remove(p._element)


def fill_cell(cell, items):
    clear_cell(cell)
    for kind, text in items:
        para = cell.add_paragraph()
        pf = para.paragraph_format
        pf.line_spacing = 1.5
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        if kind == "p":
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.first_line_indent = Pt(INDENT_PT)
        else:
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.first_line_indent = None
        run = para.add_run(text)
        style_run(run)


d = Document(SRC)
t = d.tables[1]
fill_cell(t.rows[1].cells[1], BG)
fill_cell(t.rows[2].cells[1], RESEARCH)

# 进度计划：统一字号与中文字体，保留原文
for para in t.rows[3].cells[1].paragraphs:
    para.paragraph_format.line_spacing = 1.5
    para.paragraph_format.space_before = Pt(0)
    para.paragraph_format.space_after = Pt(0)
    for r in para.runs:
        style_run(r)

d.save(DST)
bg_chars = sum(len(x[1]) for x in BG)
rs_chars = sum(len(x[1]) for x in RESEARCH)
print("saved:", DST)
print("背景与意义 字数(含小标题):", bg_chars)
print("主要研究内容 字数:", rs_chars)
