import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
from graphs.graph import main_graph

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 任务存储（生产环境应使用Redis等）
tasks: Dict[str, Dict[str, Any]] = {}

# 配置上传文件目录
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 最大16MB


def save_uploaded_file(file) -> str:
    """保存上传的文件并返回路径"""
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    return filepath


@app.route('/')
def index():
    """根路径，返回前端页面"""
    return send_from_directory('frontend', 'demo.html')


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    文件上传并开始分析
    """
    try:
        # 检查文件
        if 'review_file' not in request.files or 'tag_scheme_file' not in request.files:
            return jsonify({'error': '请上传评论文件和标签方案文件'}), 400

        review_file = request.files['review_file']
        scheme_file = request.files['tag_scheme_file']

        if review_file.filename == '' or scheme_file.filename == '':
            return jsonify({'error': '文件不能为空'}), 400

        # 保存文件
        review_path = save_uploaded_file(review_file)
        scheme_path = save_uploaded_file(scheme_file)

        # 创建任务ID
        task_id = str(uuid.uuid4())

        # 初始化任务状态
        tasks[task_id] = {
            'status': 'processing',
            'progress': 0,
            'message': '正在初始化...',
            'result': None,
            'error': None,
            'created_at': datetime.now().isoformat()
        }

        # 异步执行工作流（这里使用同步执行，生产环境应使用Celery等）
        try:
            # 更新状态
            tasks[task_id]['progress'] = 20
            tasks[task_id]['message'] = '正在上传文件...'

            # 调用工作流
            result = main_graph.invoke({
                'review_file_path': review_path,
                'tag_scheme_file_path': scheme_path
            }, config={"recursion_limit": 100})

            # 更新任务状态为完成
            tasks[task_id]['status'] = 'completed'
            tasks[task_id]['progress'] = 100
            tasks[task_id]['message'] = '分析完成'
            tasks[task_id]['result'] = {
                'integrated_file_url': result.get('integrated_file_url', ''),
                'reply_file_url': result.get('reply_file_url', ''),
                'chart_urls': result.get('chart_urls', []),
                'ppt_url': result.get('ppt_url', ''),
                'video_script': result.get('video_script', ''),
                'analysis_data': result.get('analysis_data', {})
            }
            tasks[task_id]['completed_at'] = datetime.now().isoformat()

        except Exception as e:
            tasks[task_id]['status'] = 'failed'
            tasks[task_id]['error'] = str(e)
            tasks[task_id]['message'] = f'分析失败: {str(e)}'

        return jsonify({'task_id': task_id, 'status': 'started'}), 200

    except Exception as e:
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500


@app.route('/api/status/<task_id>', methods=['GET'])
def get_status(task_id):
    """
    查询任务状态
    """
    if task_id not in tasks:
        return jsonify({'error': '任务不存在'}), 404

    task = tasks[task_id]
    return jsonify({
        'status': task['status'],
        'progress': task['progress'],
        'message': task['message'],
        'result': task['result'],
        'error': task['error']
    }), 200


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    聊天机器人接口
    """
    try:
        data = request.json
        if not data or 'query' not in data:
            return jsonify({'error': '请提供查询内容'}), 400

        query = data.get('query', '')
        analysis_data = data.get('analysis_data', {})

        # 调用工作流中的聊天机器人
        try:
            result = main_graph.invoke({
                'review_file_path': data.get('review_file_path', ''),
                'tag_scheme_file_path': data.get('tag_scheme_file_path', ''),
                'user_query': query
            }, config={"recursion_limit": 100})

            response = result.get('chatbot_response', '抱歉，我无法理解您的问题。')

            return jsonify({'response': response}), 200

        except Exception as e:
            # 如果工作流调用失败，返回简单回复
            return jsonify({
                'response': f'处理查询时出错: {str(e)}'
            }), 200

    except Exception as e:
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()}), 200


@app.errorhandler(413)
def request_entity_too_large(error):
    """文件过大错误处理"""
    return jsonify({'error': '上传文件过大，最大支持16MB'}), 413


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'error': '请求的资源不存在'}), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({'error': '服务器内部错误'}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("客户评论分析引擎 - API服务")
    print("=" * 60)
    print("服务地址: http://localhost:5000")
    print("前端页面: http://localhost:5000/")
    print("API文档:")
    print("  POST /api/analyze    - 上传文件并分析")
    print("  GET  /api/status/<id> - 查询任务状态")
    print("  POST /api/chat       - 聊天机器人")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)
