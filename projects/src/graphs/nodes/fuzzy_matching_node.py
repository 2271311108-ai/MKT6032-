"""
模糊匹配节点
使用LLM进行语义匹配，识别评论中提及的level3标签
"""
import os
import json
import pandas as pd
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from coze_coding_dev_sdk import DocumentGenerationClient, XLSXConfig
from jinja2 import Template
from graphs.state import FuzzyMatchingInput, FuzzyMatchingOutput

def fuzzy_matching_node(
    state: FuzzyMatchingInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FuzzyMatchingOutput:
    """
    title: 模糊匹配
    desc: 使用LLM进行语义匹配，识别评论中提及的level3标签，提取原文依据
    integrations: 大语言模型, Document Generation
    """
    ctx = runtime.context
    
    # 读取标签scheme文件
    tag_df = pd.read_excel(state.tag_scheme_file_path)
    tag_list = tag_df['level3'].tolist() if 'level3' in tag_df.columns else []
    
    # 读取LLM配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r') as fd:
        llm_config = json.load(fd)
    
    cfg = llm_config.get("config", {})
    sp = llm_config.get("sp", "")
    up_template = Template(llm_config.get("up", ""))
    
    # 初始化LLM客户端
    llm_client = LLMClient()
    
    # 初始化结果列表
    match_results = []
    
    # 处理每条评论
    for review in state.cleaned_data:
        review_content = review.get("评论内容", "")
        
        # 渲染用户提示词
        user_prompt = up_template.render({
            "review_content": review_content,
            "tag_list": tag_list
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
                max_completion_tokens=cfg.get("max_completion_tokens", 2000)
            )
            
            # 解析响应
            content = response.content
            if isinstance(content, str):
                # 提取JSON
                try:
                    import re
                    json_match = re.search(r'\{[\s\S]*\}', content)
                    if json_match:
                        result_dict = json.loads(json_match.group(0))
                        tag_matches = result_dict.get("标签匹配结果", [])
                        
                        # 构建匹配结果
                        result_row = {"评论数字号": review.get("评论数字号", "")}
                        for tag_match in tag_matches:
                            tag_name = tag_match.get("标签名称", "")
                            is_mentioned = tag_match.get("是否提及", 0)
                            evidence = tag_match.get("原文依据", "")
                            
                            result_row[f"{tag_name}_是否提及"] = is_mentioned
                            result_row[f"{tag_name}_原文依据"] = evidence
                        
                        match_results.append(result_row)
                except Exception as e:
                    # 解析失败，创建默认结果
                    result_row = {"评论数字号": review.get("评论数字号", "")}
                    for tag in tag_list:
                        result_row[f"{tag}_是否提及"] = 0
                        result_row[f"{tag}_原文依据"] = ""
                    match_results.append(result_row)
        except Exception as e:
            # LLM调用失败，创建默认结果
            result_row = {"评论数字号": review.get("评论数字号", "")}
            for tag in tag_list:
                result_row[f"{tag}_是否提及"] = 0
                result_row[f"{tag}_原文依据"] = ""
            match_results.append(result_row)
    
    # 保存匹配结果到Excel
    xlsx_config = XLSXConfig(header_bg_color="D9E1F2", auto_width=True)
    doc_client = DocumentGenerationClient(xlsx_config=xlsx_config)
    
    file_url = doc_client.create_xlsx_from_list(
        match_results,
        "fuzzy_matching_results",
        "Sheet1"
    )
    
    return FuzzyMatchingOutput(
        match_results=match_results,
        match_file_url=file_url
    )
