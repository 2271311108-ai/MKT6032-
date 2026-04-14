"""
生成测试数据文件
创建客户评论.xlsx和标签scheme.xlsx
"""
import pandas as pd
import os

# 创建标签scheme数据
tag_scheme_data = {
    "level1": ["产品属性", "产品属性", "产品属性", "产品质量", "服务质量"],
    "level2": ["价格", "款式", "尺码", "做工", "物流"],
    "level3": ["价格合理性", "外观设计", "尺码合适度", "做工质量", "物流速度"]
}

tag_scheme_df = pd.DataFrame(tag_scheme_data)
tag_scheme_output_path = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), "assets/test_tag_scheme.xlsx")
tag_scheme_df.to_excel(tag_scheme_output_path, index=False)
print(f"标签scheme文件已创建：{tag_scheme_output_path}")

# 创建客户评论数据
review_data = {
    "评论数字号": [1, 2, 3, 4, 5],
    "评论内容": [
        "价格太贵了，不值这个价钱，但是质量还可以",
        "款式很漂亮，设计感很强，非常喜欢",
        "尺码偏大，建议选小一码",
        "做工精细，细节处理得很好，非常满意",
        "物流很快，两天就到了，包装也很用心"
    ],
    "评论用户信息": [
        "日期：2025-01-15，身材：标准，身高：165cm，体重：55kg，颜色：黑色，尺码：M",
        "日期：2025-01-16，身材：苗条，身高：170cm，体重：50kg，颜色：白色，尺码：S",
        "日期：2025-01-17，身材：偏胖，身高：160cm，体重：65kg，颜色：灰色，尺码：L",
        "日期：2025-01-18，身材：标准，身高：168cm，体重：58kg，颜色：蓝色，尺码：M",
        "日期：2025-01-19，身材：标准，身高：175cm，体重：60kg，颜色：红色，尺码：L"
    ]
}

review_df = pd.DataFrame(review_data)
review_output_path = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), "assets/test_reviews.xlsx")
review_df.to_excel(review_output_path, index=False)
print(f"客户评论文件已创建：{review_output_path}")
