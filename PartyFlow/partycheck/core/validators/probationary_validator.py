"""
probationary_validator.py — 预备党员备案表校验器

校验规则（阶段四，部分继承自前三阶段）:
- PRE_AGE_18:        [继承]递交入党申请书时须年满18周岁
- PRE_ACTIVIST_2M:   [继承]申请书到确定积极分子应满2个月
- PRE_TRAIN_1Y:      [继承]积极分子到发展对象须满1年以上
- PRE_DEV_2M:        确定发展对象到接收为预备党员不超过2个月
                     （基层党委预审1个月内，降天拥应在预审合格后1个月内提交支部大会）
- PRE_ID_FORMAT:     身份证号格式校验
- PRE_ID_BIRTH:      身份证号与出生日期一致性
"""

from typing import List, Dict, Any, Set
from core.issue_builder import Issue, IssueSeverity, build_issue
from core.date_utils import calculate_age, date_diff_months, date_diff_years
from core.id_validator import validate_id_number, extract_birth_date


def validate_probationary(
    data: List[Dict[str, Any]],
    enabled_rules: Set[str],
    table_type_name: str = "学生预备党员备案表",
) -> List[Issue]:
    """
    对预备党员备案表数据进行校验。
    """
    issues = []

    for i, row in enumerate(data):
        row_idx = i + 1
        name = row.get("姓名")
        if not name:
            continue

        # --- 日期字段获取 ---
        # 预备党员表用的是全角括号字段名
        apply_date = (row.get("_date_入党申请书时间（年月日）")
                      or row.get("_date_入党申请书时间(年月日)"))
        activist_date = (row.get("_date_确定为入党积极分子时间（年月日）")
                        or row.get("_date_确定为入党积极分子时间(年月日)"))
        dev_date = (row.get("_date_确定为发展对象时间（年月日）")
                   or row.get("_date_确定为发展对象时间(年月日)"))
        join_date = (row.get("_date_入党时间（年月日）")
                    or row.get("_date_入党时间(年月日)"))

        # 身份证号
        id_number = row.get("身份证号")

        # --- PRE_ID_FORMAT: 身份证号格式校验 ---
        if "PRE_ID_FORMAT" in enabled_rules and id_number:
            id_result = validate_id_number(str(id_number))
            if not id_result.is_valid:
                for err in id_result.errors:
                    issues.append(build_issue(
                        row_idx, row, "身份证号",
                        IssueSeverity.CRITICAL,
                        err,
                        suggestion="请核实身份证号",
                        rule_basis="身份证号应为18位，格式合法，校验位正确",
                        rule_code="PRE_ID_FORMAT",
                        table_type=table_type_name,
                    ))

        # --- PRE_ID_BIRTH: 身份证号与出生日期一致性 ---
        if "PRE_ID_BIRTH" in enabled_rules and id_number:
            id_birth = extract_birth_date(str(id_number))
            # 预备党员表中没有单独的出生年月日字段，但可从身份证提取
            # 此处记录提取的出生日期供其他校验使用
            if id_birth:
                row["_id_birth_date"] = id_birth

        # --- PRE_AGE_18: 递交入党申请书时须年满18周岁 ---
        if "PRE_AGE_18" in enabled_rules and apply_date:
            # 从身份证提取出生日期
            birth_date = row.get("_id_birth_date")
            if not birth_date and id_number:
                birth_date = extract_birth_date(str(id_number))

            if birth_date:
                age = calculate_age(birth_date, apply_date)
                if age is not None and age < 18:
                    issues.append(build_issue(
                        row_idx, row, "入党申请书时间（年月日）",
                        IssueSeverity.CRITICAL,
                        f"递交入党申请书时未满18周岁（实际年龄: {age}岁）",
                        suggestion="请核实身份证号和入党申请书时间",
                        rule_basis="根据实施细则，递交入党申请书时应年满18周岁",
                        rule_code="PRE_AGE_18",
                        table_type=table_type_name,
                    ))

        # --- PRE_ACTIVIST_2M: 申请书到确定积极分子应满2个月 ---
        if "PRE_ACTIVIST_2M" in enabled_rules and apply_date and activist_date:
            months = date_diff_months(apply_date, activist_date)
            if months is not None and months < 2:
                issues.append(build_issue(
                    row_idx, row, "确定为入党积极分子时间（年月日）",
                    IssueSeverity.WARNING,
                    f"从递交申请书到确定积极分子时间不足2个月（实际: {months}个月）",
                    suggestion="请确认日期是否正确",
                    rule_basis="从递交入党申请书到确定为入党积极分子一般应满2个月",
                    rule_code="PRE_ACTIVIST_2M",
                    table_type=table_type_name,
                ))

        # --- PRE_TRAIN_1Y: 积极分子到发展对象须满1年以上 ---
        if "PRE_TRAIN_1Y" in enabled_rules and activist_date and dev_date:
            years = date_diff_years(activist_date, dev_date)
            if years is not None and years < 1.0:
                months = date_diff_months(activist_date, dev_date)
                issues.append(build_issue(
                    row_idx, row, "确定为发展对象时间（年月日）",
                    IssueSeverity.CRITICAL,
                    f"积极分子到发展对象培养时间不足1年（实际: {months}个月）",
                    suggestion="请核实确定积极分子时间和确定发展对象时间",
                    rule_basis="根据实施细则，入党积极分子经一年以上培养教育和考察后方可确定为发展对象",
                    rule_code="PRE_TRAIN_1Y",
                    table_type=table_type_name,
                ))

        # --- PRE_DEV_2M: 确定发展对象到接收为预备党员不超过2个月 ---
        # 从确定发展对象到入党（支部大会通过）不应超过2个月
        # （基层党委预审一般应在接到材料1个月内完成，预审合格后1个月内提交支部大会）
        if "PRE_DEV_2M" in enabled_rules and dev_date and join_date:
            months = date_diff_months(dev_date, join_date)
            if months is not None and months > 2:
                issues.append(build_issue(
                    row_idx, row, "入党时间（年月日）",
                    IssueSeverity.WARNING,
                    f"确定发展对象到接收为预备党员超过2个月（实际耗时: {months}个月）",
                    suggestion="请确认日期是否正确，基层党委预审应在接到材料后1个月内完成，预审合格后1个月内提交支部大会",
                    rule_basis="根据实施细则，确定发展对象到接收为预备党员（预审+支部大会）应在不超过2个月内完成",
                    rule_code="PRE_DEV_2M",
                    table_type=table_type_name,
                ))

        # --- 日期缺失提示 ---
        date_fields_check = {
            "入党申请书时间（年月日）": (row.get("入党申请书时间（年月日）") or row.get("入党申请书时间(年月日)"), apply_date),
            "确定为入党积极分子时间（年月日）": (row.get("确定为入党积极分子时间（年月日）") or row.get("确定为入党积极分子时间(年月日)"), activist_date),
            "确定为发展对象时间（年月日）": (row.get("确定为发展对象时间（年月日）") or row.get("确定为发展对象时间(年月日)"), dev_date),
            "入党时间（年月日）": (row.get("入党时间（年月日）") or row.get("入党时间(年月日)"), join_date),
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

        # --- 身份证号缺失 ---
        if not id_number:
            issues.append(build_issue(
                row_idx, row, "身份证号",
                IssueSeverity.WARNING,
                "身份证号未填写",
                suggestion="请补充填写18位身份证号",
                table_type=table_type_name,
            ))

    return issues
