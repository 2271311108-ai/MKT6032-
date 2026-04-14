# 客户评论分析引擎 - 前端使用说明

## 概述

这是一个为"客户评论分析引擎"后端设计的简洁、实用的前端界面。采用单页应用（SPA）架构，无需安装，直接在浏览器中打开即可使用。

## 功能特性

### 1. 文件上传
- **拖拽上传**：支持拖拽文件到上传区域
- **点击上传**：点击上传区域选择文件
- **文件类型**：支持 Excel 格式（.xlsx, .xls）
- **双文件上传**：需要同时上传客户评论文件和标签scheme文件

### 2. 实时进度展示
- 进度条显示分析进度
- 当前步骤提示
- 百分比进度显示
- 实时状态更新

### 3. 数据可视化
- **数据概览卡片**：
  - 总评论数
  - 标签提及次数
  - 负面评价次数
  - 负面率

- **交互式图表**：
  - 标签提及次数柱状图
  - 负面评价分布饼图

### 4. 报告下载
- 集成数据库（Excel）
- 自动回复文件（Excel）
- PPT报告
- 视频脚本（Markdown格式）

### 5. 智能聊天机器人
- 自然语言查询
- 快捷问题按钮
- 多轮对话支持
- 实时响应

## 使用方法

### 1. 打开页面
直接在浏览器中打开 `index.html` 文件即可。

### 2. 上传文件
1. 点击第一个上传区域，选择客户评论Excel文件
2. 点击第二个上传区域，选择标签scheme Excel文件
3. 等待"开始分析"按钮变为可用状态

### 3. 开始分析
1. 点击"开始分析"按钮
2. 观察进度条和当前步骤
3. 等待分析完成

### 4. 查看结果
分析完成后，页面会自动显示：
- 数据概览卡片
- 可视化图表
- 下载按钮

### 5. 下载报告
点击对应的下载按钮获取所需的报告文件。

### 6. 使用聊天机器人
1. 在右侧聊天区域输入您的问题
2. 或点击快捷问题按钮
3. 等待AI回复

## 技术栈

- **HTML5**：页面结构
- **Tailwind CSS**：样式框架（CDN引入）
- **JavaScript (ES6+)**：交互逻辑
- **Chart.js**：图表库（CDN引入）

## 文件结构

```
frontend/
├── index.html          # 主页面
└── app.js             # 前端逻辑
```

## 后端对接说明

当前前端使用模拟数据演示功能。对接真实后端时，需要修改以下部分：

### 1. 文件上传API
```javascript
// app.js 中的 startAnalysis 函数
async function startAnalysis() {
    const formData = new FormData();
    formData.append('review_file', reviewFile);
    formData.append('tag_scheme_file', schemeFile);
    
    const response = await fetch('/api/analyze', {
        method: 'POST',
        body: formData
    });
    
    const results = await response.json();
    // 处理结果
}
```

### 2. 聊天机器人API
```javascript
// app.js 中的 sendChatMessage 函数
async function sendChatMessage() {
    const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            query: message,
            database_id: analysisResults.database_id
        })
    });
    
    const result = await response.json();
    // 显示回复
}
```

### 3. 下载文件API
```javascript
// 直接使用文件URL下载
window.location.href = `/api/download/${fileId}`;
```

## 浏览器兼容性

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+

## 响应式设计

前端采用响应式设计，支持：
- 桌面端（1920x1080及更高）
- 笔记本（1366x768）
- 平板（768x1024）
- 部分移动端功能

## 优化建议

### 1. 性能优化
- 使用 CDN 加速静态资源
- 图片懒加载
- 代码分割和按需加载

### 2. 用户体验优化
- 添加加载动画
- 优化错误提示
- 添加键盘快捷键
- 支持多文件批量上传

### 3. 功能扩展
- 支持更多文件格式
- 添加历史记录功能
- 支持数据导出为多种格式
- 添加实时协作功能

## 故障排除

### 问题1：无法上传文件
- 检查文件格式是否正确
- 检查文件大小是否超过限制
- 尝试使用其他浏览器

### 问题2：图表不显示
- 确保网络连接正常
- 检查Chart.js CDN是否可访问
- 清除浏览器缓存后重试

### 问题3：聊天机器人无响应
- 检查是否已上传文件并完成分析
- 尝试重新发送问题
- 刷新页面重试

## 联系支持

如有问题或建议，请联系开发团队。

---

**注意**：当前版本为前端原型，需要与后端API对接后才能完整使用。