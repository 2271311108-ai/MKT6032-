"""
数据集成节点
合并清洗后的数据与情感评分结果，生成完整的集成数据库
"""
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient, XLSXConfig
from graphs.state import DataIntegrationInput, DataIntegrationOutput

def data_integration_node(
    state: DataIntegrationInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DataIntegrationOutput:
    """
    title: 数据集成
    desc: 合并清洗后的评论数据与情感评分结果，生成完整的集成数据库
    integrations: Document Generation
    """
    ctx = runtime.context
    
    # 创建集成数据库
    integrated_database = []
    
    # 创建映射字典，便于按评论数字号查找
    sentiment_map = {item.get("评论数字号", ""): item for item in state.sentiment_results}
    
    # 合并数据
    for cleaned_item in state.cleaned_data:
        review_id = cleaned_item.get("评论数字号", "")
        
        # 复制清洗后的数据
        integrated_item = cleaned_item.copy()
        
        # 查找对应的情感评分
        sentiment_item = sentiment_map.get(review_id, {})
        
        # 合并情感评分字段
        for key, value in sentiment_item.items():
            if key != "评论数字号":
                integrated_item[key] = value
        
        integrated_database.append(integrated_item)
    
    # 保存集成数据库到Excel
    xlsx_config = XLSXConfig(header_bg_color="D9E1F2", auto_width=True)
    doc_client = DocumentGenerationClient(xlsx_config=xlsx_config)
    
    file_url = doc_client.create_xlsx_from_list(
        integrated_database,
        "integrated_database",
        "Sheet1"
    )
    
    return DataIntegrationOutput(
        integrated_database=integrated_database,
        integrated_file_url=file_url
    )
