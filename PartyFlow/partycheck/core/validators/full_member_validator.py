"""
full_member_validator.py — 预备党员转正备案表校验器

校验规则:
- FULL_PROBATION_1Y: 预备期一年后才能转正
- FULL_ID_FORMAT: 身份证号格式校验
"""

from typing import List, Dict, Any, Set
from core.issue_builder import Issue, IssueSeverity, build_issue
from core.date_utils import date_diff_years, date_diff_months
from core.id_validator import validate_id_number


def validate_full_member(
    data: List[Dict[str, Any]],
    enabled_rules: Set[str],
    table_type_name: str = "预备党员转正备案表",
) -> List[Issue]:
    issues = []

    for i, row in enumerate(data):
        row_idx = i + 1
        name = row.get("姓名")
        if not name:
            continue

        join_date = row.get("_date_入党时间（年月日）") or row.get("_date_入党时间(年月日)")
        prob_end_date = row.get("_date_预备期满时间（年月日）") or row.get("_date_预备期满时间(年月日)")
        full_date = row.get("_date_转正时间（年月日）") or row.get("_date_转正时间(年月日)")
        id_number = row.get("身份证号")

        if "FULL_ID_FORMAT" in enabled_rules and id_number:
            id_result = validate_id_number(str(id_number))
            if not id_result.is_valid:
                for err in id_result.errors:
                    issues.append(build_issue(
                        row_idx, row, "身份证号",
                        IssueSeverity.CRITICAL,
                        err,
                        suggestion="请核实身份证号",
                        rule_basis="身份证号应为18位，格式合法，校验位正确",
                        rule_code="FULL_ID_FORMAT",
                        table_type=table_type_name,
                    ))

        if "FULL_PROBATION_1Y" in enabled_rules and join_date and full_date:
            years = date_diff_years(join_date, full_date)
            months = date_diff_months(join_date, full_date)
            if years is not None and years < 1.0:
                issues.append(build_issue(
                    row_idx, row, "转正时间（年月日）",
                    IssueSeverity.CRITICAL,
                    f"预备期不足1年（实际: {months}个月）",
                    suggestion="请核实入党时间和转正时间",
                    rule_basis="预备党员预备期为一年，从支部大会通过其为预备党员之日算起",
                    rule_code="FULL_PROBATION_1Y",
                    table_type=table_type_name,
                ))

        date_fields_check = {
            "入党时间（年月日）": (row.get("入党时间（年月日）") or row.get("入党时间(年月日)"), join_date),
            "转正时间（年月日）": (row.get("转正时间（年月日）") or row.get("转正时间(年月日)"), full_date),
        }
        for field_name, (raw, parsed) in date_fields_check.items():
            if raw and parsed is None:
                issues.append(build_issue(
                    row_idx, row, field_name,
                    IssueSeverity.WARNING,
                    f"日期格式无法解析: {raw}",
                    suggestion="请使用标准日期格式，如 2023-10-08",
                    table_type=table_type_name,
                ))
            elif not raw:
                issues.append(build_issue(
                    row_idx, row, field_name,
                    IssueSeverity.WARNING,
                    f"{field_name}未填写",
                    suggestion="请补充填写",
                    table_type=table_type_name,
                ))

    return issues
