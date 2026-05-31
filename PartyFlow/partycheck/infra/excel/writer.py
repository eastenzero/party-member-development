"""
writer.py — Excel 写入模块

将规范化后的数据写回 .xlsx 文件。
"""

import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from typing import List, Dict, Any, Optional


# 默认样式
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
DATA_FONT = Font(name="微软雅黑", size=10)
THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin'),
)
CENTER_ALIGN = Alignment(horizontal='center', vertical='center', wrap_text=True)


def write_data_to_excel(
    data: List[Dict[str, Any]],
    file_path: str,
    title: str = "",
    columns: Optional[List[str]] = None,
    sheet_name: str = "Sheet1",
) -> bool:
    """
    将数据写入 Excel 文件。

    Args:
        data: 数据列表
        file_path: 输出文件路径
        title: 表格标题（可选）
        columns: 指定输出的列（不指定则自动从数据中提取）
        sheet_name: 工作表名

    Returns:
        是否成功
    """
    if not data:
        return False

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name

    # 确定列
    if columns is None:
        columns = []
        seen = set()
        for row in data:
            for k in row.keys():
                if k not in seen and not k.startswith("_"):
                    columns.append(k)
                    seen.add(k)

    start_row = 1

    # 写标题
    if title:
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(columns))
        cell = ws.cell(1, 1, title)
        cell.font = Font(name="微软雅黑", size=14, bold=True)
        cell.alignment = Alignment(horizontal='center', vertical='center')
        start_row = 2

    # 写表头
    for col_idx, col_name in enumerate(columns, 1):
        cell = ws.cell(start_row, col_idx, col_name)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.border = THIN_BORDER
        cell.alignment = CENTER_ALIGN

    # 写数据
    for row_idx, row_data in enumerate(data, start_row + 1):
        for col_idx, col_name in enumerate(columns, 1):
            val = row_data.get(col_name, "")
            if val is None:
                val = ""
            cell = ws.cell(row_idx, col_idx, val)
            cell.font = DATA_FONT
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical='center', wrap_text=True)

    # 自动调整列宽
    for col_idx, col_name in enumerate(columns, 1):
        max_len = len(col_name) * 2  # 中文字符宽度
        for row_data in data[:50]:  # 只检查前50行
            val = str(row_data.get(col_name, ""))
            max_len = max(max_len, len(val) * 1.2)
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = min(max_len + 2, 40)

    try:
        wb.save(file_path)
        return True
    except Exception as e:
        print(f"保存失败: {e}")
        return False
    finally:
        wb.close()
