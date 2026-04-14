"""
聊天机器人节点
支持自然语言查询，提供统计结果
"""
import os
import json
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from jinja2 import Template
from graphs.state import ChatbotInput, ChatbotOutput

def chatbot_node(
    state: ChatbotInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ChatbotOutput:
    """
    title: 聊天机器人
    desc: 支持自然语言查询，提供准确的统计结果（计数、筛选、平均值、占比等）
    integrations: 大语言模型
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
    
    # 准备数据摘要（由于数据量可能很大，只提供关键统计信息）
    total_reviews = len(state.integrated_database)
    
    # 提取关键统计信息
    mention_stats = {}
    sentiment_stats = {}
    
    for item in state.integrated_database:
        for key, value in item.items():
            if "_是否提及" in key and value == 1:
                tag_name = key.replace("_是否提及", "")
                mention_stats[tag_name] = mention_stats.get(tag_name, 0) + 1
            if "_情感评分" in key and value is not None:
                tag_name = key.replace("_情感评分", "")
                if tag_name not in sentiment_stats:
                    sentiment_stats[tag_name] = []
                sentiment_stats[tag_name].append(value)
    
    # 计算平均评分
    avg_sentiments = {}
    for tag, scores in sentiment_stats.items():
        avg_sentiments[tag] = sum(scores) / len(scores) if scores else 0
    
    data_summary = f"""
    总评论数：{total_reviews}
    
    各标签提及次数：
    {json.dumps(mention_stats, indent=2, ensure_ascii=False)}
    
    各标签平均情感评分：
    {json.dumps(avg_sentiments, indent=2, ensure_ascii=False)}
    
    可查询的标签：{list(mention_stats.keys())}
    
    可查询的维度：颜色、尺码、日期等
    """
    
    # 渲染用户提示词
    user_prompt = up_template.render({
        "user_query": state.user_query,
        "data_summary": data_summary
    })
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM
    try:
        response = llm_client.invoke(
            messages=messages,
            model=cfg.get("model", "doubao-seed-2-0-lite-260215"),
            temperature=cfg.get("temperature", 0.3),
            max_completion_tokens=cfg.get("max_completion_tokens", 500)
        )
        
        answer = response.content
        if isinstance(answer, list):
            answer = " ".join(str(item) for item in answer)
        answer = str(answer).strip()
        
        # 简单判断查询类型
        query_type = "通用查询"
        if "计数" in state.user_query or "多少" in state.user_query:
            query_type = "计数查询"
        elif "平均" in state.user_query:
            query_type = "平均值查询"
        elif "占比" in state.user_query or "比例" in state.user_query:
            query_type = "占比查询"
        elif "最高" in state.user_query or "最低" in state.user_query:
            query_type = "最值查询"
        elif "负面" in state.user_query:
            query_type = "负面筛选查询"
        
    except Exception as e:
        answer = "抱歉，查询失败，请稍后重试。"
        query_type = "错误"
    
    return ChatbotOutput(
        response=answer,
        query_type=query_type
    )
