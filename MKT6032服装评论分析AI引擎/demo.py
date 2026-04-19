# -*- coding: utf-8 -*-
"""
服装评论分析AI引擎 - 演示脚本

演示引擎的核心功能：
1. 单条评论分析
2. 批量评论分析
3. Excel导出
4. 可视化报告生成
5. 洞察分析

作者：AI Agent
版本：v1.0
"""

import os
import sys
import json
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from review_analysis_engine import ReviewAnalysisEngine, analyze_single_review, analyze_reviews_batch
from excel_exporter import ExcelExporter, ReportGenerator, export_to_excel, generate_analysis_report
from sample_data import get_sample_reviews, generate_random_reviews


def print_header(title: str):
    """打印标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_result(result: dict, title: str = "分析结果"):
    """打印单条分析结果"""
    print(f"\n📝 {title}")
    print(f"   评论: {result.get('original_review', '')}")
    print(f"\n   👤 用户标签: {result.get('user_tags', {}).get('gender', '')} / {result.get('user_tags', {}).get('customer_type', '')}")
    print(f"   📊 综合评分: {result.get('overall_score', 0):.2f}")
    
    attrs = result.get('attribute_results', [])
    if attrs:
        print(f"\n   🏷️  属性分析 ({len(attrs)} 项):")
        for attr in attrs:
            score = attr.get('score', 0)
            emoji = "✅" if score > 0.15 else ("❌" if score < -0.15 else "➖")
            print(f"      {emoji} [{attr.get('attribute', '')}] {attr.get('polarity', '')} ({score:+.2f})")
            keywords = attr.get('keywords', [])
            if keywords:
                print(f"         关键词: {', '.join(keywords)}")


def demo_single_review():
    """演示单条评论分析"""
    print_header("演示1: 单条评论分析")
    
    test_reviews = [
        "这件衣服版型很好看，但是面料有点闷，不太透气",
        "给老公买的，他说穿上挺舒服的，尺码稍微偏大一点",
        "性价比超高！这个价格能买到这种质量的衣服真的太划算了",
        "穿了几天就变形了，质量堪忧，不推荐购买"
    ]
    
    for i, review in enumerate(test_reviews, 1):
        print(f"\n{'─' * 50}")
        print(f"测试评论 {i}: {review}")
        
        result = analyze_single_review(review, review_id=f"T{i:03d}")
        print_result(result)
    
    print(f"\n{'─' * 50}")


def demo_batch_analysis():
    """演示批量评论分析"""
    print_header("演示2: 批量评论分析")
    
    # 使用示例数据
    sample_reviews = get_sample_reviews()
    print(f"\n📦 使用 {len(sample_reviews)} 条示例评论进行分析...")
    
    # 批量分析
    results = analyze_reviews_batch(sample_reviews)
    
    print(f"\n✅ 分析完成！共处理 {len(results)} 条评论")
    
    # 统计结果
    total_attrs = sum(len(r.get('attribute_results', [])) for r in results)
    positive_count = sum(1 for r in results for a in r.get('attribute_results', []) if a.get('polarity') == '正面')
    negative_count = sum(1 for r in results for a in r.get('attribute_results', []) if a.get('polarity') == '负面')
    neutral_count = total_attrs - positive_count - negative_count
    
    print(f"\n📈 统计概览:")
    print(f"   • 总评论数: {len(results)}")
    print(f"   • 总属性评价: {total_attrs}")
    print(f"   • 正面评价: {positive_count} ({positive_count/total_attrs*100:.1f}%)" if total_attrs else "   • 正面评价: 0")
    print(f"   • 负面评价: {negative_count} ({negative_count/total_attrs*100:.1f}%)" if total_attrs else "   • 负面评价: 0")
    print(f"   • 中性评价: {neutral_count}")
    
    # 显示前3条详细结果
    print(f"\n📋 前3条详细结果:")
    for i, result in enumerate(results[:3], 1):
        print_result(result, f"评论 {i}")


def demo_excel_export():
    """演示Excel导出"""
    print_header("演示3: Excel结构化导出")
    
    # 准备输出目录 - 使用脚本所在目录的相对路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    
    # 分析评论
    sample_reviews = get_sample_reviews()
    results = analyze_reviews_batch(sample_reviews)
    results_dict = [r for r in results]  # analyze_reviews_batch已经返回dict
    
    print(f"\n📤 导出 {len(results_dict)} 条分析结果到Excel...")
    
    # 导出Excel
    exporter = ExcelExporter(output_dir)
    excel_path = exporter.export_results(results_dict)
    
    print(f"\n✅ Excel导出成功!")
    print(f"   📁 文件路径: {excel_path}")
    
    # 读取并显示部分数据
    try:
        import pandas as pd
        df = pd.read_excel(excel_path, sheet_name="评论分析详情")
        print(f"\n📊 数据预览 (前5行):")
        print(df[['Review_ID', '属性', '情感评分', '情感极性', '情感关键词']].head().to_string(index=False))
    except Exception as e:
        print(f"   (预览数据时出错: {e})")
    
    # 导出汇总统计
    summary_path = exporter.export_results(results_dict, filename="summary_report.xlsx")
    print(f"\n📊 汇总报告: {summary_path}")


def demo_report_generation():
    """演示可视化报告生成"""
    print_header("演示4: 可视化报告生成")
    
    # 准备输出目录 - 使用脚本所在目录的相对路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    
    # 分析评论
    sample_reviews = get_sample_reviews()
    results = analyze_reviews_batch(sample_reviews)
    results_dict = [r for r in results]
    
    print(f"\n📊 生成分析报告...")
    
    # 生成完整报告
    report = generate_analysis_report(
        results_dict,
        output_dir=output_dir,
        report_name="demo_report"
    )
    
    print(f"\n✅ 报告生成完成!")
    print(f"\n📁 报告文件:")
    print(f"   • Excel数据: {report.get('excel_path', 'N/A')}")
    print(f"   • JSON报告: {report.get('json_path', 'N/A')}")
    
    # 显示图表路径
    charts = report.get('charts', {})
    if charts:
        print(f"\n📈 可视化图表:")
        for chart_type, path in charts.items():
            if isinstance(path, dict):
                for sub_type, sub_path in path.items():
                    print(f"   • {sub_type}: {sub_path}")
            else:
                print(f"   • {chart_type}: {path}")
    
    # 显示洞察
    insights = report.get('insights', {})
    if insights:
        print(f"\n💡 洞察分析:")
        
        if insights.get('问题点'):
            print(f"\n   ❌ 问题点:")
            for issue in insights['问题点']:
                print(f"      • {issue}")
        
        if insights.get('机会点'):
            print(f"\n   ✅ 机会点:")
            for opportunity in insights['机会点']:
                print(f"      • {opportunity}")
        
        if insights.get('核心卖点'):
            print(f"\n   ⭐ 核心卖点: {', '.join(insights['核心卖点'])}")
        
        if insights.get('用户画像'):
            print(f"\n   👤 用户画像: {insights['用户画像']}")
        
        if insights.get('改进建议'):
            print(f"\n   💡 改进建议:")
            for suggestion in insights['改进建议']:
                print(f"      • {suggestion}")
    
    # 显示统计
    stats = report.get('statistics', {})
    if stats:
        print(f"\n📊 统计摘要:")
        print(f"   • 总评论数: {stats.get('总评论数', 0)}")
        print(f"   • 总属性评价: {stats.get('总属性评价数', 0)}")
        print(f"   • 平均每条评论属性数: {stats.get('平均每条评论属性数', 0)}")
        
        attr_stats = stats.get('各属性评分统计', {})
        if attr_stats:
            print(f"\n   📈 各属性评分:")
            for attr, attr_stat in sorted(attr_stats.items(), key=lambda x: x[1].get('平均分', 0), reverse=True):
                avg = attr_stat.get('平均分', 0)
                count = attr_stat.get('评论数', 0)
                bar = "█" * int((avg + 1) * 5) + "░" * (10 - int((avg + 1) * 5))
                print(f"      {attr:8s} [{bar}] {avg:+.2f} ({count}条)")


def demo_custom_usage():
    """演示自定义使用方式"""
    print_header("演示5: 自定义使用方式")
    
    # 方式1: 直接使用引擎类
    print("\n🔧 方式1: 直接使用引擎类")
    print("""
    from review_analysis_engine import ReviewAnalysisEngine
    
    engine = ReviewAnalysisEngine()
    
    # 单条分析
    result = engine.analyze_review(
        review_text="衣服质量很好，穿着舒适",
        review_id="C001",
        user_id="U001",
        product_id="P001"
    )
    print(result.to_dict())
    """)
    
    # 方式2: 使用便捷函数
    print("\n🔧 方式2: 使用便捷函数")
    print("""
    from review_analysis_engine import analyze_single_review, analyze_reviews_batch
    
    # 单条分析
    result = analyze_single_review("面料很舒服，推荐购买")
    
    # 批量分析
    data = [
        {"review_id": "R1", "review_text": "版型很好看"},
        {"review_id": "R2", "review_text": "有点色差"}
    ]
    results = analyze_reviews_batch(data)
    """)
    
    # 方式3: 完整报告流程
    print("\n🔧 方式3: 完整报告流程")
    print("""
    from excel_exporter import generate_analysis_report
    
    # 分析数据
    results = analyze_reviews_batch(review_data)
    
    # 生成完整报告
    report = generate_analysis_report(
        results,
        output_dir="./output",
        report_name="my_report"
    )
    
    print(f"Excel: {report['excel_path']}")
    print(f"图表: {report['charts']}")
    print(f"洞察: {report['insights']}")
    """)


def run_all_demos():
    """运行所有演示"""
    print("\n" + "█" * 70)
    print("█" + " " * 68 + "█")
    print("█" + "       服装评论分析AI引擎 - 功能演示        ".center(68) + "█")
    print("█" + " " * 68 + "█")
    print("█" * 70)
    
    print(f"\n🕐 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 运行演示
    demo_single_review()
    demo_batch_analysis()
    demo_excel_export()
    demo_report_generation()
    demo_custom_usage()
    
    print_header("演示完成!")
    print(f"\n🕐 结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n📌 输出文件位置: ./服装评论分析AI引擎/output/")
    print("   请查看以下文件:")
    print("   • review_analysis_*.xlsx - 结构化数据")
    print("   • summary_report.xlsx - 汇总统计")
    print("   • demo_report_*.png - 可视化图表")
    print("   • demo_report.json - 完整报告JSON")


if __name__ == "__main__":
    # 获取脚本所在目录的绝对路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "output")
    os.makedirs(output_dir, exist_ok=True)
    
    # 确保charts子目录存在
    charts_dir = os.path.join(output_dir, "charts")
    os.makedirs(charts_dir, exist_ok=True)
    
    # 运行所有演示
    run_all_demos()
