# -*- coding: utf-8 -*-
"""
服装评论分析AI引擎 - Web前端应用
基于 Streamlit 框架

作者：AI Agent
版本：v1.0
"""

import streamlit as st
import pandas as pd
import numpy as np
import json
import os
import sys
import time
from datetime import datetime
from io import StringIO, BytesIO
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter, defaultdict

# 导入引擎模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review_analysis_engine import (
    ReviewAnalysisEngine, 
    analyze_single_review, 
    analyze_reviews_batch,
    FashionDictionary
)
from excel_exporter import ExcelExporter, ReportGenerator
from sample_data import get_sample_reviews, SAMPLE_REVIEWS

# 导入配置
try:
    from config import (
        APP_TITLE, APP_ICON, PAGE_CONFIG,
        SIDEBAR_CONFIG, MAIN_COLOR, SECONDARY_COLOR,
        ATTRIBUTES_INFO, DEFAULT_SETTINGS
    )
except ImportError:
    # 默认配置
    APP_TITLE = "服装评论分析AI引擎"
    APP_ICON = "👗"
    MAIN_COLOR = "#4ECDC4"
    SECONDARY_COLOR = "#FF6B6B"
    ATTRIBUTES_INFO = {}
    DEFAULT_SETTINGS = {
        "enable_user_tags": True,
        "output_format": "excel",
        "top_attributes": ["全部"]
    }

# 页面配置
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    /* 主样式 */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #4ECDC4;
        text-align: center;
        padding: 1rem 0;
        border-bottom: 2px solid #4ECDC4;
        margin-bottom: 2rem;
    }
    
    /* 卡片样式 */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .metric-card-positive {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    }
    
    .metric-card-negative {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
    }
    
    .metric-card-neutral {
        background: linear-gradient(135deg, #4ca1af 0%, #c4e0e5 100%);
    }
    
    /* 成功提示 */
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        border-radius: 4px;
        margin: 1rem 0;
    }
    
    /* 警告提示 */
    .warning-box {
        padding: 1rem;
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        border-radius: 4px;
        margin: 1rem 0;
    }
    
    /* 洞察卡片 */
    .insight-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4ECDC4;
        margin: 0.5rem 0;
    }
    
    .insight-card-problem {
        border-left-color: #FF6B6B;
        background-color: #fff5f5;
    }
    
    .insight-card-opportunity {
        border-left-color: #4ECDC4;
        background-color: #f0fffe;
    }
    
    /* 数据表格样式 */
    .dataframe {
        font-size: 0.9rem;
    }
    
    /* 侧边栏样式 */
    .css-1d391kg {
        background-color: #f8f9fa;
    }
    
    /* 进度条样式 */
    .stProgress > div > div > div > div {
        background-color: #4ECDC4;
    }
    
    /* 标签样式 */
    .tag-positive {
        color: #28a745;
        font-weight: bold;
    }
    
    .tag-negative {
        color: #dc3545;
        font-weight: bold;
    }
    
    .tag-neutral {
        color: #6c757d;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 工具函数
# ============================================================

def init_session_state():
    """初始化会话状态"""
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'raw_data' not in st.session_state:
        st.session_state.raw_data = None
    if 'report_data' not in st.session_state:
        st.session_state.report_data = None
    if 'processed' not in st.session_state:
        st.session_state.processed = False


def parse_uploaded_file(uploaded_file) -> pd.DataFrame:
    """解析上传的文件"""
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(uploaded_file)
        elif uploaded_file.name.endswith('.txt'):
            # 文本文件，每行一条评论
            content = uploaded_file.read().decode('utf-8')
            lines = [line.strip() for line in content.split('\n') if line.strip()]
            df = pd.DataFrame({'review_text': lines})
        else:
            return None
        return df
    except Exception as e:
        st.error(f"文件解析错误: {str(e)}")
        return None


def parse_pasted_text(text: str) -> pd.DataFrame:
    """解析粘贴的文本"""
    lines = [line.strip() for line in text.strip().split('\n') if line.strip()]
    if not lines:
        return None
    return pd.DataFrame({'review_text': lines})


def get_attribute_options():
    """获取属性选项"""
    dictionary = FashionDictionary()
    attributes = list(dictionary.ATTRIBUTES.keys())
    return ["全部"] + attributes


def calculate_overall_stats(results: list) -> dict:
    """计算整体统计"""
    if not results:
        return {}
    
    total_reviews = len(results)
    total_attrs = sum(len(r.get('attribute_results', [])) for r in results)
    
    positive_count = sum(
        1 for r in results 
        for a in r.get('attribute_results', []) 
        if a.get('polarity') == '正面'
    )
    negative_count = sum(
        1 for r in results 
        for a in r.get('attribute_results', []) 
        if a.get('polarity') == '负面'
    )
    neutral_count = total_attrs - positive_count - negative_count
    
    # 计算各属性平均分
    attr_scores = defaultdict(list)
    for r in results:
        for a in r.get('attribute_results', []):
            if a.get('score', 0) != 0:
                attr_scores[a.get('attribute', '')].append(a.get('score', 0))
    
    attr_avg_scores = {
        attr: sum(scores) / len(scores) if scores else 0 
        for attr, scores in attr_scores.items()
    }
    
    # 用户分布
    gender_dist = Counter(r.get('user_tags', {}).get('gender', '未知') for r in results)
    customer_type_dist = Counter(r.get('user_tags', {}).get('customer_type', '未知') for r in results)
    
    return {
        'total_reviews': total_reviews,
        'total_attrs': total_attrs,
        'positive_count': positive_count,
        'negative_count': negative_count,
        'neutral_count': neutral_count,
        'positive_rate': positive_count / total_attrs * 100 if total_attrs else 0,
        'negative_rate': negative_count / total_attrs * 100 if total_attrs else 0,
        'attr_avg_scores': attr_avg_scores,
        'gender_dist': dict(gender_dist),
        'customer_type_dist': dict(customer_type_dist)
    }


def generate_insights(results: list, stats: dict) -> dict:
    """生成洞察报告"""
    insights = {
        'problems': [],
        'opportunities': [],
        'core_selling_points': [],
        'improvement_suggestions': []
    }
    
    if not stats.get('attr_avg_scores'):
        return insights
    
    # 按评分排序
    sorted_attrs = sorted(stats['attr_avg_scores'].items(), key=lambda x: x[1])
    
    # 问题点（低分属性）
    for attr, score in sorted_attrs[:3]:
        if score < -0.1:
            insights['problems'].append(f"{attr}评分偏低（平均{score:.2f}）")
    
    # 机会点（高分属性）
    for attr, score in sorted_attrs:
        if score > 0.2:
            insights['opportunities'].append(f"{attr}表现优秀（平均{score:.2f}）")
    
    # 核心卖点
    insights['core_selling_points'] = [attr for attr, score in sorted_attrs[:3] if score > 0.1]
    
    # 改进建议
    for attr, _ in sorted_attrs[:2]:
        if attr == '尺码':
            insights['improvement_suggestions'].append("建议重新审视尺码表，考虑调整尺寸规格")
        elif attr == '材质':
            insights['improvement_suggestions'].append("建议更换面料或改进面料成分")
        elif attr == '做工':
            insights['improvement_suggestions'].append("建议加强生产质检环节")
        elif attr == '物流体验':
            insights['improvement_suggestions'].append("建议优化发货流程")
        elif attr == '颜色还原度':
            insights['improvement_suggestions'].append("建议提高图片与实物的一致性")
        elif attr == '性价比':
            insights['improvement_suggestions'].append("可考虑调整定价策略")
    
    return insights


def create_radar_chart(stats: dict) -> go.Figure:
    """创建雷达图"""
    attr_scores = stats.get('attr_avg_scores', {})
    if not attr_scores:
        return None
    
    labels = list(attr_scores.keys())
    values = list(attr_scores.values())
    values.append(values[0])  # 闭合
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles.append(angles[0])
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=labels,
        fill='toself',
        fillcolor='rgba(78, 205, 196, 0.3)',
        line=dict(color='#4ECDC4', width=2),
        marker=dict(size=8, color='#4ECDC4')
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[-1, 1]
            )
        ),
        showlegend=False,
        font=dict(family=CHINESE_FONT_FAMILY),
        title=dict(text="属性评分雷达图", x=0.5),
        height=400
    )

    return fig


def create_sentiment_pie_chart(stats: dict) -> go.Figure:
    """创建情感分布饼图"""
    positive = stats.get('positive_count', 0)
    negative = stats.get('negative_count', 0)
    neutral = stats.get('neutral_count', 0)
    
    if positive + negative + neutral == 0:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=['正面', '负面', '中性'],
        values=[positive, negative, neutral],
        marker=dict(colors=['#28a745', '#dc3545', '#6c757d']),
        textinfo='percent+label',
        hole=0.4
    )])
    
    fig.update_layout(
        font=dict(family=CHINESE_FONT_FAMILY),
        title=dict(text="情感分布概览", x=0.5),
        height=350
    )
    
    return fig


def create_attribute_bar_chart(stats: dict) -> go.Figure:
    """创建属性评分柱状图"""
    attr_scores = stats.get('attr_avg_scores', {})
    if not attr_scores:
        return None
    
    attrs = list(attr_scores.keys())
    scores = list(attr_scores.values())
    
    colors = ['#28a745' if s > 0.1 else ('#dc3545' if s < -0.1 else '#6c757d') for s in scores]
    
    fig = go.Figure(data=[go.Bar(
        x=attrs,
        y=scores,
        marker_color=colors,
        text=[f'{s:.2f}' for s in scores],
        textposition='outside'
    )])
    
    fig.update_layout(
        font=dict(family=CHINESE_FONT_FAMILY),
        title=dict(text="各属性平均评分", x=0.5),
        xaxis_title="属性",
        yaxis_title="平均评分",
        yaxis=dict(range=[-1, 1]),
        height=400
    )
    
    return fig


def create_user_gender_chart(stats: dict) -> go.Figure:
    """创建用户性别分布图"""
    gender_dist = stats.get('gender_dist', {})
    if not gender_dist:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=list(gender_dist.keys()),
        values=list(gender_dist.values()),
        marker=dict(colors=['#FF69B4', '#4ECDC4', '#6c757d']),
        textinfo='percent+label',
        hole=0.4
    )])
    
    fig.update_layout(
        font=dict(family=CHINESE_FONT_FAMILY),
        title=dict(text="用户性别分布", x=0.5),
        height=300
    )
    
    return fig


def create_customer_type_chart(stats: dict) -> go.Figure:
    """创建新老客户分布图"""
    customer_dist = stats.get('customer_type_dist', {})
    if not customer_dist:
        return None
    
    fig = go.Figure(data=[go.Bar(
        x=list(customer_dist.keys()),
        y=list(customer_dist.values()),
        marker_color=['#4ECDC4', '#FF6B6B', '#6c757d'][:len(customer_dist)]
    )])
    
    fig.update_layout(
        font=dict(family=CHINESE_FONT_FAMILY),
        title=dict(text="新老客户分布", x=0.5),
        xaxis_title="客户类型",
        yaxis_title="人数",
        height=300
    )
    
    return fig


def export_to_excel_streamlit(results: list) -> BytesIO:
    """导出为Excel并返回BytesIO对象"""
    output = BytesIO()
    
    # 构建DataFrame
    rows = []
    for result in results:
        product_id = result.get("product_id", "")
        review_id = result.get("review_id", "")
        user_id = result.get("user_id", "")
        user_tags = result.get("user_tags", {})
        tags_str = "/".join(filter(None, [
            user_tags.get("gender", ""),
            user_tags.get("customer_type", ""),
            "/".join(user_tags.get("behavior_tags", []))
        ]))
        original_review = result.get("original_review", "")
        review_time = result.get("review_time", "")
        
        for attr_result in result.get("attribute_results", []):
            rows.append({
                "Product_ID": product_id,
                "Review_ID": review_id,
                "User_ID": user_id,
                "用户标签": tags_str,
                "原始评论": original_review,
                "属性": attr_result.get("attribute", ""),
                "情感评分": attr_result.get("score", 0),
                "情感关键词": ",".join(attr_result.get("keywords", [])),
                "情感极性": attr_result.get("polarity", ""),
                "时间": review_time
            })
    
    df = pd.DataFrame(rows)
    
    # 使用ExcelWriter
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name="评论分析详情", index=False)
        
        # 汇总统计
        summary_data = []
        attr_scores = defaultdict(list)
        for r in results:
            for a in r.get("attribute_results", []):
                if a.get("score", 0) != 0:
                    attr_scores[a.get("attribute", "")].append(a.get("score", 0))
        
        for attr, scores in sorted(attr_scores.items()):
            summary_data.append({
                "属性": attr,
                "评论数": len(scores),
                "平均评分": round(sum(scores) / len(scores), 3) if scores else 0,
                "最高评分": round(max(scores), 3) if scores else 0,
                "最低评分": round(min(scores), 3) if scores else 0
            })
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name="汇总统计", index=False)
    
    output.seek(0)
    return output


def create_wordcloud_figure(results: list) -> tuple:
    """创建词云图数据（使用柱状图替代）"""
    positive_words = []
    negative_words = []
    
    for r in results:
        for a in r.get("attribute_results", []):
            keywords = a.get("keywords", [])
            polarity = a.get("polarity", "")
            
            if polarity == "正面":
                positive_words.extend(keywords)
            elif polarity == "负面":
                negative_words.extend(keywords)
    
    # 统计词频
    positive_counter = Counter(positive_words)
    negative_counter = Counter(negative_words)
    
    return positive_counter, negative_counter


def render_word_frequency_chart(counter: Counter, sentiment: str, top_n: int = 15) -> go.Figure:
    """渲染词频柱状图"""
    if not counter:
        return None
    
    top_words = counter.most_common(top_n)
    words, counts = zip(*top_words) if top_words else ([], [])
    
    color = '#28a745' if sentiment == 'positive' else '#dc3545'
    title = '高频正面关键词' if sentiment == 'positive' else '高频负面关键词'
    
    fig = go.Figure(data=[go.Bar(
        x=list(counts),
        y=list(words),
        orientation='h',
        marker_color=color,
        text=list(counts),
        textposition='outside'
    )])
    
    fig.update_layout(
        font=dict(family=CHINESE_FONT_FAMILY),
        title=dict(text=title, x=0.5),
        xaxis_title="出现次数",
        yaxis_title="关键词",
        height=350,
        yaxis=dict(autorange="reversed")
    )
    
    return fig


# ============================================================
# 页面组件
# ============================================================

def render_header():
    """渲染页面头部"""
    st.markdown(f"""
    <div class="main-header">
        {APP_ICON} {APP_TITLE}
    </div>
    """, unsafe_allow_html=True)
    st.markdown("""
    <p style="text-align: center; color: #6c757d; margin-bottom: 2rem;">
        基于AI的服装产品评论智能分析系统 · 支持多维度属性识别与情感分析
    </p>
    """, unsafe_allow_html=True)


def render_sidebar():
    """渲染侧边栏配置"""
    with st.sidebar:
        st.markdown("## ⚙️ 分析配置")
        
        # 分析参数
        st.markdown("### 📋 属性选择")
        selected_attrs = st.multiselect(
            "选择要分析的属性（不选则分析全部）",
            options=get_attribute_options()[1:],  # 去掉"全部"
            default=[],
            help="选择特定属性进行重点分析"
        )
        
        enable_user_tags = st.checkbox(
            "启用用户标签分析",
            value=True,
            help="识别用户性别、新老客户、行为偏好等"
        )
        
        st.markdown("---")
        
        # 导出配置
        st.markdown("### 📤 导出设置")
        output_format = st.selectbox(
            "输出格式",
            options=["Excel", "JSON", "CSV"],
            index=0
        )
        
        st.markdown("---")
        
        # 关于
        st.markdown("""
        ### ℹ️ 关于
        - **版本**: v1.0
        - **支持格式**: Excel、CSV、TXT
        - **分析属性**: 10大核心维度
        - **导出格式**: 多格式支持
        """)
    
    return {
        'selected_attrs': selected_attrs,
        'enable_user_tags': enable_user_tags,
        'output_format': output_format.lower()
    }


def render_data_input_section(config: dict):
    """渲染数据输入区域"""
    st.markdown("## 📥 数据输入")
    
    tab1, tab2, tab3 = st.tabs(["📁 文件上传", "📝 文本粘贴", "📦 示例数据"])
    
    data = None
    
    with tab1:
        st.markdown("支持 Excel (.xlsx/.xls)、CSV (.csv)、文本 (.txt) 格式")
        uploaded_file = st.file_uploader(
            "选择文件",
            type=['xlsx', 'xls', 'csv', 'txt'],
            help="Excel/CSV需包含review_text列或类似评论内容列"
        )
        
        if uploaded_file:
            with st.spinner("正在解析文件..."):
                df = parse_uploaded_file(uploaded_file)
            
            if df is not None:
                st.success(f"✅ 成功解析 {len(df)} 条数据")
                
                # 显示预览
                with st.expander("📊 查看数据预览", expanded=True):
                    st.dataframe(df.head(10), use_container_width=True)
                
                # 列选择
                text_column = st.selectbox(
                    "选择评论文本列",
                    options=df.columns.tolist(),
                    index=0 if 'review_text' in df.columns else 0
                )
                
                if st.button("🚀 开始分析", type="primary", use_container_width=True):
                    data = df[text_column].tolist() if text_column else df.iloc[:, 0].tolist()
    
    with tab2:
        st.markdown("直接在下方粘贴评论内容，每行一条")
        text_input = st.text_area(
            "评论文本",
            height=200,
            placeholder="例如：\n这件衣服版型很好看，面料也很舒服\n尺码偏大，建议买小一号\n性价比超高，值得购买！"
        )
        
        if st.button("🚀 开始分析", type="primary", use_container_width=True):
            if text_input.strip():
                df = parse_pasted_text(text_input)
                if df is not None:
                    data = df['review_text'].tolist()
                    st.success(f"✅ 已加载 {len(data)} 条评论")
            else:
                st.warning("⚠️ 请输入评论内容")
    
    with tab3:
        st.markdown("加载系统预置的示例评论数据")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📦 基础示例 (15条)", use_container_width=True):
                sample_data = get_sample_reviews()
                data = [item['review_text'] for item in sample_data]
                st.session_state.raw_data = sample_data
                st.success(f"✅ 已加载 {len(data)} 条示例评论")
        
        with col2:
            if st.button("📊 扩展示例 (100条)", use_container_width=True):
                from sample_data import generate_random_reviews
                sample_data = generate_random_reviews(100)
                data = [item['review_text'] for item in sample_data]
                st.session_state.raw_data = sample_data
                st.success(f"✅ 已加载 {len(data)} 条示例评论")
        
        # 显示示例数据预览
        with st.expander("👀 查看示例数据"):
            sample_df = pd.DataFrame(get_sample_reviews()[:5])
            st.dataframe(sample_df[['review_id', 'review_text']], use_container_width=True)
    
    return data


def render_analysis_results(data: list, config: dict):
    """渲染分析结果"""
    if not data:
        return
    
    st.markdown("---")
    st.markdown("## 📊 分析结果")
    
    # 进度条
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # 执行分析
    status_text.text("正在初始化分析引擎...")
    progress_bar.progress(10)
    time.sleep(0.3)
    
    engine = ReviewAnalysisEngine()
    
    status_text.text("正在分析评论...")
    results = []
    
    total = len(data)
    for i, review_text in enumerate(data):
        result = engine.analyze_review(review_text)
        results.append(result.to_dict())
        
        # 更新进度
        progress = int((i + 1) / total * 80) + 10
        progress_bar.progress(progress)
        
        if i % 10 == 0:
            time.sleep(0.1)
    
    status_text.text("正在生成统计...")
    progress_bar.progress(90)
    time.sleep(0.3)
    
    # 保存结果
    st.session_state.analysis_results = results
    st.session_state.processed = True
    
    progress_bar.progress(100)
    status_text.text("✅ 分析完成！")
    time.sleep(0.5)
    progress_bar.empty()
    status_text.empty()
    
    # 计算统计
    stats = calculate_overall_stats(results)
    
    # 显示统计概览
    st.markdown("### 📈 统计概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="总评论数",
            value=stats['total_reviews'],
            delta="条"
        )
    
    with col2:
        st.metric(
            label="正面评价",
            value=f"{stats['positive_count']} ({stats['positive_rate']:.1f}%)",
            delta="条"
        )
    
    with col3:
        st.metric(
            label="负面评价",
            value=f"{stats['negative_count']} ({stats['negative_rate']:.1f}%)",
            delta="条"
        )
    
    with col4:
        st.metric(
            label="中性评价",
            value=stats['neutral_count'],
            delta="条"
        )
    
    # 返回统计数据供后续使用
    return stats, results


def render_results_tabs(stats: dict, results: list):
    """渲染结果Tab页"""
    if not results:
        return
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 数据表格", 
        "📊 可视化图表", 
        "💡 洞察报告",
        "📤 导出下载"
    ])
    
    with tab1:
        render_data_table(results)
    
    with tab2:
        render_visualization(stats, results)
    
    with tab3:
        render_insights(stats)
    
    with tab4:
        render_export(results, stats)


def render_data_table(results: list):
    """渲染数据表格"""
    st.markdown("#### 详细分析结果")
    
    # 转换为DataFrame
    rows = []
    for r in results:
        user_tags = r.get('user_tags', {})
        tags_str = "/".join(filter(None, [
            user_tags.get('gender', ''),
            user_tags.get('customer_type', '')
        ]))
        
        for a in r.get('attribute_results', []):
            rows.append({
                '评论ID': r.get('review_id', ''),
                '用户标签': tags_str,
                '原始评论': r.get('original_review', ''),
                '属性': a.get('attribute', ''),
                '情感评分': a.get('score', 0),
                '情感极性': a.get('polarity', ''),
                '关键词': ', '.join(a.get('keywords', []))
            })
    
    df = pd.DataFrame(rows)
    
    if not df.empty:
        # 筛选器
        col1, col2, col3 = st.columns(3)
        
        with col1:
            polarity_filter = st.multiselect(
                "情感筛选",
                options=df['情感极性'].unique().tolist(),
                default=df['情感极性'].unique().tolist()
            )
        
        with col2:
            attr_filter = st.multiselect(
                "属性筛选",
                options=df['属性'].unique().tolist(),
                default=df['属性'].unique().tolist()
            )
        
        with col3:
            search_text = st.text_input("搜索评论", "")
        
        # 应用筛选
        filtered_df = df[
            (df['情感极性'].isin(polarity_filter)) &
            (df['属性'].isin(attr_filter)) &
            (df['原始评论'].str.contains(search_text, na=False) if search_text else True)
        ]
        
        st.markdown(f"共 **{len(filtered_df)}** 条匹配记录（原始 **{len(df)}** 条）")
        
        # 显示表格
        st.dataframe(
            filtered_df,
            use_container_width=True,
            height=500,
            column_config={
                "情感评分": st.column_config.NumberColumn(
                    "情感评分",
                    format="%.2f",
                ),
                "原始评论": st.column_config.TextColumn(
                    "原始评论",
                    width="large"
                )
            }
        )
    else:
        st.info("暂无数据")


def render_visualization(stats: dict, results: list):
    """渲染可视化图表"""
    col1, col2 = st.columns(2)
    
    # 雷达图
    with col1:
        st.markdown("##### 属性评分雷达图")
        radar_fig = create_radar_chart(stats)
        if radar_fig:
            st.plotly_chart(radar_fig, use_container_width=True)
        else:
            st.info("暂无足够数据生成雷达图")
    
    # 情感分布饼图
    with col2:
        st.markdown("##### 情感分布")
        pie_fig = create_sentiment_pie_chart(stats)
        if pie_fig:
            st.plotly_chart(pie_fig, use_container_width=True)
        else:
            st.info("暂无数据")
    
    # 属性评分柱状图
    st.markdown("##### 各属性平均评分")
    bar_fig = create_attribute_bar_chart(stats)
    if bar_fig:
        st.plotly_chart(bar_fig, use_container_width=True)
    
    # 词云/词频图
    st.markdown("##### 高频关键词")
    pos_counter, neg_counter = create_wordcloud_figure(results)
    
    wc_col1, wc_col2 = st.columns(2)
    
    with wc_col1:
        pos_fig = render_word_frequency_chart(pos_counter, 'positive')
        if pos_fig:
            st.plotly_chart(pos_fig, use_container_width=True)
    
    with wc_col2:
        neg_fig = render_word_frequency_chart(neg_counter, 'negative')
        if neg_fig:
            st.plotly_chart(neg_fig, use_container_width=True)
    
    # 用户分布
    st.markdown("##### 用户群体分布")
    user_col1, user_col2 = st.columns(2)
    
    with user_col1:
        gender_fig = create_user_gender_chart(stats)
        if gender_fig:
            st.plotly_chart(gender_fig, use_container_width=True)
    
    with user_col2:
        customer_fig = create_customer_type_chart(stats)
        if customer_fig:
            st.plotly_chart(customer_fig, use_container_width=True)


def render_insights(stats: dict):
    """渲染洞察报告"""
    results = st.session_state.analysis_results
    if not results:
        st.info("暂无分析数据")
        return
    
    insights = generate_insights(results, stats)
    
    # 核心发现
    st.markdown("### 🔍 核心发现")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="insight-card">
            <h4>📊 分析概况</h4>
            <ul>
                <li>总评论数：{} 条</li>
                <li>正面评价：{} 条 ({:.1f}%)</li>
                <li>负面评价：{} 条 ({:.1f}%)</li>
            </ul>
        </div>
        """.format(
            stats['total_reviews'],
            stats['positive_count'],
            stats['positive_rate'],
            stats['negative_count'],
            stats['negative_rate']
        ), unsafe_allow_html=True)
    
    with col2:
        gender_dist = stats.get('gender_dist', {})
        main_gender = max(gender_dist.items(), key=lambda x: x[1])[0] if gender_dist else '未知'
        
        customer_dist = stats.get('customer_type_dist', {})
        new_count = customer_dist.get('新客户', 0)
        old_count = customer_dist.get('老客户', 0)
        
        st.markdown(f"""
        <div class="insight-card">
            <h4>👥 用户画像</h4>
            <ul>
                <li>主要用户群体：{main_gender}性用户</li>
                <li>新客户：{new_count} 人</li>
                <li>老客户：{old_count} 人</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 问题点
    st.markdown("### ⚠️ 问题点识别")
    if insights['problems']:
        for problem in insights['problems']:
            st.markdown(f"""
            <div class="insight-card insight-card-problem">
                <span style="color: #FF6B6B;">●</span> {problem}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("✅ 暂未发现明显问题点，各属性评分表现良好！")
    
    # 机会点
    st.markdown("### 🌟 机会点识别")
    if insights['opportunities']:
        for opportunity in insights['opportunities']:
            st.markdown(f"""
            <div class="insight-card insight-card-opportunity">
                <span style="color: #4ECDC4;">●</span> {opportunity}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("暂无突出的表现机会点")
    
    # 核心卖点
    if insights['core_selling_points']:
        st.markdown("### 🏆 核心卖点")
        selling_cols = st.columns(len(insights['core_selling_points']))
        for i, point in enumerate(insights['core_selling_points']):
            with selling_cols[i]:
                st.metric(label="⭐", value=point)
    
    # 改进建议
    st.markdown("### 💡 改进建议")
    if insights['improvement_suggestions']:
        for i, suggestion in enumerate(insights['improvement_suggestions'], 1):
            st.markdown(f"{i}. {suggestion}")
    else:
        st.info("暂无具体改进建议")


def render_export(results: list, stats: dict):
    """渲染导出区域"""
    st.markdown("### 📤 导出分析结果")
    
    col1, col2, col3 = st.columns(3)
    
    # Excel导出
    with col1:
        st.markdown("#### Excel 格式")
        if st.button("📊 下载 Excel", use_container_width=True):
            try:
                excel_data = export_to_excel_streamlit(results)
                st.download_button(
                    label="点击下载",
                    data=excel_data,
                    file_name=f"评论分析_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    key="excel_download"
                )
            except Exception as e:
                st.error(f"导出失败: {str(e)}")
    
    # JSON导出
    with col2:
        st.markdown("#### JSON 格式")
        if st.button("📋 下载 JSON", use_container_width=True):
            try:
                json_str = json.dumps(results, ensure_ascii=False, indent=2)
                st.download_button(
                    label="点击下载",
                    data=json_str,
                    file_name=f"评论分析_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    key="json_download"
                )
            except Exception as e:
                st.error(f"导出失败: {str(e)}")
    
    # CSV导出
    with col3:
        st.markdown("#### CSV 格式")
        if st.button("📄 下载 CSV", use_container_width=True):
            try:
                # 构建CSV数据
                rows = []
                for r in results:
                    for a in r.get("attribute_results", []):
                        rows.append({
                            "review_id": r.get("review_id", ""),
                            "attribute": a.get("attribute", ""),
                            "score": a.get("score", 0),
                            "polarity": a.get("polarity", ""),
                            "keywords": ",".join(a.get("keywords", [])),
                            "original_review": r.get("original_review", "")
                        })
                
                df = pd.DataFrame(rows)
                csv_str = df.to_csv(index=False, encoding='utf-8-sig')
                
                st.download_button(
                    label="点击下载",
                    data=csv_str,
                    file_name=f"评论分析_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    key="csv_download"
                )
            except Exception as e:
                st.error(f"导出失败: {str(e)}")
    
    # 统计报告
    st.markdown("---")
    st.markdown("### 📈 统计摘要")
    
    summary_data = {
        "指标": ["总评论数", "正面评价数", "负面评价数", "中性评价数", "正面率", "负面率"],
        "数值": [
            stats['total_reviews'],
            stats['positive_count'],
            stats['negative_count'],
            stats['neutral_count'],
            f"{stats['positive_rate']:.1f}%",
            f"{stats['negative_rate']:.1f}%"
        ]
    }
    
    summary_df = pd.DataFrame(summary_data)
    st.dataframe(summary_df, use_container_width=True, hide_index=True)


# ============================================================
# 主函数
# ============================================================

def main():
    """主函数"""
    # 初始化
    init_session_state()
    
    # 渲染头部
    render_header()
    
    # 侧边栏配置
    config = render_sidebar()
    
    # 数据输入
    data = render_data_input_section(config)
    
    # 分析结果
    if data:
        result_data = render_analysis_results(data, config)
        
        if result_data:
            stats, results = result_data
            st.session_state.report_data = {'stats': stats, 'results': results}
            
            # 结果展示
            render_results_tabs(stats, results)
    
    # 页脚
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #6c757d; padding: 1rem;">
        <p>服装评论分析AI引擎 · 基于 Streamlit 构建</p>
        <p style="font-size: 0.8rem;">支持多维度属性识别、情感分析、用户画像与可视化报告</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

# ============================================================
# 全局图表字体配置
# ============================================================

# 中文字体配置 - 支持Hugging Face（Linux环境）和本地环境
CHINESE_FONT_FAMILY = "Arial Unicode MS, Microsoft YaHei, SimHei, STKaiti, sans-serif"

def get_chart_layout(title: str, height: int = 400, **kwargs) -> dict:
    """
    生成图表布局配置（包含中文字体）

    Args:
        title: 图表标题
        height: 图表高度
        **kwargs: 其他布局参数

    Returns:
        布局配置字典
    """
    layout = {
        'title': dict(text=title, x=0.5),
        'font': dict(family=CHINESE_FONT_FAMILY),
        'height': height,
        **kwargs
    }
    return layout
