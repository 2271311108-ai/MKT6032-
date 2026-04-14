## 项目概述
- **名称**: 客户评论引擎 (Customer Review Engine)
- **功能**: 自动化客户评论分析与管理平台，支持语义标签匹配、情感评分、报表生成、自动回复和自然语言查询

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| data_cleaning | `nodes/data_cleaning_node.py` | task | 数据清洗：拆分评论用户信息列 | - | - |
| fuzzy_matching | `nodes/fuzzy_matching_node.py` | agent | 语义匹配level3标签，标记提及并提取原文依据 | - | `config/fuzzy_matching_llm_cfg.json` |
| sentiment_scoring | `nodes/sentiment_scoring_node.py` | agent | 对标记为1的评论进行情感评分（-1到1） | - | `config/sentiment_scoring_llm_cfg.json` |
| data_integration | `nodes/data_integration_node.py` | task | 合并清洗后的数据与情感评分结果 | - | - |
| report_engine | `nodes/report_engine_node.py` | task | 生成对比图表（提及率、负面情绪占比） | - | - |
| auto_reply | `nodes/auto_reply_node.py` | agent | 根据情感倾向生成自动回复 | - | `config/auto_reply_llm_cfg.json` |
| management_report | `nodes/management_report_node.py` | agent | 生成PPT报告和视频脚本（含SWOT分析） | - | `config/management_report_llm_cfg.json` |
| chatbot | `nodes/chatbot_node.py` | agent | 支持自然语言查询，提供统计结果 | - | `config/chatbot_llm_cfg.json` |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
无子图（本工作流为线性流程 + 并行分支）

## 工作流架构
```
输入文件（客户评论.xlsx + 标签scheme.xlsx）
    ↓
[data_cleaning] → 数据清洗
    ↓
[fuzzy_matching] → 语义匹配（LLM）
    ↓
[sentiment_scoring] → 情感评分（LLM）
    ↓
[data_integration] → 数据集成
    ↓
并行分支：
├─ [report_engine] → 生成图表
├─ [auto_reply] → 生成自动回复（LLM）
├─ [management_report] → 生成PPT和视频脚本（LLM）
└─ [chatbot] → 自然语言查询（LLM）
    ↓
输出：Excel文件、图表URL、PPT、视频脚本、查询结果
```

## 技能使用
- 节点 `fuzzy_matching` 使用技能 `大语言模型` - 进行语义模糊匹配
- 节点 `sentiment_scoring` 使用技能 `大语言模型` - 进行情感评分
- 节点 `auto_reply` 使用技能 `大语言模型` - 生成自动回复
- 节点 `management_report` 使用技能 `大语言模型` - 生成视频脚本
- 节点 `management_report` 使用技能 `PPT Generation` - 生成PPT报告
- 节点 `chatbot` 使用技能 `大语言模型` - 支持自然语言查询
- 节点 `data_cleaning`、`data_integration` 使用 `pandas` - 数据处理
- 节点 `report_engine` 使用 `matplotlib` - 图表生成
- 所有文件生成节点使用 `Document Generation` - Excel/PDF生成

## 输入参数
- `review_file_path`: 客户评论Excel文件路径
- `tag_scheme_file_path`: 标签scheme Excel文件路径
- `user_query`: 可选，用户查询问题（用于聊天机器人）

## 输出结果
- `integrated_file_url`: 集成数据库文件URL
- `reply_file_url`: 自动回复文件URL
- `chart_urls`: 图表URL列表
- `ppt_url`: PPT文件URL
- `video_script`: 视频脚本内容
- `chatbot_response`: 聊天机器人响应

## 测试数据
测试数据文件位于 `assets/` 目录：
- `test_reviews.xlsx` - 测试用客户评论数据
- `test_tag_scheme.xlsx` - 测试用标签scheme数据

## 前端界面

### 前端文件
- `frontend/index.html` - 主页面（包含HTML结构和JavaScript逻辑，前后端联调版本）
- `frontend/demo.html` - 演示页面（模拟数据版本，可直接打开查看效果）

### 前端功能
- **文件上传**：支持拖拽和点击上传Excel文件，通过API上传到后端
- **进度展示**：实时从后端API获取分析进度和当前步骤
- **数据可视化**：展示真实数据分析结果的图表
- **报告下载**：从对象存储下载真实的分析报告文件
- **智能助手**：调用后端聊天机器人API，支持自然语言查询
- **错误处理**：友好的错误提示和处理机制

### 启动前端
**方式1：通过API服务访问（推荐）**
```bash
# 启动API服务
cd /workspace/projects
PYTHONPATH=/workspace/projects/src:/workspace/projects python src/api_server.py

# 在浏览器访问
http://localhost:5000/
```

**方式2：查看演示页面（无需后端）**
```bash
# 直接在浏览器中打开
frontend/demo.html
```

**方式3：独立启动前端服务**
```bash
cd frontend
python3 -m http.server 8000
```
访问地址：http://localhost:8000/index.html（需要后端API服务支持）

### 前端技术栈
- HTML5 + Tailwind CSS（样式）
- JavaScript（交互逻辑）
- Chart.js（图表展示）
- 单页应用（SPA）架构

## 使用说明
### 后端使用
1. 准备输入文件：客户评论.xlsx 和 新标签scheme.xlsx
2. 运行工作流，传入文件路径
3. 获取输出结果：Excel文件、图表、PPT、视频脚本、查询结果

### 完整使用流程（推荐）
1. 启动后端API服务：
   ```bash
   cd /workspace/projects
   PYTHONPATH=/workspace/projects/src:/workspace/projects python src/api_server.py
   ```
2. 在浏览器打开：http://localhost:5000/
3. 上传客户评论文件和标签scheme文件（测试数据位于 `assets/` 目录）
4. 点击"开始分析"按钮
5. 查看实时分析进度
6. 分析完成后，查看数据统计和图表
7. 下载所需报告（集成数据库、自动回复、PPT报告、视频脚本）
8. 使用聊天机器人查询数据
9. 使用快捷问题快速获取常见统计数据

### 聊天机器人支持的查询类型
- 计数：提及某标签的评论数
- 筛选：多条件筛选（如"购买黑色裤子且负面评价做工质量的评论数"）
- 平均值：各分组的平均情感评分
- 占比：负面评论占比
- 最值：最高/最低评分
- 分组：按维度分组的统计
- 复杂组合：上述类型的组合

## 前后端联调

### 后端API服务
- **服务文件**: `src/api_server.py` (Flask应用)
- **服务地址**: http://localhost:5000
- **主要接口**:
  - `GET /` - 前端页面入口
  - `POST /api/analyze` - 上传文件并开始分析
  - `GET /api/status/<task_id>` - 查询任务进度
  - `POST /api/chat` - 聊天机器人接口
  - `GET /api/health` - 健康检查

### 启动API服务
```bash
# 方式1：直接运行
cd /workspace/projects
PYTHONPATH=/workspace/projects/src:/workspace/projects python src/api_server.py

# 方式2：后台运行
cd /workspace/projects
PYTHONPATH=/workspace/projects/src:/workspace/projects python src/api_server.py > /tmp/api_server.log 2>&1 &

# 停止服务
lsof -ti:5000 | xargs kill -9
```

### 访问前端页面
```bash
# 启动API服务后，直接在浏览器访问
http://localhost:5000/
```

### 联调流程
1. 启动后端API服务
2. 在浏览器打开前端页面
3. 上传测试数据文件（位于 `assets/` 目录）
4. 点击"开始分析"，查看实时进度
5. 分析完成后，查看数据统计和图表
6. 下载各类报告
7. 使用聊天机器人进行数据查询

### 技术实现
- **后端**: Flask框架，提供RESTful API
- **前端**: 原生JavaScript，使用fetch API调用接口
- **通信**: HTTP/HTTPS，支持跨域（CORS）
- **文件上传**: multipart/form-data格式
- **进度查询**: 轮询机制，每秒查询一次任务状态
- **结果返回**: JSON格式，包含文件URL和分析数据
