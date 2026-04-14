"""
报表引擎节点
生成对比图表（提及率、负面情绪占比）
"""
import matplotlib
matplotlib.use('Agg')  # 使用非GUI后端
import matplotlib.pyplot as plt
from typing import Dict, Any, List
import os
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient
from graphs.state import ReportEngineInput, ReportEngineOutput

def report_engine_node(
    state: ReportEngineInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ReportEngineOutput:
    """
    title: 报表引擎
    desc: 生成对比图表，包括提及率、负面情绪占比等
    integrations: matplotlib
    """
    ctx = runtime.context
    
    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial Unicode MS', 'SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    chart_urls = []
    
    # 1. 生成提及率统计图
    mention_counts = {}
    for item in state.integrated_database:
        for key, value in item.items():
            if "_是否提及" in key and value == 1:
                tag_name = key.replace("_是否提及", "")
                mention_counts[tag_name] = mention_counts.get(tag_name, 0) + 1
    
    if mention_counts:
        fig, ax = plt.subplots(figsize=(10, 6))
        tags = list(mention_counts.keys())
        counts = list(mention_counts.values())
        
        ax.bar(tags, counts)
        ax.set_xlabel('标签', fontsize=12)
        ax.set_ylabel('提及次数', fontsize=12)
        ax.set_title('各标签提及次数统计', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # 保存图表到临时文件
        chart1_path = '/tmp/mention_counts.png'
        plt.savefig(chart1_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        # 上传到对象存储
        doc_client = DocumentGenerationClient()
        # 这里需要实现上传逻辑，暂时使用占位符
        chart1_url = f"file://{chart1_path}"
        chart_urls.append(chart1_url)
    
    # 2. 生成负面情绪占比图
    negative_counts = {}
    for item in state.integrated_database:
        for key, value in item.items():
            if "_情感评分" in key:
                tag_name = key.replace("_情感评分", "")
                if value and value < 0:
                    negative_counts[tag_name] = negative_counts.get(tag_name, 0) + 1
    
    if negative_counts:
        fig, ax = plt.subplots(figsize=(10, 6))
        tags = list(negative_counts.keys())
        counts = list(negative_counts.values())
        
        ax.bar(tags, counts, color='#E74C3C')
        ax.set_xlabel('标签', fontsize=12)
        ax.set_ylabel('负面评价次数', fontsize=12)
        ax.set_title('各标签负面评价次数统计', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # 保存图表到临时文件
        chart2_path = '/tmp/negative_counts.png'
        plt.savefig(chart2_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        chart2_url = f"file://{chart2_path}"
        chart_urls.append(chart2_url)
    
    # 生成报表摘要
    total_reviews = len(state.integrated_database)
    total_mentions = sum(mention_counts.values())
    total_negative = sum(negative_counts.values())
    
    negative_rate = (total_negative/total_mentions*100) if total_mentions > 0 else 0
    
    summary = f"""
    客户评论分析报告摘要：
    - 总评论数：{total_reviews}
    - 标签总提及次数：{total_mentions}
    - 负面评价次数：{total_negative}
    - 负面率：{negative_rate:.1f}%（如果有提及）
    """
    
    return ReportEngineOutput(
        chart_urls=chart_urls,
        report_summary=summary
    )
