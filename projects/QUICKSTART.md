# 客户评论分析引擎 - 快速启动指南

## 项目简介
客户评论分析引擎是一个全栈应用，可以自动分析客户评论，提取关键信息，生成情感评分，并支持自然语言查询。

## 快速启动

### 1. 启动API服务（后端）

```bash
cd /workspace/projects
PYTHONPATH=/workspace/projects/src:/workspace/projects python src/api_server.py
```

服务将启动在：http://localhost:5000

### 2. 访问前端页面

在浏览器中打开：http://localhost:5000/

### 3. 上传测试数据

测试数据位于 `assets/` 目录：
- `test_reviews.xlsx` - 客户评论数据
- `test_tag_scheme.xlsx` - 标签方案数据

### 4. 开始分析

1. 点击上传区域，选择两个测试文件
2. 点击"开始分析"按钮
3. 等待分析完成（约1-2分钟）
4. 查看分析结果和图表
5. 下载各类报告
6. 使用聊天机器人查询数据

## API接口

### 健康检查
```bash
curl http://localhost:5000/api/health
```

### 分析接口
```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "review_file=@assets/test_reviews.xlsx" \
  -F "tag_scheme_file=@assets/test_tag_scheme.xlsx"
```

### 查询状态
```bash
curl http://localhost:5000/api/status/<task_id>
```

### 聊天机器人
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "提及做工质量的评论数？"}'
```

## 技术栈

- **后端**: Python + Flask + LangGraph
- **前端**: HTML5 + CSS3 + JavaScript
- **数据处理**: pandas, matplotlib
- **AI能力**: 大语言模型（语义匹配、情感评分、聊天机器人）
- **文档生成**: Document Generation, PPT Generation

## 项目结构

```
├── src/
│   ├── api_server.py          # API服务
│   ├── graphs/                # 工作流定义
│   │   ├── graph.py           # 主图
│   │   ├── state.py           # 状态定义
│   │   └── nodes/             # 节点实现
│   └── utils/                 # 工具函数
├── config/                    # LLM配置文件
├── assets/                    # 测试数据
├── frontend/                  # 前端文件
│   ├── index.html             # 主页面（联调版本）
│   └── demo.html              # 演示页面（模拟数据）
└── AGENTS.md                  # 项目文档
```

## 常见问题

### Q: 端口5000被占用怎么办？
```bash
# 查看占用端口的进程
lsof -i:5000

# 杀掉进程
lsof -ti:5000 | xargs kill -9

# 或者修改端口
# 编辑 src/api_server.py，修改最后一行
app.run(host='0.0.0.0', port=5001, debug=True)
```

### Q: 如何停止服务？
在终端按 `Ctrl+C`，或运行：
```bash
lsof -ti:5000 | xargs kill -9
```

### Q: 前端页面无法访问？
1. 检查API服务是否启动
2. 检查防火墙设置
3. 确认浏览器地址正确

### Q: 上传文件失败？
1. 检查文件格式（必须是.xlsx或.xls）
2. 检查文件大小（最大16MB）
3. 确认文件数据格式正确

## 开发说明

### 添加新的分析节点
1. 在 `src/graphs/nodes/` 创建节点文件
2. 在 `src/graphs/state.py` 定义状态
3. 在 `src/graphs/graph.py` 编排节点
4. 更新 `AGENTS.md`

### 修改前端界面
编辑 `frontend/index.html` 文件

### 添加新的API接口
在 `src/api_server.py` 中添加路由函数

## 支持

如有问题，请查看 `AGENTS.md` 获取详细文档。
