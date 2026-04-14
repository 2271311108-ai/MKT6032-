"""
自动回复节点
根据评论的情感倾向生成自动回复
"""
import os
import json
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from coze_coding_dev_sdk import DocumentGenerationClient, XLSXConfig
from jinja2 import Template
from graphs.state import AutoReplyInput, AutoReplyOutput

def auto_reply_node(
    state: AutoReplyInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AutoReplyOutput:
    """
    title: 自动回复
    desc: 根据评论的情感倾向生成个性化、专业的自动回复
    integrations: 大语言模型, Document Generation
    """
    ctx = runtime.context
    
    # 读取LLM配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r') as fd:
        llm_config = json.load(fd)
    
    cfg = llm_config.get("config", {})
    sp = llm_config.get("sp", "")
    up_template = Template(llm_config.get("up", ""))
    
    # 初始化LLM客户端
    llm_client = LLMClient()
    
    # 初始化回复列表
    auto_replies = []
    
    # 处理每条评论
    for item in state.integrated_database:
        review_id = item.get("评论数字号", "")
        review_content = item.get("评论内容", "")
        
        # 计算平均情感评分
        sentiment_scores = []
        for key, value in item.items():
            if "_情感评分" in key and value is not None:
                sentiment_scores.append(value)
        
        avg_score = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0
        
        # 渲染用户提示词
        user_prompt = up_template.render({
            "review_content": review_content,
            "sentiment_score": avg_score
        })
        
        # 构建消息
        messages = [
            SystemMessage(content=sp),
            HumanMessage(content=user_prompt)
        ]
        
        # 调用LLM生成回复
        try:
            response = llm_client.invoke(
                messages=messages,
                model=cfg.get("model", "doubao-seed-2-0-lite-260215"),
                temperature=cfg.get("temperature", 0.7),
                max_completion_tokens=cfg.get("max_completion_tokens", 300)
            )
            
            reply_text = response.content
            if isinstance(reply_text, list):
                reply_text = " ".join(str(item) for item in reply_text)
            reply_text = str(reply_text).strip()
        except Exception as e:
            reply_text = "感谢您的反馈，我们会认真对待您的意见。"
        
        auto_replies.append({
            "评论数字号": review_id,
            "评论内容": review_content,
            "情感评分": avg_score,
            "自动回复": reply_text
        })
    
    # 保存回复列表到Excel
    xlsx_config = XLSXConfig(header_bg_color="D9E1F2", auto_width=True)
    doc_client = DocumentGenerationClient(xlsx_config=xlsx_config)
    
    file_url = doc_client.create_xlsx_from_list(
        auto_replies,
        "auto_replies",
        "Sheet1"
    )
    
    return AutoReplyOutput(
        auto_replies=auto_replies,
        reply_file_url=file_url
    )
