---
title: 服装评论分析AI引擎
emoji: 👗
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.28.0
app_file: web_app.py
pinned: false
license: mit
---

# 服装评论分析AI引擎

一个基于AI的服装产品评论分析系统，将海量非结构化评论转化为可决策的数据资产。

## 核心功能

- 🔍 **细粒度属性分析**：识别10大核心属性（材质、版型、尺码、做工、舒适度、颜色还原度、性价比、设计感、耐用性、物流体验）
- 📊 **情感评分**：为每个属性输出[-1, +1]的情感分值
- 🎯 **关键词溯源**：每个评分都能追溯到原文关键词
- 👥 **用户标签**：自动识别性别、新老客、行为标签
- 📈 **可视化报告**：雷达图、饼图、词云图、人群分析
- 📤 **一键导出**：Excel、JSON、CSV格式

## 使用方法

1. 上传评论文件（Excel/CSV/TXT）或直接粘贴文本
2. 点击"开始分析"
3. 查看分析结果、可视化图表和洞察报告
4. 下载结构化数据

## 技术栈

- **前端框架**：Streamlit
- **数据处理**：Pandas, NumPy
- **可视化**：Plotly
- **NLP分析**：自定义规则引擎 + 大模型

## 部署说明

本应用已适配 Hugging Face Spaces，通过 GitHub 仓库自动部署。

### 防止休眠

Hugging Face 免费套餐在48小时无访问后会自动休眠。建议使用 [UptimeRobot](https://uptimerobot.com/) 设置定时监控，每30分钟访问一次即可保持活跃。

## 许可证

MIT License
