# -*- coding: utf-8 -*-
"""
服装评论分析AI引擎 - Excel导出与报告生成模块

功能：
1. Excel结构化导出 - 按PRD要求的字段格式
2. 可视化图表生成 - 雷达图、词云、柱状图等
3. 分析报告生成 - 洞察摘要、统计报告

作者：AI Agent
版本：v1.0
"""

import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import Counter, defaultdict

import pandas as pd
import numpy as np

# 可视化库（延迟导入以便在无图形环境运行）
try:
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')  # 非交互式后端
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

try:
    from wordcloud import WordCloud
    HAS_WORDCLOUD = True
except ImportError:
    HAS_WORDCLOUD = False


class ExcelExporter:
    """Excel导出器"""
    
    # PRD定义的字段
    EXPORT_COLUMNS = [
        "Product_ID", "Review_ID", "User_ID", "用户标签",
        "原始评论", "属性", "情感评分", "情感关键词",
        "情感极性", "时间"
    ]
    
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def export_results(self, 
                      analysis_results: List[Dict],
                      filename: str = None,
                      include_summary: bool = True) -> str:
        """
        导出分析结果到Excel
        
        Args:
            analysis_results: 分析结果列表
            filename: 输出文件名
        
        Returns:
            str: 导出文件的路径
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"review_analysis_{timestamp}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # 将结果展开为DataFrame（一行一个属性）
        rows = []
        for result in analysis_results:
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
        
        df = pd.DataFrame(rows, columns=self.EXPORT_COLUMNS)
        
        # 创建Excel写入器
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # 主数据表
            df.to_excel(writer, sheet_name="评论分析详情", index=False)
            
            # 汇总统计表
            if include_summary:
                summary_df = self._create_summary_sheet(analysis_results)
                summary_df.to_excel(writer, sheet_name="汇总统计", index=False)
        
        return filepath
    
    def _create_summary_sheet(self, analysis_results: List[Dict]) -> pd.DataFrame:
        """创建汇总统计表"""
        summary_data = []
        
        # 按属性统计
        attr_scores = defaultdict(list)
        attr_counts = defaultdict(int)
        positive_keywords = []
        negative_keywords = []
        
        for result in analysis_results:
            for attr_result in result.get("attribute_results", []):
                attr = attr_result.get("attribute", "")
                score = attr_result.get("score", 0)
                polarity = attr_result.get("polarity", "")
                
                if score != 0:
                    attr_scores[attr].append(score)
                    attr_counts[attr] += 1
                
                if polarity == "正面":
                    positive_keywords.extend(attr_result.get("keywords", []))
                elif polarity == "负面":
                    negative_keywords.extend(attr_result.get("keywords", []))
        
        # 计算各属性平均分
        for attr in sorted(attr_scores.keys()):
            scores = attr_scores[attr]
            avg_score = sum(scores) / len(scores) if scores else 0
            summary_data.append({
                "属性": attr,
                "评论数": attr_counts[attr],
                "平均评分": round(avg_score, 3),
                "最高评分": round(max(scores), 3) if scores else 0,
                "最低评分": round(min(scores), 3) if scores else 0
            })
        
        return pd.DataFrame(summary_data)


class ReportGenerator:
    """分析报告生成器"""
    
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.charts_dir = os.path.join(output_dir, "charts")
        os.makedirs(self.charts_dir, exist_ok=True)
    
    def generate_report(self, 
                       analysis_results: List[Dict],
                      report_name: str = None) -> Dict[str, Any]:
        """
        生成完整分析报告
        
        Args:
            analysis_results: 分析结果列表
            report_name: 报告名称
        
        Returns:
            Dict: 包含各报告文件路径和分析洞察
        """
        report_name = report_name or f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        report = {
            "report_name": report_name,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_reviews": len(analysis_results),
            "charts": {},
            "insights": {},
            "statistics": {}
        }
        
        # 1. 生成属性评分雷达图
        radar_path = self._generate_radar_chart(analysis_results, report_name)
        if radar_path:
            report["charts"]["radar"] = radar_path
        
        # 2. 生成词云图
        wc_paths = self._generate_wordclouds(analysis_results, report_name)
        report["charts"]["wordclouds"] = wc_paths
        
        # 3. 生成人群差异分析图
        crowd_path = self._generate_crowd_analysis(analysis_results, report_name)
        if crowd_path:
            report["charts"]["crowd_analysis"] = crowd_path
        
        # 4. 生成统计摘要
        stats = self._generate_statistics(analysis_results)
        report["statistics"] = stats
        
        # 5. 生成洞察
        insights = self._generate_insights(analysis_results, stats)
        report["insights"] = insights
        
        return report
    
    def _generate_radar_chart(self, 
                             analysis_results: List[Dict],
                             report_name: str) -> Optional[str]:
        """生成属性评分雷达图"""
        if not HAS_MATPLOTLIB:
            return None
        
        # 收集各属性评分
        attr_scores = defaultdict(list)
        for result in analysis_results:
            for attr_result in result.get("attribute_results", []):
                attr = attr_result.get("attribute", "")
                score = attr_result.get("score", 0)
                if score != 0:
                    attr_scores[attr].append(score)
        
        if not attr_scores:
            return None
        
        # 计算平均分
        labels = []
        values = []
        for attr, scores in sorted(attr_scores.items()):
            labels.append(attr)
            values.append(sum(scores) / len(scores))
        
        # 绘制雷达图
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))
        
        angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
        values_plot = values + [values[0]]  # 闭合
        angles += angles[:1]
        
        ax.plot(angles, values_plot, 'o-', linewidth=2, color='#4ECDC4')
        ax.fill(angles, values_plot, alpha=0.25, color='#4ECDC4')
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels, fontsize=11)
        ax.set_ylim(-1, 1)
        ax.set_title('服装属性评分雷达图', fontsize=14, fontweight='bold', pad=20)
        
        # 保存
        filepath = os.path.join(self.charts_dir, f"{report_name}_radar.png")
        plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        return filepath
    
    def _generate_wordclouds(self, 
                            analysis_results: List[Dict],
                            report_name: str) -> Dict[str, str]:
        """生成正负面词云"""
        paths = {}
        
        # 收集关键词
        positive_words = []
        negative_words = []
        
        for result in analysis_results:
            for attr_result in result.get("attribute_results", []):
                keywords = attr_result.get("keywords", [])
                polarity = attr_result.get("polarity", "")
                
                if polarity == "正面":
                    positive_words.extend(keywords)
                elif polarity == "负面":
                    negative_words.extend(keywords)
        
        # 生成正面词云
        if positive_words and HAS_MATPLOTLIB:
            try:
                if HAS_WORDCLOUD:
                    wc = WordCloud(width=800, height=400, background_color='white',
                                   font_path=None).generate(' '.join(positive_words))
                    filepath = os.path.join(self.charts_dir, f"{report_name}_positive_wc.png")
                    wc.to_file(filepath)
                    paths["positive"] = filepath
                else:
                    # 使用matplotlib生成频率图
                    filepath = self._generate_word_frequency(positive_words, report_name, "positive")
                    paths["positive"] = filepath
            except Exception:
                filepath = self._generate_word_frequency(positive_words, report_name, "positive")
                paths["positive"] = filepath
        
        # 生成负面词云
        if negative_words and HAS_MATPLOTLIB:
            try:
                if HAS_WORDCLOUD:
                    wc = WordCloud(width=800, height=400, background_color='white',
                                   font_path=None).generate(' '.join(negative_words))
                    filepath = os.path.join(self.charts_dir, f"{report_name}_negative_wc.png")
                    wc.to_file(filepath)
                    paths["negative"] = filepath
                else:
                    filepath = self._generate_word_frequency(negative_words, report_name, "negative")
                    paths["negative"] = filepath
            except Exception:
                filepath = self._generate_word_frequency(negative_words, report_name, "negative")
                paths["negative"] = filepath
        
        return paths
    
    def _generate_word_frequency(self, 
                                 words: List[str],
                                 report_name: str,
                                 sentiment: str) -> str:
        """生成词频柱状图（替代词云）"""
        if not HAS_MATPLOTLIB:
            return ""
        
        # 统计词频
        word_counts = Counter(words)
        top_words = word_counts.most_common(15)
        
        if not top_words:
            return ""
        
        words, counts = zip(*top_words)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        colors = ['#FF6B6B' if sentiment == 'negative' else '#4ECDC4' for _ in words]
        ax.barh(range(len(words)), counts, color=colors)
        ax.set_yticks(range(len(words)))
        ax.set_yticklabels(words)
        ax.invert_yaxis()
        ax.set_xlabel('出现次数')
        ax.set_title(f'高频{"负面" if sentiment == "negative" else "正面"}关键词 TOP15')
        
        filepath = os.path.join(self.charts_dir, f"{report_name}_{sentiment}_keywords.png")
        plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        return filepath
    
    def _generate_crowd_analysis(self, 
                                analysis_results: List[Dict],
                                report_name: str) -> Optional[str]:
        """生成人群差异分析图"""
        if not HAS_MATPLOTLIB:
            return None
        
        # 收集按性别分组的评分
        gender_attr_scores = defaultdict(lambda: defaultdict(list))
        
        for result in analysis_results:
            user_tags = result.get("user_tags", {})
            gender = user_tags.get("gender", "未知")
            
            for attr_result in result.get("attribute_results", []):
                attr = attr_result.get("attribute", "")
                score = attr_result.get("score", 0)
                if score != 0:
                    gender_attr_scores[attr][gender].append(score)
        
        if not gender_attr_scores:
            return None
        
        # 准备数据
        attributes = sorted(gender_attr_scores.keys())
        genders = ["男", "女", "未知"]
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        x = np.arange(len(attributes))
        width = 0.25
        
        for i, gender in enumerate(genders):
            scores = []
            for attr in attributes:
                attr_scores = gender_attr_scores[attr][gender]
                scores.append(sum(attr_scores) / len(attr_scores) if attr_scores else 0)
            
            offset = (i - 1) * width
            bars = ax.bar(x + offset, scores, width, label=gender)
        
        ax.set_xlabel('属性')
        ax.set_ylabel('平均评分')
        ax.set_title('不同性别用户属性评分差异')
        ax.set_xticks(x)
        ax.set_xticklabels(attributes, rotation=45, ha='right')
        ax.legend()
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        
        filepath = os.path.join(self.charts_dir, f"{report_name}_crowd_analysis.png")
        plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()
        
        return filepath
    
    def _generate_statistics(self, analysis_results: List[Dict]) -> Dict[str, Any]:
        """生成统计摘要"""
        stats = {
            "总评论数": len(analysis_results),
            "总属性评价数": 0,
            "平均每条评论属性数": 0,
            "各属性评分统计": {},
            "情感分布": {"正面": 0, "负面": 0, "中性": 0},
            "用户分布": {
                "性别": {},
                "新老客": {},
                "行为标签": Counter()
            }
        }
        
        attr_scores = defaultdict(list)
        attr_counts = defaultdict(int)
        
        for result in analysis_results:
            user_tags = result.get("user_tags", {})
            
            # 用户分布统计
            gender = user_tags.get("gender", "未知")
            stats["用户分布"]["性别"][gender] = stats["用户分布"]["性别"].get(gender, 0) + 1
            
            customer_type = user_tags.get("customer_type", "未知")
            stats["用户分布"]["新老客"][customer_type] = stats["用户分布"]["新老客"].get(customer_type, 0) + 1
            
            for tag in user_tags.get("behavior_tags", []):
                stats["用户分布"]["行为标签"][tag] += 1
            
            # 属性评分统计
            for attr_result in result.get("attribute_results", []):
                attr = attr_result.get("attribute", "")
                score = attr_result.get("score", 0)
                polarity = attr_result.get("polarity", "")
                
                stats["总属性评价数"] += 1
                stats["情感分布"][polarity] = stats["情感分布"].get(polarity, 0) + 1
                
                if score != 0:
                    attr_scores[attr].append(score)
                    attr_counts[attr] += 1
        
        # 各属性评分统计
        for attr, scores in attr_scores.items():
            stats["各属性评分统计"][attr] = {
                "评论数": attr_counts[attr],
                "平均分": round(sum(scores) / len(scores), 3),
                "最高分": round(max(scores), 3),
                "最低分": round(min(scores), 3)
            }
        
        stats["平均每条评论属性数"] = round(stats["总属性评价数"] / len(analysis_results), 2) if analysis_results else 0
        
        return stats
    
    def _generate_insights(self, 
                          analysis_results: List[Dict],
                          stats: Dict) -> Dict[str, Any]:
        """生成洞察"""
        insights = {
            "问题点": [],
            "机会点": [],
            "用户画像": "",
            "核心卖点": [],
            "改进建议": []
        }
        
        attr_stats = stats.get("各属性评分统计", {})
        
        # 识别问题点（低分属性）
        problem_attrs = []
        for attr, attr_stat in attr_stats.items():
            avg_score = attr_stat.get("平均分", 0)
            if avg_score < -0.2:
                problem_attrs.append((attr, avg_score))
        
        problem_attrs.sort(key=lambda x: x[1])
        for attr, score in problem_attrs[:3]:
            insights["问题点"].append(f"{attr}评分偏低（平均{score:.2f}），需重点关注")
        
        # 识别机会点（高分属性）
        strength_attrs = []
        for attr, attr_stat in attr_stats.items():
            avg_score = attr_stat.get("平均分", 0)
            if avg_score > 0.3:
                strength_attrs.append((attr, avg_score))
        
        strength_attrs.sort(key=lambda x: x[1], reverse=True)
        for attr, score in strength_attrs[:3]:
            insights["机会点"].append(f"{attr}表现优秀（平均{score:.2f}），可作为核心卖点")
        
        insights["核心卖点"] = [attr for attr, _ in strength_attrs[:3]]
        
        # 生成用户画像
        gender_dist = stats.get("用户分布", {}).get("性别", {})
        main_gender = max(gender_dist.items(), key=lambda x: x[1])[0] if gender_dist else "未知"
        
        customer_dist = stats.get("用户分布", {}).get("新老客", {})
        new_vs_old = ""
        if "新客户" in customer_dist and "老客户" in customer_dist:
            new_vs_old = f"新客户{ customer_dist.get('新客户', 0)}人 vs 老客户{customer_dist.get('老客户', 0)}人"
        
        insights["用户画像"] = f"主要用户群体：{main_gender}性用户；{new_vs_old}"
        
        # 改进建议
        for attr, _ in problem_attrs[:2]:
            if attr == "尺码":
                insights["改进建议"].append("建议重新审视尺码表，考虑是否需要调整尺寸规格")
            elif attr == "材质":
                insights["改进建议"].append("建议更换面料供应商或改进面料成分，提升穿着舒适度")
            elif attr == "做工":
                insights["改进建议"].append("建议加强生产质检环节，提升产品做工品质")
            elif attr == "物流体验":
                insights["改进建议"].append("建议优化发货流程，选择更可靠的物流服务商")
        
        return insights
    
    def save_report_json(self, report: Dict, filename: str = None) -> str:
        """保存报告为JSON"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{timestamp}.json"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # 转换Counter为普通dict以便JSON序列化
        report_copy = json.loads(json.dumps(report, ensure_ascii=False))
        if "statistics" in report_copy and "用户分布" in report_copy["statistics"]:
            if "行为标签" in report_copy["statistics"]["用户分布"]:
                tags = report_copy["statistics"]["用户分布"]["行为标签"]
                if isinstance(tags, dict):
                    # 已经是dict，无需转换
                    pass
                else:
                    report_copy["statistics"]["用户分布"]["行为标签"] = dict(tags)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_copy, f, ensure_ascii=False, indent=2)
        
        return filepath


# ============================================================
# 便捷函数
# ============================================================

def export_to_excel(analysis_results: List[Dict], 
                   output_dir: str = "./output",
                   filename: str = None) -> str:
    """导出到Excel的便捷函数"""
    exporter = ExcelExporter(output_dir)
    return exporter.export_results(analysis_results, filename)


def generate_analysis_report(analysis_results: List[Dict],
                             output_dir: str = "./output",
                             report_name: str = None) -> Dict[str, Any]:
    """生成完整分析报告的便捷函数"""
    # 先导出Excel
    exporter = ExcelExporter(output_dir)
    excel_path = exporter.export_results(analysis_results)
    
    # 生成图表和洞察
    generator = ReportGenerator(output_dir)
    report = generator.generate_report(analysis_results, report_name)
    
    # 保存JSON报告
    json_path = generator.save_report_json(report)
    
    report["excel_path"] = excel_path
    report["json_path"] = json_path
    
    return report


if __name__ == "__main__":
    print("Excel导出与报告生成模块测试")
    print("=" * 50)
    print("已加载必要的类和函数")
    print("\n使用方法:")
    print("  from excel_exporter import export_to_excel, generate_analysis_report")
    print("  excel_path = export_to_excel(analysis_results)")
    print("  report = generate_analysis_report(analysis_results)")
