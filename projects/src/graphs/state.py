"""
客户评论引擎 - 状态定义
定义全局状态、图输入输出、以及每个节点的独立输入输出
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

# ============================================================================
# 全局状态 (Global State)
# ============================================================================
class GlobalState(BaseModel):
    """工作流全局状态 - 用于在工作流中传递数据"""
    # 输入文件路径
    review_file_path: str = Field(..., description="客户评论Excel文件路径")
    tag_scheme_file_path: str = Field(..., description="标签scheme Excel文件路径")
    
    # 数据清洗结果
    cleaned_review_data: List[Dict[str, Any]] = Field(default_factory=list, description="清洗后的评论数据")
    
    # 模糊匹配结果
    fuzzy_match_results: List[Dict[str, Any]] = Field(default_factory=list, description="模糊匹配结果")
    
    # 情感评分结果
    sentiment_scores: List[Dict[str, Any]] = Field(default_factory=list, description="情感评分结果")
    
    # 集成数据库
    integrated_database: List[Dict[str, Any]] = Field(default_factory=list, description="集成后的完整数据库")
    
    # 报表引擎输出
    chart_urls: List[str] = Field(default_factory=list, description="生成的图表URL列表")
    
    # 自动回复结果
    auto_replies: List[Dict[str, Any]] = Field(default_factory=list, description="自动回复列表")
    
    # 管理报告
    ppt_url: Optional[str] = Field(default=None, description="PPT文件URL")
    video_script: Optional[str] = Field(default=None, description="视频脚本内容")
    
    # 聊天机器人查询结果
    chatbot_response: Optional[str] = Field(default=None, description="聊天机器人响应")
    user_query: Optional[str] = Field(default=None, description="用户查询问题")

# ============================================================================
# 图输入输出
# ============================================================================
class GraphInput(BaseModel):
    """工作流输入参数"""
    review_file_path: str = Field(..., description="客户评论Excel文件路径")
    tag_scheme_file_path: str = Field(..., description="标签scheme Excel文件路径")
    user_query: Optional[str] = Field(default=None, description="可选：用户查询问题（用于聊天机器人）")

class GraphOutput(BaseModel):
    """工作流输出结果"""
    integrated_file_url: Optional[str] = Field(default=None, description="集成数据库文件URL")
    reply_file_url: Optional[str] = Field(default=None, description="自动回复文件URL")
    chart_urls: List[str] = Field(default_factory=list, description="图表URL列表")
    ppt_url: Optional[str] = Field(default=None, description="PPT文件URL")
    video_script: Optional[str] = Field(default=None, description="视频脚本内容")
    chatbot_response: Optional[str] = Field(default=None, description="聊天机器人响应")

# ============================================================================
# 数据清洗节点
# ============================================================================
class DataCleaningInput(BaseModel):
    """数据清洗节点输入"""
    review_file_path: str = Field(..., description="客户评论Excel文件路径")

class DataCleaningOutput(BaseModel):
    """数据清洗节点输出"""
    cleaned_data: List[Dict[str, Any]] = Field(..., description="清洗后的评论数据")
    cleaned_file_url: str = Field(..., description="清洗后的Excel文件URL")

# ============================================================================
# 模糊匹配节点
# ============================================================================
class FuzzyMatchingInput(BaseModel):
    """模糊匹配节点输入"""
    cleaned_data: List[Dict[str, Any]] = Field(..., description="清洗后的评论数据")
    tag_scheme_file_path: str = Field(..., description="标签scheme文件路径")

class FuzzyMatchingOutput(BaseModel):
    """模糊匹配节点输出"""
    match_results: List[Dict[str, Any]] = Field(..., description="模糊匹配结果（包含是否提及、原文依据）")
    match_file_url: str = Field(..., description="匹配结果文件URL")

# ============================================================================
# 情感评分节点
# ============================================================================
class SentimentScoringInput(BaseModel):
    """情感评分节点输入"""
    match_results: List[Dict[str, Any]] = Field(..., description="模糊匹配结果")

class SentimentScoringOutput(BaseModel):
    """情感评分节点输出"""
    sentiment_results: List[Dict[str, Any]] = Field(..., description="情感评分结果（-1到1）")
    sentiment_file_url: str = Field(..., description="情感评分结果文件URL")

# ============================================================================
# 数据集成节点
# ============================================================================
class DataIntegrationInput(BaseModel):
    """数据集成节点输入"""
    cleaned_data: List[Dict[str, Any]] = Field(..., description="清洗后的评论数据")
    sentiment_results: List[Dict[str, Any]] = Field(..., description="情感评分结果")

class DataIntegrationOutput(BaseModel):
    """数据集成节点输出"""
    integrated_database: List[Dict[str, Any]] = Field(..., description="集成后的完整数据库")
    integrated_file_url: str = Field(..., description="集成数据库文件URL")

# ============================================================================
# 报表引擎节点
# ============================================================================
class ReportEngineInput(BaseModel):
    """报表引擎节点输入"""
    integrated_database: List[Dict[str, Any]] = Field(..., description="集成数据库")

class ReportEngineOutput(BaseModel):
    """报表引擎节点输出"""
    chart_urls: List[str] = Field(..., description="生成的图表URL列表")
    report_summary: str = Field(..., description="报表摘要")

# ============================================================================
# 自动回复节点
# ============================================================================
class AutoReplyInput(BaseModel):
    """自动回复节点输入"""
    integrated_database: List[Dict[str, Any]] = Field(..., description="集成数据库")

class AutoReplyOutput(BaseModel):
    """自动回复节点输出"""
    auto_replies: List[Dict[str, Any]] = Field(..., description="自动回复列表")
    reply_file_url: str = Field(..., description="回复文件URL")

# ============================================================================
# 管理报告节点
# ============================================================================
class ManagementReportInput(BaseModel):
    """管理报告节点输入"""
    integrated_database: List[Dict[str, Any]] = Field(..., description="集成数据库")

class ManagementReportOutput(BaseModel):
    """管理报告节点输出"""
    ppt_url: str = Field(..., description="PPT文件URL")
    video_script: str = Field(..., description="视频脚本内容（包含SWOT+行动建议）")

# ============================================================================
# 聊天机器人节点
# ============================================================================
class ChatbotInput(BaseModel):
    """聊天机器人节点输入"""
    integrated_database: List[Dict[str, Any]] = Field(..., description="集成数据库")
    user_query: str = Field(..., description="用户查询问题")

class ChatbotOutput(BaseModel):
    """聊天机器人节点输出"""
    response: str = Field(..., description="聊天机器人响应")
    query_type: str = Field(..., description="查询类型（计数/筛选/平均值/占比等）")
