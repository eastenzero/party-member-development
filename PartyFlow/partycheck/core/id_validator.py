"""
id_validator.py — 身份证校验模块

提供 18 位身份证号的格式校验、校验位验证、出生日期提取和比对。
"""

import re
from datetime import date
from typing import Optional, Tuple, List
from dataclasses import dataclass


# 校验位权重因子
WEIGHT_FACTORS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
# 校验位对应值
CHECK_CODES = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']


@dataclass
class IDValidationResult:
    """身份证校验结果"""
    is_valid: bool  # 格式是否合法
    id_number: str  # 原始身份证号
    birth_date: Optional[date] = None  # 从身份证中提取的出生日期
    gender: Optional[str] = None  # 根据身份证判断的性别
    errors: List[str] = None  # 错误列表

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


def validate_id_number(id_number: str) -> IDValidationResult:
    """
    校验 18 位身份证号。

    校验内容：
    1. 长度是否为 18 位
    2. 前 17 位是否为数字
    3. 校验位是否正确
    4. 出生日期是否合法

    Returns:
        IDValidationResult
    """
    result = IDValidationResult(is_valid=True, id_number=id_number)

    if not id_number or not isinstance(id_number, str):
        result.is_valid = False
        result.errors.append("身份证号为空")
        return result

    # 清洗: 去空格, X 转大写
    id_number = id_number.strip().replace(' ', '').upper()
    result.id_number = id_number

    # 长度校验
    if len(id_number) != 18:
        result.is_valid = False
        result.errors.append(f"身份证号长度应为18位，当前为{len(id_number)}位")
        return result

    # 前 17 位必须是数字
    if not id_number[:17].isdigit():
        result.is_valid = False
        result.errors.append("身份证号前17位应全部为数字")
        return result

    # 第 18 位必须是数字或 X
    if id_number[17] not in '0123456789X':
        result.is_valid = False
        result.errors.append("身份证号第18位应为数字或X")
        return result

    # 校验位计算
    total = sum(int(id_number[i]) * WEIGHT_FACTORS[i] for i in range(17))
    expected_check = CHECK_CODES[total % 11]
    if id_number[17] != expected_check:
        result.is_valid = False
        result.errors.append(f"身份证校验位错误，期望第18位为 {expected_check}，实际为 {id_number[17]}")

    # 提取出生日期
    birth_str = id_number[6:14]
    try:
        year = int(birth_str[:4])
        month = int(birth_str[4:6])
        day = int(birth_str[6:8])
        result.birth_date = date(year, month, day)
    except (ValueError, OverflowError):
        result.is_valid = False
        result.errors.append(f"身份证号中的出生日期无效: {birth_str}")

    # 提取性别（第 17 位奇数为男，偶数为女）
    gender_code = int(id_number[16])
    result.gender = "男" if gender_code % 2 == 1 else "女"

    return result


def extract_birth_date(id_number: str) -> Optional[date]:
    """从身份证号中提取出生日期"""
    if not id_number or len(str(id_number).strip()) < 14:
        return None
    id_number = str(id_number).strip()
    try:
        birth_str = id_number[6:14]
        return date(int(birth_str[:4]), int(birth_str[4:6]), int(birth_str[6:8]))
    except (ValueError, IndexError):
        return None


def check_birth_date_match(id_number: str, stated_birth_date: Optional[date]) -> Tuple[bool, str]:
    """
    检查身份证号中的出生日期与填写的出生日期是否一致。

    Returns:
        (是否一致, 说明)
    """
    if stated_birth_date is None:
        return True, "未填写出生日期，无法比对"

    extracted = extract_birth_date(id_number)
    if extracted is None:
        return False, "无法从身份证号提取出生日期"

    if extracted == stated_birth_date:
        return True, "出生日期一致"
    else:
        return False, f"身份证出生日期为 {extracted}，但表中填写为 {stated_birth_date}"
