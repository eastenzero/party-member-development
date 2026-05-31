"""
field_mapper.py — 字段映射模块

将常见的非标准列名映射为标准字段名。
支持从配置文件加载别名映射。
"""

import json
import os
from typing import Dict, List, Tuple, Optional


CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "infra", "config")


def load_aliases() -> Dict[str, str]:
    """加载字段别名映射"""
    config_path = os.path.join(CONFIG_DIR, "field_aliases.json")
    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("field_aliases", {})


def map_field_name(field_name: str, aliases: Optional[Dict[str, str]] = None) -> str:
    """
    将字段名映射为标准名。

    Args:
        field_name: 原始字段名
        aliases: 别名映射字典（不传则从文件加载）

    Returns:
        标准字段名
    """
    if not field_name:
        return field_name

    field_name = str(field_name).strip()

    if aliases is None:
        aliases = load_aliases()

    # 精确匹配
    if field_name in aliases:
        return aliases[field_name]

    # 去掉括号差异后匹配
    normalized = field_name.replace("（", "(").replace("）", ")")
    if normalized in aliases:
        return aliases[normalized]

    return field_name


def map_headers(headers: List[str]) -> Tuple[List[str], Dict[str, str], List[str]]:
    """
    批量映射表头。

    Args:
        headers: 原始表头列表

    Returns:
        (映射后的表头列表, 映射记录{原名→新名}, 无法识别的字段列表)
    """
    aliases = load_aliases()
    mapped = []
    mapping_log = {}
    unrecognized = []

    for h in headers:
        if not h:
            mapped.append(h)
            continue

        original = str(h).strip()
        standard = map_field_name(original, aliases)

        mapped.append(standard)

        if standard != original:
            mapping_log[original] = standard
        # 无法识别的字段不做判断，交给 template_detector

    return mapped, mapping_log, unrecognized
