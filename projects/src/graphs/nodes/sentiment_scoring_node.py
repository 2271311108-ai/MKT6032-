"""
情感评分节点
对标记为1的评论进行情感评分（-1到1）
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
from graphs.state import SentimentScoringInput, SentimentScoringOutput

def sentiment_scoring_node(
    state: SentimentScoringInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SentimentScoringOutput:
    """
    title: 情感评分
    desc: 对标记为1的评论进行情感评分，范围从-1（极度负面）到1（极度正面）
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
    
    # 初始化结果列表
    sentiment_results = []
    
    # 处理每条匹配结果
    for match_result in state.match_results:
        result_row = {"评论数字号": match_result.get("评论数字号", "")}
        
        # 查找所有标记为1的标签
        for key, value in match_result.items():
            if "_是否提及" in key and value == 1:
                # 提取标签名称
                tag_name = key.replace("_是否提及", "")
                evidence_key = f"{tag_name}_原文依据"
                evidence = match_result.get(evidence_key, "")
                
                # 如果有原文依据，进行情感评分
                if evidence:
                    # 渲染用户提示词
                    user_prompt = up_template.render({
                        "tag_name": tag_name,
                        "review_content": match_result.get("评论内容", ""),
                        "evidence": evidence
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
                            temperature=cfg.get("temperature", 0.2),
                            max_completion_tokens=cfg.get("max_completion_tokens", 1000)
                        )
                        
                        # 解析响应
                        content = response.content
                        if isinstance(content, str):
                            import re
                            json_match = re.search(r'\{[\s\S]*\}', content)
                            if json_match:
                                result_dict = json.loads(json_match.group(0))
                                score = result_dict.get("情感评分", 0)
                                result_row[f"{tag_name}_情感评分"] = score
                            else:
                                result_row[f"{tag_name}_情感评分"] = 0
                    except Exception as e:
                        result_row[f"{tag_name}_情感评分"] = 0
                else:
                    result_row[f"{tag_name}_情感评分"] = 0
            elif "_是否提及" in key and value == 0:
                tag_name = key.replace("_是否提及", "")
                result_row[f"{tag_name}_情感评分"] = 0
        
        sentiment_results.append(result_row)
    
    # 保存情感评分结果到Excel
    xlsx_config = XLSXConfig(header_bg_color="D9E1F2", auto_width=True)
    doc_client = DocumentGenerationClient(xlsx_config=xlsx_config)
    
    file_url = doc_client.create_xlsx_from_list(
        sentiment_results,
        "sentiment_scores",
        "Sheet1"
    )
    
    return SentimentScoringOutput(
        sentiment_results=sentiment_results,
        sentiment_file_url=file_url
    )
