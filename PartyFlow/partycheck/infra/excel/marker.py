"""
marker.py — Excel 异常标记模块

对异常单元格进行颜色标记（红色=严重、黄色=一般、蓝色=风险）。
"""

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.comments import Comment
from typing import List, Dict, Any, Optional

from core.issue_builder import Issue, IssueSeverity


# 异常级别对应的填充色
SEVERITY_FILLS = {
    IssueSeverity.CRITICAL: PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid"),
    IssueSeverity.WARNING: PatternFill(start_color="FFD93D", end_color="FFD93D", fill_type="solid"),
    IssueSeverity.INFO: PatternFill(start_color="6BC5F7", end_color="6BC5F7", fill_type="solid"),
    "严重错误": PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid"),
    "一般错误": PatternFill(start_color="FFD93D", end_color="FFD93D", fill_type="solid"),
    "风险提示": PatternFill(start_color="6BC5F7", end_color="6BC5F7", fill_type="solid"),
}

HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
DATA_FONT = Font(name="微软雅黑", size=10)
THIN_BORDER = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin'),
)


def write_marked_excel(
    data: List[Dict[str, Any]],
    issues: List[Issue],
    file_path: str,
    title: str = "",
    columns: Optional[List[str]] = None,
) -> bool:
    """
    将数据和异常标记写入 Excel 文件。

    Args:
        data: 数据列表
        issues: 异常列表
        file_path: 输出文件路径
        title: 表格标题
        columns: 指定输出列

    Returns:
        是否成功
    """
    if not data:
        return False

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "校验结果"

    # 确定列
    if columns is None:
        columns = []
        seen = set()
        for row in data:
            for k in row.keys():
                if k not in seen and not k.startswith("_"):
                    columns.append(k)
                    seen.add(k)

    # 建立列名到列索引的映射
    col_map = {name: idx + 1 for idx, name in enumerate(columns)}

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
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    # 写数据
    for row_idx, row_data in enumerate(data):
        excel_row = start_row + 1 + row_idx
        for col_idx, col_name in enumerate(columns, 1):
            val = row_data.get(col_name, "")
            if val is None:
                val = ""
            cell = ws.cell(excel_row, col_idx, val)
            cell.font = DATA_FONT
            cell.border = THIN_BORDER

    # 构建异常索引: {(data_row_index, field_name) -> [issues]}
    issue_map: Dict[tuple, List[Issue]] = {}
    for issue in issues:
        key = (issue.row_index - 1, issue.field_name)  # row_index 是 1-based，data 是 0-based
        if key not in issue_map:
            issue_map[key] = []
        issue_map[key].append(issue)

    # 标记异常单元格
    for (data_row_idx, field_name), field_issues in issue_map.items():
        if field_name not in col_map:
            continue
        col_idx = col_map[field_name]
        excel_row = start_row + 1 + data_row_idx

        # 使用最严重的级别决定颜色
        severities = [i.severity for i in field_issues]
        if IssueSeverity.CRITICAL in severities or "严重错误" in severities:
            fill = SEVERITY_FILLS.get(IssueSeverity.CRITICAL)
        elif IssueSeverity.WARNING in severities or "一般错误" in severities:
            fill = SEVERITY_FILLS.get(IssueSeverity.WARNING)
        else:
            fill = SEVERITY_FILLS.get(IssueSeverity.INFO)

        cell = ws.cell(excel_row, col_idx)
        if fill:
            cell.fill = fill

        # 添加批注说明异常原因
        comment_text = "\n".join(
            f"[{i.severity}] {i.message}" for i in field_issues
        )
        cell.comment = Comment(comment_text, "党务智检")

    # 自动列宽
    for col_idx, col_name in enumerate(columns, 1):
        max_len = len(col_name) * 2
        for row_data in data[:50]:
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
