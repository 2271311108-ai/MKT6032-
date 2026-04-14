"""
客户评论引擎 - 主图编排
定义工作流的完整流程和节点之间的连接关系
"""
from langgraph.graph import StateGraph, END
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput
)

# 导入所有节点
from graphs.nodes.data_cleaning_node import data_cleaning_node
from graphs.nodes.fuzzy_matching_node import fuzzy_matching_node
from graphs.nodes.sentiment_scoring_node import sentiment_scoring_node
from graphs.nodes.data_integration_node import data_integration_node
from graphs.nodes.report_engine_node import report_engine_node
from graphs.nodes.auto_reply_node import auto_reply_node
from graphs.nodes.management_report_node import management_report_node
from graphs.nodes.chatbot_node import chatbot_node

# 创建状态图，指定图的入参和出参
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加节点
# 主流程节点
builder.add_node("data_cleaning", data_cleaning_node)
builder.add_node("fuzzy_matching", fuzzy_matching_node, metadata={"type": "agent", "llm_cfg": "config/fuzzy_matching_llm_cfg.json"})
builder.add_node("sentiment_scoring", sentiment_scoring_node, metadata={"type": "agent", "llm_cfg": "config/sentiment_scoring_llm_cfg.json"})
builder.add_node("data_integration", data_integration_node)

# 并行分支节点
builder.add_node("report_engine", report_engine_node)
builder.add_node("auto_reply", auto_reply_node, metadata={"type": "agent", "llm_cfg": "config/auto_reply_llm_cfg.json"})
builder.add_node("management_report", management_report_node, metadata={"type": "agent", "llm_cfg": "config/management_report_llm_cfg.json"})
builder.add_node("chatbot", chatbot_node, metadata={"type": "agent", "llm_cfg": "config/chatbot_llm_cfg.json"})

# 设置入口点
builder.set_entry_point("data_cleaning")

# 添加边 - 主流程
builder.add_edge("data_cleaning", "fuzzy_matching")
builder.add_edge("fuzzy_matching", "sentiment_scoring")
builder.add_edge("sentiment_scoring", "data_integration")

# 添加边 - 并行分支（数据集成后同时执行四个节点）
builder.add_edge("data_integration", "report_engine")
builder.add_edge("data_integration", "auto_reply")
builder.add_edge("data_integration", "management_report")
builder.add_edge("data_integration", "chatbot")

# 添加边 - 结束节点（所有并行分支汇聚到END）
builder.add_edge(["report_engine", "auto_reply", "chatbot", "management_report"], END)

# 编译图
main_graph = builder.compile()
