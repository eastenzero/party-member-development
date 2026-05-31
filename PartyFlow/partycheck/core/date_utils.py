"""
date_utils.py — 日期工具模块

提供日期解析、格式化、比较和间隔计算功能。
支持 10+ 种常见日期写法的识别和统一。
"""

import re
from datetime import datetime, date, timedelta
from typing import Optional, Union


# 支持的日期格式列表（按优先级排序）
DATE_FORMATS = [
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%Y.%m.%d",
    "%Y年%m月%d日",
    "%Y-%m-%d %H:%M:%S",
    "%Y/%m/%d %H:%M:%S",
    "%Y.%m.%d %H:%M:%S",
    "%Y%m%d",
    "%y-%m-%d",
    "%y/%m/%d",
    "%y.%m.%d",
]


def parse_date(value) -> Optional[date]:
    """
    将各种格式的日期值解析为 date 对象。

    支持:
    - datetime 对象
    - date 对象
    - 字符串（多种格式）
    - 数字时间戳

    Returns:
        date 对象，解析失败返回 None
    """
    if value is None:
        return None

    # 已经是 datetime 或 date
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value

    # 转字符串并清洗
    text = str(value).strip()
    if not text:
        return None

    # 去除多余空格
    text = re.sub(r'\s+', ' ', text)
    # 去除日期分隔符周围的空格: "2023 / 10 / 24" -> "2023/10/24"
    text = re.sub(r'\s*/\s*', '/', text)
    text = re.sub(r'\s*-\s*', '-', text)
    text = re.sub(r'\s*\.\s*', '.', text)

    # 尝试各种格式解析
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue

    # 尝试纯数字日期: "20231024"
    if re.match(r'^\d{8}$', text):
        try:
            return datetime.strptime(text, "%Y%m%d").date()
        except ValueError:
            pass

    # 尝试 6 位数字: "231024" -> 2023-10-24
    if re.match(r'^\d{6}$', text):
        try:
            return datetime.strptime(text, "%y%m%d").date()
        except ValueError:
            pass

    return None


def format_date(d: Optional[date], fmt: str = "%Y-%m-%d") -> str:
    """将 date 对象格式化为标准字符串"""
    if d is None:
        return ""
    return d.strftime(fmt)


def date_diff_days(start: Optional[date], end: Optional[date]) -> Optional[int]:
    """计算两个日期之间的天数差"""
    if start is None or end is None:
        return None
    return (end - start).days


def date_diff_months(start: Optional[date], end: Optional[date]) -> Optional[int]:
    """计算两个日期之间的月数差（粗略计算）"""
    if start is None or end is None:
        return None
    return (end.year - start.year) * 12 + (end.month - start.month)


def date_diff_years(start: Optional[date], end: Optional[date]) -> Optional[float]:
    """计算两个日期之间的年数差"""
    if start is None or end is None:
        return None
    days = (end - start).days
    return days / 365.25


def calculate_age(birth_date: Optional[date], reference_date: Optional[date] = None) -> Optional[int]:
    """
    计算年龄（周岁）。

    Args:
        birth_date: 出生日期
        reference_date: 参考日期（默认为今天）

    Returns:
        周岁年龄
    """
    if birth_date is None:
        return None
    if reference_date is None:
        reference_date = date.today()

    age = reference_date.year - birth_date.year
    # 如果还没到生日，减一岁
    if (reference_date.month, reference_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


def is_at_least_n_years(start: Optional[date], end: Optional[date], n: float) -> Optional[bool]:
    """判断 start 到 end 是否至少满 n 年"""
    if start is None or end is None:
        return None
    diff = date_diff_years(start, end)
    return diff >= n


def is_at_least_n_months(start: Optional[date], end: Optional[date], n: int) -> Optional[bool]:
    """判断 start 到 end 是否至少满 n 个月"""
    if start is None or end is None:
        return None
    diff = date_diff_months(start, end)
    return diff >= n


def is_within_n_months(start: Optional[date], end: Optional[date], n: int) -> Optional[bool]:
    """判断 start 到 end 是否在 n 个月以内"""
    if start is None or end is None:
        return None
    diff = date_diff_months(start, end)
    return 0 <= diff <= n


def is_within_n_days(start: Optional[date], end: Optional[date], n: int) -> Optional[bool]:
    """判断 start 到 end 是否在 n 天以内"""
    if start is None or end is None:
        return None
    diff = date_diff_days(start, end)
    return 0 <= diff <= n
