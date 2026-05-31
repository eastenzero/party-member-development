"""
rule_engine.py — 规则引擎

统一调度规则校验，支持从配置文件加载规则。
根据表格类型分发到对应的校验器。
"""

import json
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from core.issue_builder import Issue, IssueCollection
from core.validators.activist_validator import validate_activist
from core.validators.development_validator import validate_development
from core.validators.probationary_validator import validate_probationary
from core.validators.full_member_validator import validate_full_member


CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "infra", "config")


@dataclass
class RuleConfig:
    """规则配置对象"""
    rule_code: str
    rule_name: str
    table_type: str
    description: str
    severity: str
    enabled: bool = True


def load_rules(table_type: Optional[str] = None) -> List[RuleConfig]:
    """
    从配置文件加载规则。

    Args:
        table_type: 表格类型筛选（不传则加载全部）

    Returns:
        规则配置列表
    """
    config_path = os.path.join(CONFIG_DIR, "rules.json")
    with open(config_path, "r", encoding="utf-8") as f:
        rules_data = json.load(f)

    rules = []
    for rd in rules_data:
        rule = RuleConfig(
            rule_code=rd["rule_code"],
            rule_name=rd["rule_name"],
            table_type=rd["table_type"],
            description=rd.get("description", ""),
            severity=rd.get("severity", "warning"),
            enabled=rd.get("enabled", True),
        )
        if table_type is None or rule.table_type == table_type:
            if rule.enabled:
                rules.append(rule)
    return rules


def get_enabled_rule_codes(table_type: str) -> set:
    """获取指定表格类型的已启用规则编码集合"""
    rules = load_rules(table_type)
    return {r.rule_code for r in rules}


def run_validation(
    table_type: str,
    data: List[Dict[str, Any]],
    table_type_name: str = "",
) -> IssueCollection:
    """
    执行规则校验。

    Args:
        table_type: 表格类型 (activist / development / probationary)
        data: 规范化后的数据
        table_type_name: 表格类型中文名

    Returns:
        IssueCollection
    """
    enabled_rules = get_enabled_rule_codes(table_type)
    collection = IssueCollection()

    if table_type == "activist":
        issues = validate_activist(data, enabled_rules, table_type_name)
    elif table_type == "development":
        issues = validate_development(data, enabled_rules, table_type_name)
    elif table_type == "probationary":
        issues = validate_probationary(data, enabled_rules, table_type_name)
    elif table_type == "full_member":
        issues = validate_full_member(data, enabled_rules, table_type_name)
    else:
        return collection

    for issue in issues:
        collection.add(issue)

    return collection
