"""
metrics.py — 统计计算模块

计算总人数、异常数、各学院异常排行、高频错误字段排行等。
"""

from typing import Dict, Any, List
from dataclasses import dataclass, field
from core.issue_builder import IssueCollection


@dataclass
class ValidationMetrics:
    """校验统计指标"""
    total_count: int = 0  # 总人数
    normal_count: int = 0  # 正常数据条数
    issue_count: int = 0  # 异常数据条数（有至少一条异常的人数）
    critical_count: int = 0  # 严重错误数量
    warning_count: int = 0  # 一般错误数量
    info_count: int = 0  # 风险提示数量
    college_ranking: Dict[str, int] = field(default_factory=dict)  # 各学院异常数
    class_ranking: Dict[str, int] = field(default_factory=dict)  # 各班级异常数
    field_frequency: Dict[str, int] = field(default_factory=dict)  # 高频错误字段
    normalization_fixes: int = 0  # 规范化修正数量


def calculate_metrics(
    total_records: int,
    issues: IssueCollection,
    normalization_fixes: int = 0,
) -> ValidationMetrics:
    """
    计算校验统计指标。

    Args:
        total_records: 总数据行数
        issues: 异常集合
        normalization_fixes: 规范化修正数

    Returns:
        ValidationMetrics
    """
    metrics = ValidationMetrics()
    metrics.total_count = total_records
    metrics.normalization_fixes = normalization_fixes

    # 统计异常级别
    metrics.critical_count = issues.critical_count
    metrics.warning_count = issues.warning_count
    metrics.info_count = issues.info_count

    # 统计异常人数（去重）
    issue_rows = set(i.row_index for i in issues.issues)
    metrics.issue_count = len(issue_rows)
    metrics.normal_count = total_records - metrics.issue_count

    # 各学院异常数
    by_college = issues.get_by_college()
    metrics.college_ranking = {k: len(v) for k, v in by_college.items()}
    metrics.college_ranking = dict(sorted(
        metrics.college_ranking.items(), key=lambda x: x[1], reverse=True
    ))

    # 各班级异常数
    by_class = issues.get_by_class()
    metrics.class_ranking = {k: len(v) for k, v in by_class.items()}
    metrics.class_ranking = dict(sorted(
        metrics.class_ranking.items(), key=lambda x: x[1], reverse=True
    ))

    # 高频错误字段
    metrics.field_frequency = issues.get_field_frequency()

    return metrics
