"""
issue_builder.py — 异常对象构建模块

将校验结果统一转换为标准异常对象，支持按人/班级/学院汇总。
"""

from dataclasses import dataclass, field
from typing import Any, List, Dict, Optional
from enum import Enum


class IssueSeverity(str, Enum):
    """异常级别"""
    CRITICAL = "严重错误"
    WARNING = "一般错误"
    INFO = "风险提示"


@dataclass
class Issue:
    """单条异常记录"""
    row_index: int  # 数据行号
    person_name: str  # 姓名
    field_name: str  # 异常字段
    original_value: Any  # 原始值
    severity: str  # 异常级别: 严重错误 / 一般错误 / 风险提示
    message: str  # 异常说明
    suggestion: str = ""  # 修正建议
    rule_basis: str = ""  # 规则依据
    rule_code: str = ""  # 规则编号
    college: str = ""  # 所属学院
    class_name: str = ""  # 所属班级
    table_type: str = ""  # 表格类型


@dataclass
class IssueCollection:
    """异常集合"""
    issues: List[Issue] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.issues)

    @property
    def critical_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.CRITICAL)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.WARNING)

    @property
    def info_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == IssueSeverity.INFO)

    def add(self, issue: Issue):
        self.issues.append(issue)

    def get_by_person(self) -> Dict[str, List[Issue]]:
        """按人分组"""
        result = {}
        for issue in self.issues:
            key = f"{issue.person_name}(行{issue.row_index})"
            if key not in result:
                result[key] = []
            result[key].append(issue)
        return result

    def get_by_class(self) -> Dict[str, List[Issue]]:
        """按班级分组"""
        result = {}
        for issue in self.issues:
            key = issue.class_name or "未知班级"
            if key not in result:
                result[key] = []
            result[key].append(issue)
        return result

    def get_by_college(self) -> Dict[str, List[Issue]]:
        """按学院分组"""
        result = {}
        for issue in self.issues:
            key = issue.college or "未知学院"
            if key not in result:
                result[key] = []
            result[key].append(issue)
        return result

    def get_field_frequency(self) -> Dict[str, int]:
        """获取高频错误字段排行"""
        freq = {}
        for issue in self.issues:
            freq[issue.field_name] = freq.get(issue.field_name, 0) + 1
        return dict(sorted(freq.items(), key=lambda x: x[1], reverse=True))

    def to_issue_list_data(self) -> List[Dict]:
        """转换为问题清单数据格式（用于导出）"""
        return [
            {
                "行号": issue.row_index,
                "姓名": issue.person_name,
                "所属学院/班级": f"{issue.college} / {issue.class_name}" if issue.college else issue.class_name,
                "表格类型": issue.table_type,
                "异常字段": issue.field_name,
                "原始值": str(issue.original_value) if issue.original_value is not None else "",
                "异常级别": issue.severity,
                "异常原因": issue.message,
                "修改建议": issue.suggestion,
                "规则依据": issue.rule_basis,
            }
            for issue in self.issues
        ]


def build_issue(
    row_index: int,
    row_data: Dict[str, Any],
    field_name: str,
    severity: IssueSeverity,
    message: str,
    suggestion: str = "",
    rule_basis: str = "",
    rule_code: str = "",
    table_type: str = "",
) -> Issue:
    """
    构建单条异常对象。

    Args:
        row_index: 数据行号
        row_data: 该行完整数据
        field_name: 异常字段名
        severity: 异常级别
        message: 异常说明
        suggestion: 修正建议
        rule_basis: 规则依据
        rule_code: 规则编号
        table_type: 表格类型

    Returns:
        Issue 对象
    """
    return Issue(
        row_index=row_index,
        person_name=str(row_data.get("姓名", "")) or f"行{row_index}",
        field_name=field_name,
        original_value=row_data.get(field_name),
        severity=severity,
        message=message,
        suggestion=suggestion,
        rule_basis=rule_basis,
        rule_code=rule_code,
        college=str(row_data.get("学院", "")) or "",
        class_name=str(row_data.get("班级", "")) or "",
        table_type=table_type,
    )
