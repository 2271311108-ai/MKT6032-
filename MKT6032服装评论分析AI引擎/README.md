# 服装评论分析AI引擎

基于《服装产品评论分析AI Agent PRD》实现的可落地引擎原型，将非结构化用户评论转化为结构化、可决策的数据资产。

## 📋 功能特性

| 功能模块 | 说明 |
|---------|------|
| **属性识别** | 识别10大服装属性（材质、版型、尺码、做工、舒适度等） |
| **情感评分** | [-1, +1] 区间评分，支持否定词和程度副词处理 |
| **关键词溯源** | 定位触发评分的原文词语，每个评分可解释 |
| **用户标签** | 自动识别性别、新老客、行为标签 |
| **Excel导出** | 按PRD格式导出，一条评论展开为多行 |
| **可视化报告** | 雷达图、词云、人群差异分析图 |
| **洞察生成** | 自动识别问题点、机会点、改进建议 |

## 📁 文件结构

```
服装评论分析AI引擎/
├── 产品设计详细方案.md    # 详细技术方案文档
├── review_analysis_engine.py # 核心分析引擎
├── excel_exporter.py        # Excel导出与报告生成
├── sample_data.py          # 示例数据
├── demo.py                 # 演示脚本
├── requirements.txt        # 依赖清单
└── README.md              # 本文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 最小安装（仅核心功能）
pip install pandas numpy openpyxl

# 完整安装（包含可视化）
pip install pandas numpy openpyxl matplotlib plotly wordcloud
```

### 2. 运行演示

```bash
cd 服装评论分析AI引擎
python demo.py
```

### 3. 基本使用

#### 单条评论分析

```python
from review_analysis_engine import analyze_single_review

result = analyze_single_review(
    "这件衣服版型很好看，但是面料有点闷",
    review_id="R001"
)

print(f"综合评分: {result['overall_score']}")
for attr in result['attribute_results']:
    print(f"{attr['attribute']}: {attr['score']} ({attr['keywords']})")
```

#### 批量分析

```python
from review_analysis_engine import analyze_reviews_batch

data = [
    {"review_id": "R001", "review_text": "版型很好看，面料舒适"},
    {"review_id": "R002", "review_text": "尺码偏小，有点闷"}
]

results = analyze_reviews_batch(data)
```

#### Excel导出

```python
from excel_exporter import export_to_excel, generate_analysis_report

# 导出Excel
excel_path = export_to_excel(results, output_dir="./output")

# 生成完整报告（含图表）
report = generate_analysis_report(results, output_dir="./output")
print(f"Excel: {report['excel_path']}")
print(f"图表: {report['charts']}")
print(f"洞察: {report['insights']}")
```

## 📊 Excel输出格式

严格按照PRD定义字段格式：

| 字段 | 说明 |
|-----|------|
| Product_ID | 商品ID |
| Review_ID | 评论ID |
| User_ID | 用户ID |
| 用户标签 | 性别/新老客/行为标签 |
| 原始评论 | 完整评论文本 |
| 属性 | 属性名称（如版型、材质等） |
| 情感评分 | [-1, +1] |
| 情感关键词 | 触发评分的原文词语 |
| 情感极性 | 正面/负面/中性 |
| 时间 | 评论时间 |

**特点**: 一条评论按属性展开成多行，方便透视分析。

## 🔧 核心算法说明

### 属性识别

使用正向最大匹配（MMseg）算法，结合服装行业专属词典识别属性词。

### 情感评分

```
最终分数 = 基础分数 × 程度系数 × 否定系数
```

- 基础分数：词典中的情感词分值
- 程度系数：`非常`(1.5)、`很`(1.2)、`有点`(0.8)
- 否定系数：`不`(-1.0)、`不太`(-0.8)

### 评分归一化

分数映射到 [-1, +1] 区间：
- > 0.15 → 正面
- < -0.15 → 负面
- 其他 → 中性

## 📈 性能指标

| 指标 | 目标值 | 说明 |
|-----|-------|------|
| 单条分析 | ≤50ms | 单条评论分析时间 |
| 批量分析 | ≤3s/1000条 | 批量处理性能 |
| 属性识别准确率 | ≥90% | 依赖词典完整性 |
| 情感评分一致性 | ≥85% | 评分与语义一致性 |

## 🎯 使用场景

1. **选品阶段**: 识别高评分属性组合
2. **产品优化**: 定位差评集中点
3. **营销策略**: 针对不同人群提炼卖点
4. **竞品分析**: 对比不同产品的属性评分

## 📝 示例数据

引擎内置20条真实风格的示例评论，可直接用于测试：

```python
from sample_data import get_sample_reviews

reviews = get_sample_reviews()
print(f"获取到 {len(reviews)} 条示例评论")
```

## 🔮 扩展方向

1. **多语言支持**: 接入翻译API，支持英文、东南亚语言
2. **大模型增强**: 接入LLM API提升属性识别准确率
3. **电商平台对接**: 淘宝、京东、拼多多数据直连
4. **实时监控**: 接入新品评论，实时预警负面舆情

## 📄 许可

本项目仅供学习和参考。

---

*版本: v1.0 | 更新: 2024*
