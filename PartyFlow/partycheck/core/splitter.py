"""
splitter.py — 汇总表拆分模块

将总表数据按学院、班级等维度拆分为多个子数据集。
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class SplitResult:
    """拆分结果"""
    dimension: str  # 拆分维度名称
    groups: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)

    @property
    def group_count(self) -> int:
        return len(self.groups)

    @property
    def total_records(self) -> int:
        return sum(len(v) for v in self.groups.values())


def split_by_field(data: List[Dict[str, Any]], field_name: str,
                   default_group: str = "未知") -> SplitResult:
    """
    按指定字段拆分数据。

    Args:
        data: 数据列表
        field_name: 拆分依据的字段名
        default_group: 字段为空时的默认分组名

    Returns:
        SplitResult
    """
    result = SplitResult(dimension=field_name)

    for row in data:
        # 跳过空行（无姓名）
        if not row.get("姓名"):
            continue

        group_key = row.get(field_name)
        if not group_key:
            group_key = default_group
        group_key = str(group_key).strip()

        if group_key not in result.groups:
            result.groups[group_key] = []
        result.groups[group_key].append(row)

    return result


def split_by_college(data: List[Dict[str, Any]]) -> SplitResult:
    """按学院拆分"""
    # 尝试多种可能的字段名
    for field_name in ["学院", "所在学院", "所属学院"]:
        has_field = any(row.get(field_name) for row in data)
        if has_field:
            return split_by_field(data, field_name, "未知学院")

    return SplitResult(dimension="学院", groups={"全部": data})


def split_by_class(data: List[Dict[str, Any]]) -> SplitResult:
    """按班级拆分"""
    return split_by_field(data, "班级", "未知班级")


def split_by_branch(data: List[Dict[str, Any]]) -> SplitResult:
    """按党支部拆分"""
    for field_name in ["所属支部", "所属党支部", "党支部"]:
        has_field = any(row.get(field_name) for row in data)
        if has_field:
            return split_by_field(data, field_name, "未知支部")

    return SplitResult(dimension="党支部", groups={"全部": data})
