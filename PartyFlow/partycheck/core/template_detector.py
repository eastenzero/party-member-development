"""
template_detector.py — 模板识别模块

负责判断导入的 Excel 文件属于哪种备案表类型，
并检测字段完整性和模板兼容性。
"""

import json
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field


CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "infra", "config")


@dataclass
class DetectionResult:
    """模板识别结果"""
    table_type: Optional[str] = None  # activist / development / probationary
    table_name: str = ""  # 中文名
    confidence: float = 0.0  # 匹配置信度 0-1
    matched_fields: List[str] = field(default_factory=list)
    missing_fields: List[str] = field(default_factory=list)
    extra_fields: List[str] = field(default_factory=list)
    abnormal_columns: List[str] = field(default_factory=list)
    header_row: int = 0
    data_start_row: int = 0
    sub_header_row: Optional[int] = None
    is_compatible: bool = False
    message: str = ""


def load_field_mapping() -> Dict:
    """加载字段映射配置"""
    config_path = os.path.join(CONFIG_DIR, "field_mapping.json")
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def detect_by_title(title_text: str, mapping: Dict) -> Optional[str]:
    """通过标题行文本判断表格类型"""
    if not title_text:
        return None

    for table_type, config in mapping.items():
        for keyword in config.get("title_keywords", []):
            if keyword in title_text:
                return table_type
    return None


def detect_by_headers(headers: List[str], mapping: Dict) -> Tuple[Optional[str], float]:
    """
    通过表头字段匹配判断表格类型。

    Returns:
        (表格类型, 匹配置信度)
    """
    if not headers:
        return None, 0.0

    best_type = None
    best_score = 0.0

    # 清洗表头
    clean_headers = set()
    for h in headers:
        if h:
            clean_headers.add(str(h).strip())

    for table_type, config in mapping.items():
        standard = set(config["standard_fields"])
        matched = clean_headers & standard
        if standard:
            score = len(matched) / len(standard)
        else:
            score = 0.0
        if score > best_score:
            best_score = score
            best_type = table_type

    return best_type, best_score


def detect_template(title_text: str, headers: List[str],
                    sub_headers: Optional[List[str]] = None) -> DetectionResult:
    """
    综合识别表格模板类型。

    Args:
        title_text: 第一行标题文本
        headers: 表头字段列表
        sub_headers: 子表头字段列表（发展对象表的票数子列）

    Returns:
        DetectionResult
    """
    result = DetectionResult()
    mapping = load_field_mapping()

    # 1. 先通过标题判断
    type_by_title = detect_by_title(title_text, mapping)

    # 2. 再通过表头判断
    type_by_headers, confidence = detect_by_headers(headers, mapping)

    # 3. 综合判断
    if type_by_title and type_by_headers and type_by_title == type_by_headers:
        result.table_type = type_by_title
        result.confidence = min(confidence + 0.2, 1.0)
    elif type_by_title:
        result.table_type = type_by_title
        result.confidence = 0.7
    elif type_by_headers and confidence >= 0.3:
        result.table_type = type_by_headers
        result.confidence = confidence
    else:
        result.is_compatible = False
        result.message = "无法识别表格类型，请确认是否为支持的备案表模板"
        return result

    # 4. 获取模板配置
    config = mapping[result.table_type]
    result.table_name = config["name"]
    result.header_row = config.get("header_row", 3)
    result.data_start_row = config.get("data_start_row", 5)
    result.sub_header_row = config.get("sub_header_row")

    # 5. 计算字段匹配详情
    standard_set = set(config["standard_fields"])
    clean_headers = set()
    for h in headers:
        if h:
            clean_headers.add(str(h).strip())

    # 合并子表头
    if sub_headers:
        for h in sub_headers:
            if h:
                clean_headers.add(str(h).strip())

    result.matched_fields = sorted(list(clean_headers & standard_set))
    result.missing_fields = sorted(list(standard_set - clean_headers))
    result.extra_fields = sorted(list(clean_headers - standard_set - {"校验", ""}))

    # 6. 判断兼容性
    required_set = set(config.get("required_fields", []))
    missing_required = required_set - clean_headers
    if missing_required:
        result.is_compatible = False
        result.message = f"缺少必要字段: {', '.join(sorted(missing_required))}"
    else:
        result.is_compatible = True
        if result.missing_fields:
            result.message = f"识别为{result.table_name}，但缺少以下可选字段: {', '.join(result.missing_fields)}"
        else:
            result.message = f"识别为{result.table_name}，模板完全匹配"

    return result
