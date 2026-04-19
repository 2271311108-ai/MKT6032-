# -*- coding: utf-8 -*-
"""
服装评论分析AI引擎 - 配置文件
集中管理界面配置、主题样式和分析参数

作者：AI Agent
版本：v1.0
"""

# ============================================================
# 应用基础配置
# ============================================================

APP_TITLE = "服装评论分析AI引擎"
APP_ICON = "👗"
APP_DESCRIPTION = "基于AI的服装产品评论智能分析系统"

# 页面配置
PAGE_CONFIG = {
    "page_title": APP_TITLE,
    "page_icon": APP_ICON,
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# ============================================================
# 主题与配色
# ============================================================

# 主色调
MAIN_COLOR = "#4ECDC4"      # 青绿色 - 主色调
SECONDARY_COLOR = "#FF6B6B" # 珊瑚红 - 强调色
ACCENT_COLOR = "#45B7D1"     # 天蓝色 - 辅助色

# 情感颜色
POSITIVE_COLOR = "#28a745"  # 绿色 - 正面评价
NEGATIVE_COLOR = "#dc3545"  # 红色 - 负面评价
NEUTRAL_COLOR = "#6c757d"   # 灰色 - 中性评价

# 图表配色
CHART_COLORS = [
    "#4ECDC4",  # 青绿
    "#FF6B6B",  # 珊瑚红
    "#45B7D1",  # 天蓝
    "#96CEB4",  # 浅绿
    "#FFEAA7",  # 浅黄
    "#DDA0DD",  # 浅紫
    "#F0A500",  # 金色
    "#98D8C8",  # 薄荷绿
]

# ============================================================
# 侧边栏配置
# ============================================================

SIDEBAR_CONFIG = {
    "title": "⚙️ 分析配置",
    "expanded_by_default": True,
}

# ============================================================
# 属性信息配置
# ============================================================

ATTRIBUTES_INFO = {
    "材质": {
        "icon": "🧵",
        "description": "面料成分、质地手感",
        "keywords": ["面料", "材质", "布料", "手感"]
    },
    "版型": {
        "icon": "👔",
        "description": "剪裁版式、穿着效果",
        "keywords": ["版型", "款式", "造型", "轮廓"]
    },
    "尺码": {
        "icon": "📏",
        "description": "尺寸合适度、尺码准确度",
        "keywords": ["尺码", "大小", "尺寸", "长短"]
    },
    "做工": {
        "icon": "✂️",
        "description": "工艺品质、细节处理",
        "keywords": ["做工", "工艺", "走线", "线头"]
    },
    "舒适度": {
        "icon": "😊",
        "description": "穿着舒适度、透气性",
        "keywords": ["舒适", "透气", "柔软", "亲肤"]
    },
    "颜色还原度": {
        "icon": "🎨",
        "description": "与图片一致性、色差程度",
        "keywords": ["颜色", "色差", "色泽", "实物"]
    },
    "性价比": {
        "icon": "💰",
        "description": "价格与价值匹配度",
        "keywords": ["性价比", "价格", "划算", "实惠"]
    },
    "设计感": {
        "icon": "✨",
        "description": "款式设计、时尚程度",
        "keywords": ["设计", "样式", "时尚", "洋气"]
    },
    "耐用性": {
        "icon": "💪",
        "description": "耐穿程度、质量耐久",
        "keywords": ["耐穿", "耐磨", "结实", "质量"]
    },
    "物流体验": {
        "icon": "📦",
        "description": "发货速度、配送服务",
        "keywords": ["物流", "快递", "发货", "配送"]
    }
}

# ============================================================
# 默认分析设置
# ============================================================

DEFAULT_SETTINGS = {
    # 用户标签
    "enable_user_tags": True,
    
    # 输出格式
    "output_format": "excel",  # excel, json, csv
    
    # 分析属性（空列表表示分析全部）
    "selected_attributes": [],
    
    # 可视化设置
    "show_wordcloud": True,
    "show_radar_chart": True,
    "show_pie_chart": True,
    
    # 词云设置
    "wordcloud_top_n": 15,
    
    # 雷达图范围
    "radar_score_range": (-1, 1),
}

# ============================================================
# 文件上传配置
# ============================================================

UPLOAD_CONFIG = {
    # 支持的文件类型
    "allowed_types": ["xlsx", "xls", "csv", "txt"],
    
    # 最大文件大小 (MB)
    "max_file_size": 50,
    
    # 文本列名候选
    "text_column_candidates": [
        "review_text",
        "comment",
        "content",
        "text",
        "评价",
        "评论",
        "评论内容"
    ],
    
    # 用户信息列名候选
    "user_id_candidates": ["user_id", "userId", "用户ID"],
    "product_id_candidates": ["product_id", "productId", "商品ID", "item_id"],
    "time_candidates": ["review_time", "create_time", "时间", "评论时间"],
}

# ============================================================
# 导出配置
# ============================================================

EXPORT_CONFIG = {
    # Excel导出设置
    "excel": {
        "sheet_names": {
            "detail": "评论分析详情",
            "summary": "汇总统计"
        },
        "columns": [
            "Product_ID",
            "Review_ID", 
            "User_ID",
            "用户标签",
            "原始评论",
            "属性",
            "情感评分",
            "情感关键词",
            "情感极性",
            "时间"
        ]
    },
    
    # JSON导出设置
    "json": {
        "ensure_ascii": False,
        "indent": 2
    },
    
    # CSV导出设置
    "csv": {
        "encoding": "utf-8-sig",  # 带BOM的UTF-8，Excel打开不乱码
        "separator": ","
    }
}

# ============================================================
# 界面文案配置
# ============================================================

UI_TEXT = {
    # 标题
    "header_title": f"{APP_ICON} {APP_TITLE}",
    "header_subtitle": "基于AI的服装产品评论智能分析系统 · 支持多维度属性识别与情感分析",
    
    # 侧边栏
    "sidebar_title": "⚙️ 分析配置",
    "sidebar_attr_title": "📋 属性选择",
    "sidebar_attr_help": "选择要分析的属性（不选则分析全部）",
    "sidebar_tags_label": "启用用户标签分析",
    "sidebar_tags_help": "识别用户性别、新老客户、行为偏好等",
    "sidebar_output_label": "输出格式",
    "sidebar_about_title": "ℹ️ 关于",
    
    # 数据输入
    "input_title": "📥 数据输入",
    "input_file_tab": "📁 文件上传",
    "input_text_tab": "📝 文本粘贴",
    "input_sample_tab": "📦 示例数据",
    "input_file_help": "支持 Excel (.xlsx/.xls)、CSV (.csv)、文本 (.txt) 格式",
    "input_text_placeholder": "直接在下方粘贴评论内容，每行一条...",
    "input_analyze_btn": "🚀 开始分析",
    
    # 分析结果
    "result_title": "📊 分析结果",
    "result_stats_title": "📈 统计概览",
    "result_detail_title": "详细分析结果",
    
    # Tab页
    "tab_table": "📋 数据表格",
    "tab_chart": "📊 可视化图表",
    "tab_insight": "💡 洞察报告",
    "tab_export": "📤 导出下载",
    
    # 洞察报告
    "insight_overview": "🔍 核心发现",
    "insight_problem": "⚠️ 问题点识别",
    "insight_opportunity": "🌟 机会点识别",
    "insight_selling": "🏆 核心卖点",
    "insight_suggestion": "💡 改进建议",
    
    # 导出
    "export_title": "📤 导出分析结果",
    "export_excel": "Excel 格式",
    "export_json": "JSON 格式",
    "export_csv": "CSV 格式",
    
    # 图表标题
    "chart_radar": "属性评分雷达图",
    "chart_pie": "情感分布概览",
    "chart_bar": "各属性平均评分",
    "chart_word_positive": "高频正面关键词",
    "chart_word_negative": "高频负面关键词",
    "chart_gender": "用户性别分布",
    "chart_customer": "新老客户分布",
    
    # 提示信息
    "msg_no_data": "暂无数据",
    "msg_analysis_complete": "✅ 分析完成！",
    "msg_loading": "正在处理...",
    "msg_file_success": "✅ 成功解析 {count} 条数据",
    "msg_file_error": "❌ 文件解析失败",
    "msg_no_problems": "✅ 暂未发现明显问题点，各属性评分表现良好！",
}

# ============================================================
# 高级配置（可选功能）
# ============================================================

ADVANCED_CONFIG = {
    # 历史记录
    "enable_history": False,
    "max_history_items": 10,
    
    # 深色模式
    "enable_dark_mode": False,
    
    # 多语言支持
    "enable_i18n": False,
    "default_language": "zh_CN",
    
    # 缓存设置
    "enable_cache": True,
    "cache_ttl": 3600,  # 秒
}

# ============================================================
# 性能配置
# ============================================================

PERFORMANCE_CONFIG = {
    # 批处理大小
    "batch_size": 50,
    
    # 进度更新间隔
    "progress_update_interval": 10,
    
    # 图表渲染阈值（超过此数据量使用采样）
    "chart_sample_threshold": 1000,
    
    # 最大显示记录数
    "max_display_rows": 500,
}
