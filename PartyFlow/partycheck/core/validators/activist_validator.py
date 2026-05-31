"""
activist_validator.py — 入党积极分子备案表校验器

校验规则:
- ACT_AGE_18: 递交入党申请书时须年满18周岁
- ACT_ACTIVIST_2M: 申请书到确定积极分子应满2个月
- 必填字段检查
"""

from typing import List, Dict, Any, Set
from core.issue_builder import Issue, IssueSeverity, build_issue
from core.date_utils import calculate_age, date_diff_months


def validate_activist(
    data: List[Dict[str, Any]],
    enabled_rules: Set[str],
    table_type_name: str = "学生入党积极分子备案表",
) -> List[Issue]:
    """
    对入党积极分子备案表数据进行校验。

    Args:
        data: 规范化后的数据
        enabled_rules: 已启用的规则编码集合
        table_type_name: 表格类型名称

    Returns:
        异常列表
    """
    issues = []

    for i, row in enumerate(data):
        row_idx = i + 1
        name = row.get("姓名")
        if not name:
            continue  # 空行跳过

        # --- 必填字段检查 ---
        required = {
            "姓名": "姓名为必填项",
            "性别": "性别为必填项",
        }
        for field_name, msg in required.items():
            if not row.get(field_name):
                issues.append(build_issue(
                    row_idx, row, field_name,
                    IssueSeverity.WARNING, msg,
                    suggestion="请补充填写",
                    table_type=table_type_name,
                ))

        # --- 日期字段获取 ---
        birth_date = row.get("_date_出生年月日")
        apply_date = row.get("_date_入党申请书时间(年月日)")
        activist_date = row.get("_date_确定为入党积极分子时间(年月日)")

        # --- ACT_AGE_18: 递交入党申请书时须年满18周岁 ---
        if "ACT_AGE_18" in enabled_rules and birth_date and apply_date:
            age = calculate_age(birth_date, apply_date)
            if age is not None and age < 18:
                issues.append(build_issue(
                    row_idx, row, "出生年月日",
                    IssueSeverity.CRITICAL,
                    f"递交入党申请书时未满18周岁（实际年龄: {age}岁）",
                    suggestion="请核实出生日期和入党申请书时间",
                    rule_basis="根据实施细则，递交入党申请书时应年满18周岁",
                    rule_code="ACT_AGE_18",
                    table_type=table_type_name,
                ))

        # --- ACT_ACTIVIST_2M: 申请书到确定积极分子应满2个月 ---
        if "ACT_ACTIVIST_2M" in enabled_rules and apply_date and activist_date:
            months = date_diff_months(apply_date, activist_date)
            if months is not None and months < 2:
                issues.append(build_issue(
                    row_idx, row, "确定为入党积极分子时间(年月日)",
                    IssueSeverity.WARNING,
                    f"从递交申请书到确定积极分子时间不足2个月（实际: {months}个月）",
                    suggestion="请确认日期是否正确",
                    rule_basis="从递交入党申请书到确定为入党积极分子一般应满2个月",
                    rule_code="ACT_ACTIVIST_2M",
                    table_type=table_type_name,
                ))

        # --- 日期缺失提示 ---
        date_fields = {
            "入党申请书时间(年月日)": apply_date,
            "确定为入党积极分子时间(年月日)": activist_date,
            "出生年月日": birth_date,
        }
        for field_name, date_val in date_fields.items():
            raw = row.get(field_name)
            if raw and date_val is None:
                issues.append(build_issue(
                    row_idx, row, field_name,
                    IssueSeverity.WARNING,
                    f"日期格式无法解析: {raw}",
                    suggestion="请使用标准日期格式，如 2023-10-08",
                    table_type=table_type_name,
                ))
            elif not raw and field_name != "出生年月日":
                issues.append(build_issue(
                    row_idx, row, field_name,
                    IssueSeverity.WARNING,
                    f"{field_name}未填写",
                    suggestion="请补充填写",
                    table_type=table_type_name,
                ))

    return issues
