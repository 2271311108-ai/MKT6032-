# -*- coding: utf-8 -*-
"""
服装评论分析AI引擎 - 示例数据生成模块

提供模拟的服装评论数据用于测试

作者：AI Agent
版本：v1.0
"""

from typing import List, Dict
import random


# ============================================================
# 示例评论数据
# ============================================================

SAMPLE_REVIEWS = [
    {
        "review_id": "R001",
        "user_id": "U10001",
        "product_id": "P2024001",
        "review_text": "这件衣服版型很好看，面料也很舒服透气，尺码标准，值得购买！",
        "review_time": "2024-01-15 10:30:00",
        "gender": "女",
        "is_repeat_buyer": True
    },
    {
        "review_id": "R002",
        "user_id": "U10002",
        "product_id": "P2024001",
        "review_text": "给老公买的，他说穿上挺舒服的，尺码稍微偏大一点，整体满意。",
        "review_time": "2024-01-16 14:20:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R003",
        "user_id": "U10003",
        "product_id": "P2024001",
        "review_text": "面料有点闷热，不太透气，穿了一天就出汗了，有点失望。",
        "review_time": "2024-01-17 09:15:00",
        "gender": "男",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R004",
        "user_id": "U10004",
        "product_id": "P2024001",
        "review_text": "性价比超高！这个价格能买到这种质量的衣服真的太划算了，做工精细，满意！",
        "review_time": "2024-01-18 16:45:00",
        "gender": "女",
        "is_repeat_buyer": True
    },
    {
        "review_id": "R005",
        "user_id": "U10005",
        "product_id": "P2024001",
        "review_text": "款式时尚洋气，穿上显瘦又显气质，闺蜜都说好看，非常满意！",
        "review_time": "2024-01-19 11:20:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R006",
        "user_id": "U10006",
        "product_id": "P2024001",
        "review_text": "尺码偏小了很多，买的M码穿上很紧，建议买大两码。",
        "review_time": "2024-01-20 08:30:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R007",
        "user_id": "U10007",
        "product_id": "P2024001",
        "review_text": "物流超快，第二天就到了，包装也很好，衣服和图片描述一致，没有色差。",
        "review_time": "2024-01-21 10:00:00",
        "gender": "男",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R008",
        "user_id": "U10008",
        "product_id": "P2024001",
        "review_text": "质量一般，穿了两次就开始起球了，有点失望，感觉不值这个价。",
        "review_time": "2024-01-22 15:30:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R009",
        "user_id": "U10009",
        "product_id": "P2024001",
        "review_text": "回购第三次了，每次都很满意，面料舒服版型正，好评！",
        "review_time": "2024-01-23 09:45:00",
        "gender": "女",
        "is_repeat_buyer": True
    },
    {
        "review_id": "R010",
        "user_id": "U10010",
        "product_id": "P2024001",
        "review_text": "颜色和图片有色差，实物偏暗，不太满意。",
        "review_time": "2024-01-24 13:20:00",
        "gender": "男",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R011",
        "user_id": "U10011",
        "product_id": "P2024001",
        "review_text": "非常满意的一次购物，衣服质量很好，面料柔软舒适，版型修身显瘦。",
        "review_time": "2024-01-25 11:10:00",
        "gender": "女",
        "is_repeat_buyer": True
    },
    {
        "review_id": "R012",
        "user_id": "U10012",
        "product_id": "P2024001",
        "review_text": "给妈妈买的，她说穿上很舒服，样式也好看，就是稍微有点大。",
        "review_time": "2024-01-26 14:00:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R013",
        "user_id": "U10013",
        "product_id": "P2024001",
        "review_text": "走线有点歪，线头也比较多，做工一般般。",
        "review_time": "2024-01-27 10:30:00",
        "gender": "男",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R014",
        "user_id": "U10014",
        "product_id": "P2024001",
        "review_text": "穿上特别显身材，时尚百搭，价格也实惠，超级喜欢！",
        "review_time": "2024-01-28 16:20:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R015",
        "user_id": "U10015",
        "product_id": "P2024001",
        "review_text": "穿了几天就变形了，质量堪忧，不推荐购买。",
        "review_time": "2024-01-29 08:45:00",
        "gender": "男",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R016",
        "user_id": "U10016",
        "product_id": "P2024001",
        "review_text": "物流太慢了，等了一周才到，而且包装有点破损。",
        "review_time": "2024-01-30 12:00:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R017",
        "user_id": "U10017",
        "product_id": "P2024001",
        "review_text": "面料特别柔软，穿上很亲肤，透气性好，夏天穿也不热。",
        "review_time": "2024-02-01 09:30:00",
        "gender": "女",
        "is_repeat_buyer": True
    },
    {
        "review_id": "R018",
        "user_id": "U10018",
        "product_id": "P2024001",
        "review_text": "性价比不错，价格实惠，质量对得起这个价格。",
        "review_time": "2024-02-02 14:15:00",
        "gender": "男",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R019",
        "user_id": "U10019",
        "product_id": "P2024001",
        "review_text": "款式设计感很强，很有个性，出门不会被撞衫，满意！",
        "review_time": "2024-02-03 11:40:00",
        "gender": "女",
        "is_repeat_buyer": False
    },
    {
        "review_id": "R020",
        "user_id": "U10020",
        "product_id": "P2024001",
        "review_text": "尺码标准，大小合适，穿着舒服，面料有质感，整体很满意！",
        "review_time": "2024-02-04 15:20:00",
        "gender": "男",
        "is_repeat_buyer": True
    }
]


def get_sample_reviews() -> List[Dict]:
    """获取示例评论数据"""
    return SAMPLE_REVIEWS.copy()


def generate_random_reviews(count: int = 50, product_id: str = "P2024001") -> List[Dict]:
    """生成随机测试数据"""
    import uuid
    from datetime import datetime, timedelta
    
    # 随机模板
    templates = [
        ("正面", "这件{属性}非常{正面词}，{附加正面}，推荐购买！", ["版型", "面料", "设计", "做工", "性价比"],
         ["好看", "舒服", "满意", "棒", "赞"], ["质量很好", "穿着舒适", "物超所值"]),
        ("中性", "{属性}还行，{中性描述}，可以接受。", ["版型", "面料", "尺码"],
         ["正常", "一般"], ["没有特别出彩", "中规中矩"]),
        ("负面", "{属性}有点{负面词}，{附加负面}，不太满意。", ["面料", "尺码", "做工", "颜色"],
         ["闷", "偏小", "粗糙", "有色差"], ["不太舒服", "做工一般", "和图片有差别"]),
    ]
    
    results = []
    base_date = datetime(2024, 1, 1)
    
    for i in range(count):
        sentiment_type = random.choice(["正面", "正面", "正面", "中性", "负面"])  # 正面多一点
        template_info = next(t for t in templates if t[0] == sentiment_type)
        
        template = template_info[1]
        attrs = template_info[3]
        pos_words = template_info[4]
        extras = template_info[5]
        
        review_text = template.format(
            属性=random.choice(attrs),
            正面词=random.choice(pos_words),
            负面词=random.choice(pos_words),
            中性描述=random.choice(["一般", "普通", "正常"]),
            附加正面=random.choice(extras),
            附加负面=random.choice(extras)
        )
        
        # 随机添加用户信息
        gender = random.choice(["男", "女"])
        is_repeat = random.choice([True, False, False, True])
        
        # 随机时间
        random_days = random.randint(0, 60)
        review_time = (base_date + timedelta(days=random_days, hours=random.randint(0, 23))).strftime("%Y-%m-%d %H:%M:%S")
        
        results.append({
            "review_id": f"R{str(uuid.uuid4())[:8].upper()}",
            "user_id": f"U{random.randint(10000, 99999)}",
            "product_id": product_id,
            "review_text": review_text,
            "review_time": review_time,
            "gender": gender,
            "is_repeat_buyer": is_repeat
        })
    
    return results


if __name__ == "__main__":
    print("生成示例数据...")
    reviews = get_sample_reviews()
    print(f"获取到 {len(reviews)} 条示例评论")
    
    print("\n示例评论预览:")
    for r in reviews[:3]:
        print(f"  [{r['review_id']}] {r['review_text'][:40]}...")
