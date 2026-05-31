"""
reader.py — Excel 读取模块

读取 .xlsx 文件，提取表头和数据行，返回结构化列表。
支持自动识别合并单元格中的标题和表头。
"""

import openpyxl
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class ExcelReadResult:
    """Excel 读取结果"""
    success: bool = True
    title_text: str = ""  # 第一行标题
    headers: List[str] = field(default_factory=list)  # 主表头
    sub_headers: List[str] = field(default_factory=list)  # 子表头（如有）
    data: List[Dict[str, Any]] = field(default_factory=list)  # 数据行
    raw_rows: List[List[Any]] = field(default_factory=list)  # 原始行数据
    sheet_name: str = ""
    total_rows: int = 0
    total_cols: int = 0
    message: str = ""


def read_excel(
    file_path: str,
    header_row: int = 3,
    data_start_row: int = 5,
    sub_header_row: Optional[int] = None,
    sheet_name: Optional[str] = None,
) -> ExcelReadResult:
    """
    读取 Excel 文件。

    Args:
        file_path: 文件路径
        header_row: 表头所在行号（1-indexed）
        data_start_row: 数据起始行号（1-indexed）
        sub_header_row: 子表头行号（如发展对象表的票数子列）
        sheet_name: 指定工作表名（不指定则用第一个）

    Returns:
        ExcelReadResult
    """
    result = ExcelReadResult()

    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
    except Exception as e:
        result.success = False
        result.message = f"无法打开文件: {str(e)}"
        return result

    # 选择工作表
    if sheet_name and sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
    else:
        ws = wb.active
        if ws is None:
            ws = wb[wb.sheetnames[0]]

    result.sheet_name = ws.title
    result.total_rows = ws.max_row
    result.total_cols = ws.max_column

    # 读取标题（第1行）
    title_val = ws.cell(1, 1).value
    if title_val:
        result.title_text = str(title_val).strip().replace('\n', ' ')

    # 读取主表头
    headers = []
    for col in range(1, ws.max_column + 1):
        val = ws.cell(header_row, col).value
        if val is not None:
            headers.append(str(val).strip())
        else:
            headers.append(None)
    result.headers = headers

    # 读取子表头（如果有）
    if sub_header_row:
        sub_headers = []
        for col in range(1, ws.max_column + 1):
            val = ws.cell(sub_header_row, col).value
            if val is not None:
                sub_headers.append(str(val).strip())
            else:
                sub_headers.append(None)
        result.sub_headers = sub_headers

    # 构建最终的列名列表
    # 策略: 如果主表头有值用主表头，否则用子表头
    final_headers = []
    for i in range(len(headers)):
        h = headers[i]
        if h and h != "校验":
            final_headers.append(h)
        elif sub_header_row and i < len(result.sub_headers) and result.sub_headers[i]:
            final_headers.append(result.sub_headers[i])
        else:
            final_headers.append(f"_col_{i+1}")

    # 确定有效数据列数（只看有标题的列，排除校验列和内部列）
    valid_col_count = sum(1 for h in final_headers
                         if h and not h.startswith("_col_") and h != "校验")

    # 读取数据行
    data = []
    for row_num in range(data_start_row, ws.max_row + 1):
        row_data = {}
        has_data = False

        for col_idx in range(min(len(final_headers), ws.max_column)):
            col_num = col_idx + 1
            val = ws.cell(row_num, col_num).value
            col_name = final_headers[col_idx]

            # 跳过校验列和内部列
            if col_name.startswith("_col_") or col_name == "校验":
                continue

            # 跳过 Excel 错误值
            if isinstance(val, str) and val.startswith("#"):
                val = None

            row_data[col_name] = val
            if val is not None:
                val_str = str(val).strip()
                # 排除纯 0 值和空值（公式列经常返回 0）
                if val_str and val_str not in ('None', '0', '0.0', ''):
                    has_data = True

        if has_data:
            data.append(row_data)

    result.data = data
    result.message = f"成功读取 {len(data)} 行数据"

    wb.close()
    return result


def auto_detect_and_read(file_path: str) -> ExcelReadResult:
    """
    自动检测表格结构并读取。
    先用默认参数尝试读取，如果标题识别成功则根据模板配置调整。
    """
    # 首先只读前几行来判断结构
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
    except Exception as e:
        return ExcelReadResult(success=False, message=f"无法打开文件: {str(e)}")

    ws = wb.active
    if ws is None:
        ws = wb[wb.sheetnames[0]]

    # 读标题
    title = ""
    title_val = ws.cell(1, 1).value
    if title_val:
        title = str(title_val).strip()

    wb.close()

    # 根据标题判断表格类型并设置参数
    if "发展对象" in title:
        # 发展对象表有子表头
        return read_excel(file_path, header_row=3, data_start_row=6, sub_header_row=4)
    elif "预备党员" in title:
        return read_excel(file_path, header_row=3, data_start_row=5)
    elif "积极分子" in title:
        return read_excel(file_path, header_row=3, data_start_row=5)
    else:
        # 默认参数
        return read_excel(file_path, header_row=3, data_start_row=5)
