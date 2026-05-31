"""
development_validator.py — 发展对象备案表校验器

校验规则（按阶段三顺序）:
- DEV_AGE_18:        [继承] 递交入党申请书时须年满18周岁
- DEV_ACTIVIST_2M:   [继承] 申请书到确定积极分子应满2个月
- DEV_TRAIN_1Y:      积极分子培养须满1年以上（一年以上培养教育考察）
- DEV_VOTE_LOGIC:    推荐票数逻辑校验（赞成+反对+弃权=投票总数）
- DEV_VOTE_MAJORITY: 反对票和弃权票合计不超过应到会投票人数的20%
"""

from typing import List, Dict, Any, Set
from core.issue_builder import Issue, IssueSeverity, build_issue
from core.date_utils import calculate_age, date_diff_months, date_diff_years


def validate_development(
    data: List[Dict[str, Any]],
    enabled_rules: Set[str],
    table_type_name: str = "学生发展对象备案表",
) -> List[Issue]:
    """
    对发展对象备案表数据进行校验。
    """
    issues = []

    for i, row in enumerate(data):
        row_idx = i + 1
        name = row.get("姓名")
        if not name:
            continue

        # --- 日期字段获取 ---
        birth_date = row.get("_date_出生年月日")
        apply_date = row.get("_date_入党申请书时间(年月日)")
        activist_date = row.get("_date_确定为入党积极分子时间(年月日)")

        # --- DEV_AGE_18: 递交入党申请书时须年满18周岁 ---
        if "DEV_AGE_18" in enabled_rules and birth_date and apply_date:
            age = calculate_age(birth_date, apply_date)
            if age is not None and age < 18:
                issues.append(build_issue(
                    row_idx, row, "出生年月日",
                    IssueSeverity.CRITICAL,
                    f"递交入党申请书时未满18周岁（实际年龄: {age}岁）",
                    suggestion="请核实出生日期和入党申请书时间",
                    rule_basis="根据实施细则，递交入党申请书时应年满18周岁",
                    rule_code="DEV_AGE_18",
                    table_type=table_type_name,
                ))

        # --- DEV_TRAIN_1Y: 积极分子培养须满1年以上（阶段三，第1条）---
        # 从积极分子确定时间到现在（或数据处理时间）应满1年
        # 发展对象表中用积极分子时间距今来判断
        if "DEV_TRAIN_1Y" in enabled_rules and activist_date:
            from datetime import date as _date
            today = _date.today()
            years = date_diff_years(activist_date, today)
            if years is not None and years < 1.0:
                months = date_diff_months(activist_date, today)
                issues.append(build_issue(
                    row_idx, row, "确定为入党积极分子时间(年月日)",
                    IssueSeverity.CRITICAL,
                    f"入党积极分子培养时间不足1年（已培养约{months}个月），尚不符合确定为发展对象的条件",
                    suggestion="请核实确定积极分子时间，或确认是否已满一年培养期",
                    rule_basis="根据实施细则，入党积极分子经一年以上培养教育和考察后方可确定为发展对象",
                    rule_code="DEV_TRAIN_1Y",
                    table_type=table_type_name,
                ))

        # --- DEV_ACTIVIST_2M: 申请书到确定积极分子应满2个月 ---
        if "DEV_ACTIVIST_2M" in enabled_rules and apply_date and activist_date:
            months = date_diff_months(apply_date, activist_date)
            if months is not None and months < 2:
                issues.append(build_issue(
                    row_idx, row, "确定为入党积极分子时间(年月日)",
                    IssueSeverity.WARNING,
                    f"从递交申请书到确定积极分子时间不足2个月（实际: {months}个月）",
                    suggestion="请确认日期是否正确",
                    rule_basis="从递交入党申请书到确定为入党积极分子一般应满2个月",
                    rule_code="DEV_ACTIVIST_2M",
                    table_type=table_type_name,
                ))

        # --- DEV_VOTE_LOGIC: 推荐票数逻辑校验 ---
        if "DEV_VOTE_LOGIC" in enabled_rules:
            total_voters = row.get("投票人数")
            agree = row.get("赞成票数")
            oppose = row.get("反对票数")
            abstain = row.get("弃权票数")

            if all(v is not None for v in [total_voters, agree, oppose, abstain]):
                vote_sum = agree + oppose + abstain
                if vote_sum != total_voters:
                    issues.append(build_issue(
                        row_idx, row, "投票人数",
                        IssueSeverity.CRITICAL,
                        f"投票人数({total_voters})≠赞成({agree})+反对({oppose})+弃权({abstain})={vote_sum}",
                        suggestion="请核对票数数据",
                        rule_basis="投票人数应等于赞成票+反对票+弃权票",
                        rule_code="DEV_VOTE_LOGIC",
                        table_type=table_type_name,
                    ))
            else:
                # 部分票数缺失
                vote_fields = {"投票人数": total_voters, "赞成票数": agree,
                              "反对票数": oppose, "弃权票数": abstain}
                has_any = any(v is not None for v in vote_fields.values())
                if has_any:
                    missing = [k for k, v in vote_fields.items() if v is None]
                    if missing:
                        issues.append(build_issue(
                            row_idx, row, "投票人数",
                            IssueSeverity.WARNING,
                            f"票数字段不完整，缺少: {', '.join(missing)}",
                            suggestion="请补充所有票数字段",
                            table_type=table_type_name,
                        ))

        # --- DEV_VOTE_MAJORITY: 反对票和弃权票合计不超过20%（阶段三，第3条）---
        if "DEV_VOTE_MAJORITY" in enabled_rules:
            total_voters = row.get("投票人数")
            oppose = row.get("反对票数")
            abstain = row.get("弃权票数")
            if total_voters is not None and total_voters > 0:
                if oppose is not None and abstain is not None:
                    neg_ratio = (oppose + abstain) / total_voters * 100
                    if neg_ratio > 20:
                        issues.append(build_issue(
                            row_idx, row, "反对票数",
                            IssueSeverity.CRITICAL,
                            f"反对票({oppose})和弃权票({abstain})合计占比{neg_ratio:.1f}%，超过投票人数({total_voters})的20%",
                            suggestion="反对票和弃权票合计不得超过应到会投票人数的20%",
                            rule_basis="根据实施细则，发展对象确定投票中，反对票和弃权票合计不得超过投票人数的20%",
                            rule_code="DEV_VOTE_MAJORITY",
                            table_type=table_type_name,
                        ))
                elif oppose is None or abstain is None:
                    # 反对票或弃权票字段缺失时，无法完成本项校验，发出提示
                    missing = []
                    if oppose is None:
                        missing.append("反对票数")
                    if abstain is None:
                        missing.append("弃权票数")
                    issues.append(build_issue(
                        row_idx, row, "反对票数",
                        IssueSeverity.WARNING,
                        f"无法校验反对/弃权票比例，缺少字段：{'、'.join(missing)}",
                        suggestion="请补充所有票数字段以完成比例校验",
                        table_type=table_type_name,
                    ))

        # --- 日期缺失提示 ---
        date_check = {
            "入党申请书时间(年月日)": apply_date,
            "确定为入党积极分子时间(年月日)": activist_date,
        }
        for field_name, date_val in date_check.items():
            raw = row.get(field_name)
            if raw and date_val is None:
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

        # --- 必填字段检查 ---
        for field_name in ["姓名", "性别"]:
            if not row.get(field_name):
                issues.append(build_issue(
                    row_idx, row, field_name,
                    IssueSeverity.WARNING,
                    f"{field_name}为必填项",
                    suggestion="请补充填写",
                    table_type=table_type_name,
                ))

    return issues
