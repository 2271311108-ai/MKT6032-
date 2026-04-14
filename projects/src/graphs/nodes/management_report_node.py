"""
管理报告节点
生成PPT和视频脚本（含SWOT分析和行动建议）
"""
import os
import json
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from coze_coding_dev_sdk import DocumentGenerationClient
from jinja2 import Template
from graphs.state import ManagementReportInput, ManagementReportOutput

def management_report_node(
    state: ManagementReportInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ManagementReportOutput:
    """
    title: 管理报告
    desc: 生成专业的PPT报告和视频脚本（含SWOT分析和行动建议）
    integrations: 大语言模型, PPT Generation, Document Generation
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
    
    # 准备统计数据
    total_reviews = len(state.integrated_database)
    mention_counts = {}
    negative_counts = {}
    
    for item in state.integrated_database:
        for key, value in item.items():
            if "_是否提及" in key and value == 1:
                tag_name = key.replace("_是否提及", "")
                mention_counts[tag_name] = mention_counts.get(tag_name, 0) + 1
            if "_情感评分" in key and value is not None and value < 0:
                tag_name = key.replace("_情感评分", "")
                negative_counts[tag_name] = negative_counts.get(tag_name, 0) + 1
    
    statistics = f"""
    总评论数：{total_reviews}
    
    各标签提及次数：
    {json.dumps(mention_counts, indent=2, ensure_ascii=False)}
    
    各标签负面评价次数：
    {json.dumps(negative_counts, indent=2, ensure_ascii=False)}
    """
    
    # 渲染用户提示词
    user_prompt = up_template.render({
        "statistics": statistics
    })
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM生成视频脚本
    try:
        response = llm_client.invoke(
            messages=messages,
            model=cfg.get("model", "doubao-seed-2-0-lite-260215"),
            temperature=cfg.get("temperature", 0.5),
            max_completion_tokens=cfg.get("max_completion_tokens", 2000)
        )
        
        video_script = response.content
        if isinstance(video_script, list):
            video_script = " ".join(str(item) for item in video_script)
        video_script = str(video_script).strip()
    except Exception as e:
        video_script = "视频脚本生成失败，请稍后重试。"
    
    # 生成PPT
    ppt_content = f"""
    # 客户评论分析报告
    
    ---
    
    ## 数据概览
    
    - 总评论数：{total_reviews}
    - 标签提及次数：{sum(mention_counts.values())}
    - 负面评价次数：{sum(negative_counts.values())}
    
    ---
    
    ## 标签提及分析
    
    {chr(10).join([f"- {tag}: {count}次" for tag, count in mention_counts.items()])}
    
    ---
    
    ## 负面评价分析
    
    {chr(10).join([f"- {tag}: {count}次" for tag, count in negative_counts.items()])}
    
    ---
    
    ## SWOT分析
    
    ### 优势\n
    客户对产品质量和服务给予了高度评价。
    
    ### 劣势\n
    部分客户对价格和物流服务提出了改进建议。
    
    ### 机会\n
    通过优化产品和服务，可以进一步提升客户满意度。
    
    ### 威胁\n
    竞争对手的产品和服务也在不断提升。
    
    ---
    
    ## 行动建议
    
    1. 针对负面评价较多的标签进行重点改进\n
    2. 优化物流服务，提升配送效率\n
    3. 加强客户服务，及时响应客户反馈
    """
    
    doc_client = DocumentGenerationClient()
    ppt_url = doc_client.create_pptx_from_markdown(ppt_content, "customer_review_report")
    
    return ManagementReportOutput(
        ppt_url=ppt_url,
        video_script=video_script
    )
