# 前后端对接指南

## 概述

本文档说明如何将前端界面与后端工作流对接。

## 后端API设计

### 1. 文件上传与分析API

**端点**: `POST /api/analyze`

**请求**:
```javascript
const formData = new FormData();
formData.append('review_file', reviewFile);  // File对象
formData.append('tag_scheme_file', schemeFile);  // File对象

const response = await fetch('/api/analyze', {
    method: 'POST',
    body: formData
});
```

**响应**:
```json
{
    "success": true,
    "run_id": "7e4b296f-8060-40e6-b36a-64518058d617",
    "results": {
        "integrated_file_url": "https://...",
        "reply_file_url": "https://...",
        "chart_urls": ["https://...", "https://..."],
        "ppt_url": "https://...",
        "video_script": "## 开场\n...",
        "chatbot_response": "提及做工质量的评论数为23条",
        "statistics": {
            "total_reviews": 396,
            "total_mentions": 1245,
            "total_negative": 89,
            "negative_rate": 7.15
        },
        "charts_data": {
            "mentions": {
                "labels": ["价格合理性", "做工质量", "舒适度", "外观设计", "尺码合适度"],
                "data": [245, 198, 187, 165, 142]
            },
            "negatives": {
                "labels": ["价格合理性", "尺码合适度", "做工质量", "舒适度", "外观设计"],
                "data": [32, 28, 15, 9, 5]
            }
        }
    },
    "error": null
}
```

**进度轮询（可选）**:
```javascript
// 轮询分析进度
async function checkProgress(runId) {
    const response = await fetch(`/api/progress/${runId}`);
    const data = await response.json();
    
    return {
        progress: data.progress,  // 0-100
        current_step: data.current_step,
        status: data.status  // 'running', 'completed', 'failed'
    };
}
```

### 2. 聊天机器人API

**端点**: `POST /api/chat`

**请求**:
```javascript
const response = await fetch('/api/chat', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        query: "提及做工质量的评论数？",
        database_id: "integrated_database_id",  // 可选，用于指定数据源
        run_id: "7e4b296f-8060-40e6-b36a-64518058d617"  // 可选
    })
});
```

**响应**:
```json
{
    "success": true,
    "response": "提及做工质量的评论数为23条",
    "query_type": "计数查询",
    "data": {
        "count": 23
    },
    "error": null
}
```

### 3. 文件下载API

**端点**: `GET /api/download/{file_id}`

**请求**:
```javascript
// 直接下载文件
window.location.href = `/api/download/${fileId}`;

// 或使用Blob下载
const response = await fetch(`/api/download/${fileId}`);
const blob = await response.blob();
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'filename.xlsx';
a.click();
```

### 4. 查询历史记录API（可选）

**端点**: `GET /api/history`

**响应**:
```json
{
    "success": true,
    "analyses": [
        {
            "run_id": "7e4b296f-8060-40e6-b36a-64518058d617",
            "timestamp": "2025-01-15T10:30:00Z",
            "file_names": ["reviews_2025.xlsx", "scheme.xlsx"],
            "statistics": {
                "total_reviews": 396,
                "total_mentions": 1245
            }
        }
    ]
}
```

## 前端修改指南

### 1. 修改 `app.js` 中的 `startAnalysis` 函数

```javascript
async function startAnalysis() {
    if (!reviewFile || !schemeFile) {
        alert('请先上传两个文件');
        return;
    }

    startAnalysisBtn.disabled = true;
    progressSection.classList.remove('hidden');
    status.textContent = '分析中...';
    status.classList.add('text-yellow-600');

    try {
        // 构建FormData
        const formData = new FormData();
        formData.append('review_file', reviewFile);
        formData.append('tag_scheme_file', schemeFile);

        // 调用后端API
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!data.success) {
            throw new Error(data.error || '分析失败');
        }

        // 保存结果
        analysisResults = data.results;
        globalRunId = data.run_id;

        // 显示结果
        showResults(data.results);

        status.textContent = '完成';
        status.classList.remove('text-yellow-600');
        status.classList.add('text-green-600');

    } catch (error) {
        console.error('分析失败:', error);
        alert('分析失败: ' + error.message);
        status.textContent = '失败';
        status.classList.remove('text-yellow-600');
        status.classList.add('text-red-600');
    } finally {
        startAnalysisBtn.disabled = false;
    }
}
```

### 2. 修改 `sendChatMessage` 函数

```javascript
async function sendChatMessage() {
    const message = chatInput.value.trim();
    if (!message) return;

    // 添加用户消息
    addChatMessage(message, 'user');
    chatInput.value = '';

    try {
        // 调用后端API
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: message,
                run_id: globalRunId  // 使用当前分析的run_id
            })
        });

        const data = await response.json();

        if (!data.success) {
            throw new Error(data.error || '查询失败');
        }

        // 显示AI回复
        addChatMessage(data.response, 'bot');

    } catch (error) {
        console.error('查询失败:', error);
        addChatMessage('抱歉，查询失败，请稍后重试。', 'bot');
    }
}
```

### 3. 修改下载按钮

```javascript
function setupDownloadButtons() {
    // 集成数据库
    document.getElementById('downloadIntegratedBtn').addEventListener('click', () => {
        if (analysisResults?.integrated_file_url) {
            window.location.href = analysisResults.integrated_file_url;
        }
    });

    // 自动回复
    document.getElementById('downloadReplyBtn').addEventListener('click', () => {
        if (analysisResults?.reply_file_url) {
            window.location.href = analysisResults.reply_file_url;
        }
    });

    // PPT报告
    document.getElementById('downloadPptBtn').addEventListener('click', () => {
        if (analysisResults?.ppt_url) {
            window.location.href = analysisResults.ppt_url;
        }
    });

    // 视频脚本
    document.getElementById('downloadScriptBtn').addEventListener('click', () => {
        if (analysisResults?.video_script) {
            showVideoScript(analysisResults.video_script);
        }
    });
}
```

## 后端实现示例

### FastAPI 实现

```python
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
import uvicorn
from io import BytesIO

app = FastAPI()

@app.post("/api/analyze")
async def analyze_reviews(
    review_file: UploadFile = File(...),
    tag_scheme_file: UploadFile = File(...)
):
    try:
        # 调用工作流
        result = main_graph.invoke({
            "review_file_path": review_file.file,
            "tag_scheme_file_path": tag_scheme_file.file
        })
        
        return {
            "success": True,
            "run_id": result.get("run_id"),
            "results": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat_with_bot(query: str, run_id: str = None):
    try:
        # 调用聊天机器人
        result = main_graph.invoke({
            "user_query": query
        })
        
        return {
            "success": True,
            "response": result["chatbot_response"],
            "query_type": "计数查询"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Flask 实现

```python
from flask import Flask, request, jsonify, send_file
import io

app = Flask(__name__)

@app.route('/api/analyze', methods=['POST'])
def analyze_reviews():
    review_file = request.files['review_file']
    tag_scheme_file = request.files['tag_scheme_file']
    
    # 调用工作流
    result = main_graph.invoke({
        "review_file_path": review_file,
        "tag_scheme_file_path": tag_scheme_file
    })
    
    return jsonify({
        "success": True,
        "run_id": "xxx",
        "results": result
    })

@app.route('/api/chat', methods=['POST'])
def chat_with_bot():
    data = request.json
    query = data.get('query', '')
    
    # 调用聊天机器人
    result = main_graph.invoke({
        "user_query": query
    })
    
    return jsonify({
        "success": True,
        "response": result["chatbot_response"]
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
```

## 部署说明

### 开发环境

1. **启动后端**:
```bash
# 使用FastAPI
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 使用Flask
python app.py
```

2. **启动前端**:
```bash
cd frontend
python3 -m http.server 8001
```

3. **访问**: http://localhost:8001

### 生产环境

建议使用 Nginx 作为反向代理：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/frontend;
        try_files $uri $uri/ /index.html;
    }

    # 后端API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 测试

### 使用 curl 测试后端API

```bash
# 测试分析API
curl -X POST http://localhost:8000/api/analyze \
  -F "review_file=@/path/to/reviews.xlsx" \
  -F "tag_scheme_file=@/path/to/scheme.xlsx"

# 测试聊天API
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "提及做工质量的评论数？"}'
```

## 故障排除

### 常见问题

1. **CORS错误**: 在后端添加CORS支持
2. **文件大小限制**: 调整服务器配置
3. **超时问题**: 增加请求超时时间
4. **内存不足**: 使用流式处理大文件

### 日志

建议在前后端都添加详细的日志记录：

```javascript
// 前端日志
console.log('[Frontend] Starting analysis...');
console.error('[Frontend] Error:', error);

// 后端日志
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("Analysis started")
```

## 后续优化

1. **WebSocket**: 实现实时进度更新
2. **缓存**: 使用Redis缓存分析结果
3. **队列**: 使用Celery处理异步任务
4. **认证**: 添加用户认证和权限管理
5. **监控**: 添加性能监控和告警