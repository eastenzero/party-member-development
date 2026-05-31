"""
normalizer.py — 字段规范化模块

对导入数据进行清洗和格式统一，包括：
- 日期格式统一
- 文本清洗（去空格、全角转半角、空值识别）
- 数值类型修正
"""

import re
import unicodedata
from typing import Any, Optional, List, Dict, Tuple
from dataclasses import dataclass, field
from datetime import date, datetime

from core.date_utils import parse_date, format_date


@dataclass
class NormalizationRecord:
    """单次规范化修正记录"""
    row_index: int
    field_name: str
    original_value: Any
    normalized_value: Any
    action: str  # 修正操作描述


@dataclass
class NormalizationResult:
    """规范化处理结果"""
    data: List[Dict[str, Any]]  # 规范化后的数据
    records: List[NormalizationRecord] = field(default_factory=list)  # 修正记录
    field_fix_count: int = 0  # 修正字段总数


# 全角转半角映射
def full_to_half(text: str) -> str:
    """全角字符转半角"""
    result = []
    for char in text:
        code = ord(char)
        # 全角空格
        if code == 0x3000:
            result.append(' ')
        # 其他全角字符
        elif 0xFF01 <= code <= 0xFF5E:
            result.append(chr(code - 0xFEE0))
        else:
            result.append(char)
    return ''.join(result)


def clean_text(value: Any) -> Optional[str]:
    """
    文本字段清洗：
    1. 去前后空格
    2. 去多余内部空格
    3. 全角转半角
    4. 空字符串识别为 None
    """
    if value is None:
        return None

    text = str(value).strip()

    if not text or text.lower() in ('none', 'null', 'nan', 'n/a', '-', '——', '/'):
        return None

    # 全角转半角
    text = full_to_half(text)

    # 去多余内部空格（保留单个空格）
    text = re.sub(r'\s+', ' ', text)

    # 去前后空格
    text = text.strip()

    return text if text else None


def normalize_date_field(value: Any) -> Tuple[Optional[str], Optional[date]]:
    """
    日期字段规范化。

    Returns:
        (格式化后的字符串, date对象)
    """
    if value is None:
        return None, None

    d = parse_date(value)
    if d is None:
        return str(value).strip() if value else None, None

    return format_date(d), d


def normalize_number(value: Any) -> Optional[int]:
    """
    数值字段规范化。
    将文本数字转为整数，检测非法值。
    """
    if value is None:
        return None

    if isinstance(value, (int, float)):
        if isinstance(value, float) and value != int(value):
            return None  # 非整数
        return int(value)

    text = str(value).strip()
    text = full_to_half(text)

    if not text:
        return None

    # 尝试转整数
    try:
        return int(float(text))
    except (ValueError, OverflowError):
        return None


# 日期类字段名列表
DATE_FIELDS = {
    "出生年月日", "出生日期", "入党申请书时间", "入党申请书时间(年月日)",
    "入党申请书时间（年月日）", "确定为入党积极分子时间", "确定为入党积极分子时间(年月日)",
    "确定为入党积极分子时间（年月日）", "确定为发展对象时间", "确定为发展对象时间(年月日)",
    "确定为发展对象时间（年月日）", "入党时间", "入党时间(年月日)", "入党时间（年月日）",
}

# 数值类字段名列表
NUMBER_FIELDS = {
    "序号", "党校培训成绩", "总人数", "总 人 数", "党员数", "投票人数",
    "赞成票数", "反对票数", "弃权票数", "学习成绩名次", "综合测评名次",
}

# 文本类字段名列表（需要清洗但不做类型转换的）
TEXT_FIELDS = {
    "姓名", "性别", "民族", "籍贯", "专业", "年级", "班级",
    "本科/硕士研究生/博士研究生", "学历", "职务", "所属支部", "所属党支部",
    "身份证号", "入党志愿书编号", "手机号码", "获奖情况", "备注",
}


def normalize_row(row: Dict[str, Any], row_index: int) -> Tuple[Dict[str, Any], List[NormalizationRecord]]:
    """
    对单行数据进行规范化处理。

    Args:
        row: 原始数据行（字段名→值）
        row_index: 行号

    Returns:
        (规范化后的数据行, 修正记录列表)
    """
    normalized = {}
    records = []

    for field_name, value in row.items():
        original = value

        if field_name in DATE_FIELDS:
            # 日期字段
            formatted, date_obj = normalize_date_field(value)
            normalized[field_name] = formatted
            # 额外存储 date 对象方便后续校验
            normalized[f"_date_{field_name}"] = date_obj
            if formatted != str(original).strip() if original else formatted is not None:
                if original is not None:
                    records.append(NormalizationRecord(
                        row_index=row_index,
                        field_name=field_name,
                        original_value=original,
                        normalized_value=formatted,
                        action="日期格式统一"
                    ))
        elif field_name in NUMBER_FIELDS:
            # 数值字段
            num = normalize_number(value)
            normalized[field_name] = num
            if num is not None and str(num) != str(original).strip() if original else False:
                records.append(NormalizationRecord(
                    row_index=row_index,
                    field_name=field_name,
                    original_value=original,
                    normalized_value=num,
                    action="数值类型修正"
                ))
        else:
            # 文本字段
            cleaned = clean_text(value)
            normalized[field_name] = cleaned
            if cleaned != (str(original).strip() if original else None):
                if original is not None and cleaned != original:
                    records.append(NormalizationRecord(
                        row_index=row_index,
                        field_name=field_name,
                        original_value=original,
                        normalized_value=cleaned,
                        action="文本清洗"
                    ))

    return normalized, records


def normalize_data(data: List[Dict[str, Any]]) -> NormalizationResult:
    """
    对完整数据集进行规范化处理。

    Args:
        data: 原始数据列表

    Returns:
        NormalizationResult
    """
    result = NormalizationResult(data=[])

    for i, row in enumerate(data):
        normalized_row, records = normalize_row(row, i + 1)
        result.data.append(normalized_row)
        result.records.extend(records)

    result.field_fix_count = len(result.records)
    return result
