"""
数据清洗节点
拆分"评论用户信息"列，提取日期、身材、颜色、尺码等信息
"""
import os
import re
import pandas as pd
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient, XLSXConfig
from graphs.state import DataCleaningInput, DataCleaningOutput

def data_cleaning_node(
    state: DataCleaningInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DataCleaningOutput:
    """
    title: 数据清洗
    desc: 拆分评论用户信息列，提取日期、身材、颜色、尺码等结构化数据
    integrations: pandas, Document Generation
    """
    ctx = runtime.context
    
    # 读取Excel文件
    df = pd.read_excel(state.review_file_path)
    
    # 初始化清洗后的数据列表
    cleaned_data = []
    
    # 遍历每一行数据
    for idx, row in df.iterrows():
        cleaned_row = {}
        
        # 复制原始数据
        for col in df.columns:
            if col != "评论用户信息":
                cleaned_row[col] = row[col]
        
        # 解析"评论用户信息"列
        user_info = str(row.get("评论用户信息", ""))
        
        # 提取日期（格式：2025-01-15）
        date_match = re.search(r'\d{4}-\d{2}-\d{2}', user_info)
        cleaned_row["日期"] = date_match.group(0) if date_match else ""
        
        # 提取身材信息
        body_match = re.search(r'身材[:：]\s*([^,\s]+)', user_info)
        cleaned_row["身材"] = body_match.group(1) if body_match else ""
        
        # 提取身高
        height_match = re.search(r'身高[:：]\s*(\d+)\s*cm', user_info)
        cleaned_row["身高_cm"] = int(height_match.group(1)) if height_match else None
        
        # 提取体重
        weight_match = re.search(r'体重[:：]\s*(\d+)\s*kg', user_info)
        cleaned_row["体重_kg"] = int(weight_match.group(1)) if weight_match else None
        
        # 提取颜色
        color_match = re.search(r'颜色[:：]\s*([^,\s]+)', user_info)
        cleaned_row["颜色"] = color_match.group(1) if color_match else ""
        
        # 提取尺码
        size_match = re.search(r'尺码[:：]\s*([^,\s]+)', user_info)
        cleaned_row["尺码"] = size_match.group(1) if size_match else ""
        
        # 保留原始用户信息列
        cleaned_row["原始用户信息"] = user_info
        
        cleaned_data.append(cleaned_row)
    
    # 将清洗后的数据保存到Excel文件
    xlsx_config = XLSXConfig(header_bg_color="D9E1F2", auto_width=True)
    doc_client = DocumentGenerationClient(xlsx_config=xlsx_config)
    
    file_url = doc_client.create_xlsx_from_list(
        cleaned_data,
        "cleaned_reviews",
        "Sheet1"
    )
    
    return DataCleaningOutput(
        cleaned_data=cleaned_data,
        cleaned_file_url=file_url
    )
