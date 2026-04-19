# -*- coding: utf-8 -*-
"""
服装产品评论分析AI引擎 - 核心分析模块

功能：
1. 属性识别 - 识别评论中的服装属性
2. 情感评分 - 计算每个属性的情感分值[-1, +1]
3. 关键词提取 - 定位触发评分的原文词语
4. 用户标签 - 构建用户画像标签
5. Excel导出 - 结构化数据输出

作者：AI Agent
版本：v1.0
"""

import re
import math
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# 数据结构定义
# ============================================================

@dataclass
class AttributeResult:
    """单属性分析结果"""
    attribute: str           # 属性名称
    score: float            # 情感评分 [-1, +1]
    keywords: List[str]     # 触发评分的关键词
    polarity: str           # 情感极性：正面/负面/中性
    positions: List[Tuple[int, int]]  # 关键词在原文中的位置
    
    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class UserTags:
    """用户标签"""
    gender: str = "未知"           # 性别：男/女/未知
    customer_type: str = "新客户"   # 新客户/老客户
    behavior_tags: List[str] = None  # 行为标签列表
    
    def __post_init__(self):
        if self.behavior_tags is None:
            self.behavior_tags = []
    
    def to_string(self) -> str:
        """转换为逗号分隔的字符串"""
        parts = [self.gender, self.customer_type] + self.behavior_tags
        return "/".join(filter(None, parts))
    
    def to_dict(self) -> dict:
        return {
            "gender": self.gender,
            "customer_type": self.customer_type,
            "behavior_tags": self.behavior_tags
        }


@dataclass
class ReviewAnalysisResult:
    """单条评论分析结果"""
    review_id: str
    user_id: str
    product_id: str
    user_tags: UserTags
    original_review: str
    attribute_results: List[AttributeResult]
    review_time: str
    overall_score: float  # 综合评分
    
    def to_dict(self) -> dict:
        return {
            "review_id": self.review_id,
            "user_id": self.user_id,
            "product_id": self.product_id,
            "user_tags": self.user_tags.to_dict(),
            "original_review": self.original_review,
            "attribute_results": [ar.to_dict() for ar in self.attribute_results],
            "review_time": self.review_time,
            "overall_score": round(self.overall_score, 3)
        }


# ============================================================
# 服装行业词典
# ============================================================

class FashionDictionary:
    """服装行业专属词典"""
    
    # 十大核心属性定义
    ATTRIBUTES = {
        "材质": {
            "keywords": ["面料", "材质", "布料", "手感", "面料成分", "面料手感", "料子", "质量"],
            "synonyms": {
                "纯棉": ["全棉", "100%棉", "纯棉材质"],
                "涤纶": ["聚酯纤维", "polyester"],
                "丝绸": ["真丝", "绸缎", "缎面"],
                "针织": ["针织料", "针织面料"]
            }
        },
        "版型": {
            "keywords": ["版型", "版式", "款式", "造型", "轮廓", "版"],
            "synonyms": {
                "修身": ["显瘦", "紧身", "合身", "包身"],
                "宽松": ["oversize", "BF风", "休闲版", "宽大"],
                "直筒": ["直身", "H型"]
            }
        },
        "尺码": {
            "keywords": ["尺码", "大小", "尺寸", "号型", "长短", "码", "size"],
            "synonyms": {
                "偏大": ["大了", "宽松", "选小一号"],
                "偏小": ["小了", "紧", "选大一号", "窄"],
                "正好": ["合适", "刚好", "标准", "合身"]
            }
        },
        "做工": {
            "keywords": ["做工", "工艺", "品质", "走线", "线头", "细节", "车线", "缝制"],
            "synonyms": {
                "精细": ["细致", "精致", "细致入微"],
                "粗糙": ["一般", "马虎", "敷衍", "不良"]
            }
        },
        "舒适度": {
            "keywords": ["舒适", "透气", "柔软", "亲肤", "穿着感", "舒服", "体感", "体验"],
            "synonyms": {
                "透气": ["不闷", "散热", "凉爽", "透气好"],
                "柔软": ["软糯", "软绵", "柔软舒适"],
                "闷热": ["闷", "不透气", "捂汗"]
            }
        },
        "颜色还原度": {
            "keywords": ["颜色", "色差", "色泽", "色彩", "实物", "颜色样式", "图案"],
            "synonyms": {
                "无色差": ["和图片一样", "实物漂亮", "颜色正", "没色差"],
                "有色差": ["和图片不符", "色差大", "颜色暗", "颜色浅"]
            }
        },
        "性价比": {
            "keywords": ["性价比", "价格", "值不值", "划算", "实惠", "价位", "价钱"],
            "synonyms": {
                "超值": ["便宜", "划算", "物超所值", "性价比高", "太值了"],
                "不值": ["贵", "不划算", "价格高", "不便宜"]
            }
        },
        "设计感": {
            "keywords": ["设计", "样式", "款式", "外观", "颜值", "风格", "样子", "版型样式"],
            "synonyms": {
                "时尚": ["潮流", "好看", "洋气", "高级感", "时髦", "好看"],
                "老气": ["土", "过时", "丑", "不好看", "俗气"]
            }
        },
        "耐用性": {
            "keywords": ["耐穿", "耐磨", "质量", "结实", "寿命", "耐久性", "耐洗"],
            "synonyms": {
                "耐穿": ["耐造", "结实", "不易损坏", "耐穿度"],
                "不耐穿": ["容易坏", "质量差", "不经穿", "不结实"]
            }
        },
        "物流体验": {
            "keywords": ["物流", "快递", "发货", "配送", "速度", "送货", "到货", "时效"],
            "synonyms": {
                "快": ["神速", "超快", "次日达", "快速", "效率高"],
                "慢": ["龟速", "等很久", "太慢了", "太慢", "延误"]
            }
        }
    }
    
    # 正面情感词
    POSITIVE_WORDS = {
        # 材质相关
        "柔软": 0.7, "软糯": 0.8, "舒服": 0.8, "舒适": 0.7, "透气": 0.6,
        "亲肤": 0.7, "厚实": 0.5, "轻薄": 0.5, "质感好": 0.8, "滑": 0.5,
        "细腻": 0.7, "高档": 0.8, "品质好": 0.8,
        
        # 版型相关
        "好看": 0.7, "漂亮": 0.8, "显瘦": 0.8, "修身": 0.6, "显腿长": 0.9,
        "百搭": 0.7, "洋气": 0.8, "高级": 0.8, "时尚": 0.7, "潮流": 0.7,
        "完美": 0.9, "赞": 0.8, "棒": 0.7, "nice": 0.7,
        
        # 做工相关
        "精细": 0.8, "精致": 0.8, "细致": 0.7, "工整": 0.6, "完美": 0.9,
        "good": 0.7, "nice": 0.7,
        
        # 性价比相关
        "划算": 0.8, "便宜": 0.6, "超值": 0.9, "物超所值": 0.95,
        "值得": 0.7, "值": 0.7, "性价比高": 0.9, "实惠": 0.7,
        
        # 物流相关
        "快": 0.6, "神速": 0.9, "超快": 0.8, "及时": 0.7, "迅速": 0.7,
        
        # 通用好评
        "喜欢": 0.8, "满意": 0.8, "推荐": 0.8, "回购": 0.7, "好评": 0.8,
        "惊喜": 0.9, "优秀": 0.9, "正品": 0.7, "包装好": 0.6
    }
    
    # 负面情感词
    NEGATIVE_WORDS = {
        # 材质相关
        "硬": -0.5, "粗糙": -0.6, "扎人": -0.8, "刺痒": -0.8, "起球": -0.7, 
        "掉色": -0.7, "缩水": -0.7, "褪色": -0.7, "闷": -0.5, "不透气": -0.6, 
        "薄": -0.4, "透": -0.4, "差": -0.6, "劣质": -0.9,
        
        # 版型相关
        "显胖": -0.7, "臃肿": -0.7, "松垮": -0.6, "不合身": -0.6, "奇怪": -0.5,
        "丑": -0.8, "土": -0.7, "老气": -0.6,
        
        # 尺码相关
        "偏小": -0.6, "偏大": -0.6, "小": -0.4, "大": -0.4, "紧": -0.5,
        "肥": -0.5, "长": -0.3, "短": -0.3, "窄": -0.5, "宽": -0.3,
        "不合适": -0.6, "不合适": -0.6, "不准": -0.5,
        
        # 做工相关
        "线头": -0.4, "开线": -0.8, "瑕疵": -0.7, "破损": -0.8, "次品": -0.9,
        "坏": -0.8, "裂": -0.8, "脱线": -0.8,
        
        # 颜色相关
        "色差": -0.6, "暗": -0.4, "艳": -0.3, "浅": -0.3, "深": -0.3,
        
        # 物流相关
        "慢": -0.6, "久": -0.5, "延迟": -0.6, "破损": -0.8, "丢件": -0.9,
        "暴力": -0.7, "迟": -0.5, "催": -0.4,
        
        # 通用差评
        "失望": -0.8, "后悔": -0.7, "不推荐": -0.8, "差评": -0.9, 
        "垃圾": -0.95, "烂": -0.9, "坑": -0.8, "假": -0.9,
        "问题": -0.5, "不好": -0.6, "差": -0.7, "糟": -0.8
    }
    
    # 程度副词
    INTENSIFIERS = {
        "非常": 1.5, "特别": 1.5, "极其": 1.8, "格外": 1.4, "超级": 1.5,
        "超": 1.5, "太": 1.5, "十分": 1.4, "相当": 1.3,
        "很": 1.2, "挺": 1.1, "比较": 1.0, "还": 0.9,
        "有点": 0.8, "稍微": 0.6, "略": 0.5, "一点": 0.5,
        "略微": 0.5, "一点点": 0.4
    }
    
    # 否定词
    NEGATORS = {
        "不": -1.0, "没": -1.0, "无": -1.0, "非": -1.0, "别": -1.0,
        "不太": -0.8, "不是很": -0.7, "不怎么": -0.6, "不太": -0.8,
        "并未": -1.0, "并未": -1.0, "绝不": -1.5, "从未": -1.2
    }
    
    def __init__(self):
        """初始化词典，构建倒排索引"""
        self._build_index()
    
    def _build_index(self):
        """构建快速查询索引"""
        # 属性关键词到属性的映射
        self.attr_keyword_map: Dict[str, str] = {}
        for attr_name, attr_data in self.ATTRIBUTES.items():
            for keyword in attr_data["keywords"]:
                self.attr_keyword_map[keyword] = attr_name
            for syn_set in attr_data["synonyms"].values():
                for syn in syn_set:
                    self.attr_keyword_map[syn] = attr_name
        
        # 合并情感词典
        self.sentiment_words = {}
        self.sentiment_words.update(self.POSITIVE_WORDS)
        self.sentiment_words.update(self.NEGATIVE_WORDS)
    
    def recognize_attributes(self, text: str) -> List[Tuple[str, int, int]]:
        """
        识别文本中的属性及其位置
        
        Returns:
            List of (attribute_name, start_pos, end_pos)
        """
        results = []
        text_lower = text.lower()
        
        # 使用正则表达式匹配属性词
        for attr_name, attr_data in self.ATTRIBUTES.items():
            for keyword in attr_data["keywords"]:
                pattern = keyword
                for match in re.finditer(re.escape(pattern), text_lower):
                    results.append((attr_name, match.start(), match.end()))
            
            # 匹配同义词
            for syn_list in attr_data["synonyms"].values():
                for syn in syn_list:
                    pattern = syn
                    for match in re.finditer(re.escape(pattern), text_lower):
                        results.append((attr_name, match.start(), match.end()))
        
        # 去重并按位置排序
        results = list(set(results))
        results.sort(key=lambda x: x[1])
        return results


class AttributeRecognizer:
    """属性识别器"""
    
    def __init__(self, dictionary: FashionDictionary):
        self.dict = dictionary
    
    def recognize(self, text: str) -> List[Dict[str, Any]]:
        """
        识别文本中的属性及其上下文
        
        Returns:
            List of {
                "attribute": str,
                "position": (start, end),
                "context": str,  # 属性词周围文本
                "context_range": (context_start, context_end)
            }
        """
        attr_positions = self.dict.recognize_attributes(text)
        
        results = []
        for attr_name, start, end in attr_positions:
            # 提取上下文窗口（前后各8个字符）
            ctx_start = max(0, start - 8)
            ctx_end = min(len(text), end + 8)
            context = text[ctx_start:ctx_end]
            
            results.append({
                "attribute": attr_name,
                "position": (start, end),
                "context": context,
                "context_range": (ctx_start, ctx_end)
            })
        
        return results


class SentimentAnalyzer:
    """情感分析器"""
    
    def __init__(self, dictionary: FashionDictionary):
        self.dict = dictionary
    
    def analyze_attribute_sentiment(self, text: str, 
                                   attr_position: Tuple[int, int],
                                   window: int = 10) -> Tuple[float, List[str], List[Tuple[int, int]]]:
        """
        分析属性相关的情感
        
        Args:
            text: 原始文本
            attr_position: 属性词在文本中的位置
            window: 上下文窗口大小
        
        Returns:
            (score, keywords, positions)
        """
        start, end = attr_position
        ctx_start = max(0, start - window)
        ctx_end = min(len(text), end + window)
        context = text[ctx_start:ctx_end]
        
        score = 0.0
        keywords = []
        positions = []
        matched_words = []
        
        # 匹配情感词
        for word, base_score in self.dict.sentiment_words.items():
            # 在上下文中查找
            pattern = re.escape(word)
            for match in re.finditer(pattern, context):
                word_start = ctx_start + match.start()
                word_end = ctx_start + match.end()
                
                # 计算最终分数
                final_score = self._calculate_score(text, word_start, word_end, base_score)
                score += final_score
                
                keywords.append(word)
                positions.append((word_start, word_end))
                matched_words.append((word, final_score))
        
        # 归一化分数到[-1, +1]
        if matched_words:
            # 取平均分数
            avg_score = score / len(matched_words)
            # 限制范围
            final_score = max(-1.0, min(1.0, avg_score))
        else:
            final_score = 0.0
        
        # 去重关键词
        unique_keywords = list(dict.fromkeys(keywords))
        unique_positions = [positions[0]] if positions else []
        
        return final_score, unique_keywords, unique_positions
    
    def _calculate_score(self, text: str, word_start: int, word_end: int, 
                        base_score: float) -> float:
        """计算带修饰词的情感分数"""
        score = base_score
        
        # 向前查找程度副词（3个词范围内）
        prefix_text = text[max(0, word_start-10):word_end]
        for intensifier, multiplier in self.dict.INTENSIFIERS.items():
            if intensifier in prefix_text:
                score *= multiplier
                break
        
        # 向前查找否定词（5个字符范围内）
        for negator, neg_factor in self.dict.NEGATORS.items():
            if negator in prefix_text[-5:]:
                score *= neg_factor
                break
        
        # 限制范围
        return max(-1.0, min(1.0, score))
    
    def get_polarity(self, score: float) -> str:
        """根据分数判断情感极性"""
        if score > 0.15:
            return "正面"
        elif score < -0.15:
            return "负面"
        else:
            return "中性"


class UserTagger:
    """用户标签系统"""
    
    # 性别识别模式
    MALE_PATTERNS = [
        r"老公[穿用戴]?", r"老公[的]?", r"男票", r"男朋友", r"老公",
        r"男友", r"男士", r"男性", r"男款", r"给老公",
        r"给男朋", r"给爸爸", r"给父亲", r"男装", r"男装"
    ]
    
    FEMALE_PATTERNS = [
        r"我[穿用戴]?", r"姐妹", r"闺蜜", r"老婆", r"女朋友",
        r"女友", r"女生", r"女性", r"女款", r"给老婆",
        r"给女朋", r"给妈妈", r"给母亲", r"女装", r"美美",
        r"小仙", r"mm", r"仙女", r"自己穿"
    ]
    
    # 新老客识别
    OLD_CUSTOMER_PATTERNS = [
        r"回购", r"复购", r"二次[购买买]", r"回头客", r"老顾客",
        r"又来买", r"再次购买", r"多次购买", r"第\d+次"
    ]
    
    # 行为标签模式
    PRICE_SENSITIVE_PATTERNS = [
        r"便宜", r"划算", r"性价比", r"值", r"优惠",
        r"活动", r"打折", r"促销", r"省钱", r"实惠"
    ]
    
    QUALITY_ORIENTED_PATTERNS = [
        r"质量", r"品质", r"做工", r"精细", r"材质",
        r"面料", r"成分", r"高档", r"高级", r"大牌"
    ]
    
    TREND_SENSITIVE_PATTERNS = [
        r"时尚", r"潮流", r"网红", r"明星", r"流行",
        r"款", r"设计感", r"洋气", r"好看", r"颜值"
    ]
    
    def __init__(self):
        # 编译正则表达式
        self.male_re = [re.compile(p, re.I) for p in self.MALE_PATTERNS]
        self.female_re = [re.compile(p, re.I) for p in self.FEMALE_PATTERNS]
        self.old_customer_re = [re.compile(p, re.I) for p in self.OLD_CUSTOMER_PATTERNS]
        self.price_re = [re.compile(p, re.I) for p in self.PRICE_SENSITIVE_PATTERNS]
        self.quality_re = [re.compile(p, re.I) for p in self.QUALITY_ORIENTED_PATTERNS]
        self.trend_re = [re.compile(p, re.I) for p in self.TREND_SENSITIVE_PATTERNS]
    
    def infer_gender(self, text: str, explicit_gender: str = None) -> str:
        """推断用户性别"""
        if explicit_gender:
            if explicit_gender in ["男", "男性", "M", "m"]:
                return "男"
            elif explicit_gender in ["女", "女性", "F", "f"]:
                return "女"
        
        # 从文本推断
        for pattern in self.male_re:
            if pattern.search(text):
                return "男"
        
        for pattern in self.female_re:
            if pattern.search(text):
                return "女"
        
        return "未知"
    
    def is_repeat_customer(self, text: str, explicit_repeat: bool = None) -> str:
        """判断是否老客户"""
        if explicit_repeat is not None:
            return "老客户" if explicit_repeat else "新客户"
        
        for pattern in self.old_customer_re:
            if pattern.search(text):
                return "老客户"
        
        return "新客户"
    
    def classify_behavior(self, text: str) -> List[str]:
        """分类用户行为标签"""
        tags = []
        
        # 价格敏感型
        for pattern in self.price_re:
            if pattern.search(text):
                tags.append("价格敏感型")
                break
        
        # 品质导向型
        for pattern in self.quality_re:
            if pattern.search(text):
                tags.append("品质导向型")
                break
        
        # 潮流敏感型
        for pattern in self.trend_re:
            if pattern.search(text):
                tags.append("潮流敏感型")
                break
        
        # 如果没有任何标签，标记为实用主义型
        if not tags:
            tags.append("实用主义型")
        
        return tags
    
    def tag_user(self, text: str, explicit_info: Dict = None) -> UserTags:
        """为用户打标签"""
        explicit_info = explicit_info or {}
        
        gender = self.infer_gender(text, explicit_info.get("gender"))
        customer_type = self.is_repeat_customer(text, explicit_info.get("is_repeat_buyer"))
        behavior_tags = self.classify_behavior(text)
        
        return UserTags(
            gender=gender,
            customer_type=customer_type,
            behavior_tags=behavior_tags
        )


# ============================================================
# 核心分析引擎
# ============================================================

class ReviewAnalysisEngine:
    """服装评论分析引擎"""
    
    def __init__(self):
        """初始化引擎组件"""
        self.dictionary = FashionDictionary()
        self.attr_recognizer = AttributeRecognizer(self.dictionary)
        self.sentiment_analyzer = SentimentAnalyzer(self.dictionary)
        self.user_tagger = UserTagger()
    
    def analyze_review(self, 
                      review_text: str,
                      review_id: str = None,
                      user_id: str = None,
                      product_id: str = None,
                      review_time: str = None,
                      user_info: Dict = None) -> ReviewAnalysisResult:
        """
        分析单条评论
        
        Args:
            review_text: 评论文本
            review_id: 评论ID
            user_id: 用户ID
            product_id: 商品ID
            review_time: 评论时间
            user_info: 用户信息字典
        
        Returns:
            ReviewAnalysisResult: 分析结果
        """
        # 生成默认值
        review_id = review_id or f"R{hash(review_text) % 100000:05d}"
        user_id = user_id or "U00000"
        product_id = product_id or "P00000"
        review_time = review_time or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 用户打标
        user_tags = self.user_tagger.tag_user(review_text, user_info)
        
        # 属性识别
        recognized_attrs = self.attr_recognizer.recognize(review_text)
        
        # 属性结果列表
        attribute_results = []
        attribute_scores = []
        
        for attr_info in recognized_attrs:
            attr_name = attr_info["attribute"]
            attr_pos = attr_info["position"]
            
            # 情感分析
            score, keywords, positions = self.sentiment_analyzer.analyze_attribute_sentiment(
                review_text, attr_pos
            )
            
            polarity = self.sentiment_analyzer.get_polarity(score)
            
            # 去重属性（同一属性可能识别多次）
            existing = [r for r in attribute_results if r.attribute == attr_name]
            if not existing:
                attribute_results.append(AttributeResult(
                    attribute=attr_name,
                    score=round(score, 2),
                    keywords=keywords,
                    polarity=polarity,
                    positions=positions
                ))
                if score != 0:
                    attribute_scores.append(score)
        
        # 计算综合评分
        overall_score = sum(attribute_scores) / len(attribute_scores) if attribute_scores else 0.0
        overall_score = round(max(-1.0, min(1.0, overall_score)), 2)
        
        return ReviewAnalysisResult(
            review_id=review_id,
            user_id=user_id,
            product_id=product_id,
            user_tags=user_tags,
            original_review=review_text,
            attribute_results=attribute_results,
            review_time=review_time,
            overall_score=overall_score
        )
    
    def analyze_batch(self, 
                     data: List[Dict],
                     text_column: str = "review_text") -> List[ReviewAnalysisResult]:
        """
        批量分析评论
        
        Args:
            data: 包含评论数据的字典列表
            text_column: 评论文本列名
        
        Returns:
            List[ReviewAnalysisResult]: 分析结果列表
        """
        results = []
        
        for item in data:
            review_text = item.get(text_column, "")
            if not review_text:
                continue
            
            result = self.analyze_review(
                review_text=review_text,
                review_id=item.get("review_id"),
                user_id=item.get("user_id"),
                product_id=item.get("product_id"),
                review_time=item.get("review_time"),
                user_info={
                    "gender": item.get("gender"),
                    "is_repeat_buyer": item.get("is_repeat_buyer")
                }
            )
            results.append(result)
        
        return results
    
    def results_to_dict(self, results: List[ReviewAnalysisResult]) -> List[dict]:
        """将分析结果转换为字典列表"""
        return [r.to_dict() for r in results]


# ============================================================
# 便捷函数
# ============================================================

def analyze_single_review(review_text: str, **kwargs) -> dict:
    """分析单条评论的便捷函数"""
    engine = ReviewAnalysisEngine()
    result = engine.analyze_review(review_text, **kwargs)
    return result.to_dict()


def analyze_reviews_batch(data: List[Dict], text_column: str = "review_text") -> List[dict]:
    """批量分析评论的便捷函数"""
    engine = ReviewAnalysisEngine()
    results = engine.analyze_batch(data, text_column)
    return engine.results_to_dict(results)


# ============================================================
# 入口测试
# ============================================================

if __name__ == "__main__":
    # 测试示例
    test_review = "这件衣服版型很好看，但是面料有点闷，不太透气"
    
    print("=" * 60)
    print("服装评论分析引擎 - 单条测试")
    print("=" * 60)
    print(f"\n评论原文: {test_review}\n")
    
    result = analyze_single_review(test_review, review_id="TEST001")
    
    print(f"识别属性: {[ar['attribute'] for ar in result['attribute_results']]}")
    print(f"综合评分: {result['overall_score']}")
    print(f"用户标签: {result['user_tags']['gender']} / {result['user_tags']['customer_type']}")
    print("\n详细结果:")
    for attr in result['attribute_results']:
        print(f"  [{attr['attribute']}] 评分: {attr['score']} ({attr['polarity']})")
        print(f"    关键词: {attr['keywords']}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
