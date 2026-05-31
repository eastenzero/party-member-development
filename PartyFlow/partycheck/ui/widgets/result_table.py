"""
result_table.py — 可高亮、可筛选的数据表格组件

用于展示校验结果、问题清单等带异常标注的数据表格。
"""

from PySide6.QtWidgets import (
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QBrush
from typing import List, Dict, Any, Optional, Set


# 异常高亮颜色
SEVERITY_COLORS = {
    "严重错误": QColor("#fecaca"),   # 红
    "一般错误": QColor("#fde68a"),   # 黄
    "风险提示": QColor("#bfdbfe"),   # 蓝
}

SEVERITY_TEXT_COLORS = {
    "严重错误": QColor("#0f172a"),
    "一般错误": QColor("#0f172a"),
    "风险提示": QColor("#0f172a"),
}


class ResultTable(QTableWidget):
    """可高亮、可筛选的数据表格"""

    row_clicked = Signal(int)  # 点击行号

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.horizontalHeader().setMinimumSectionSize(60)
        self.setSortingEnabled(True)

        self.cellClicked.connect(lambda row, _: self.row_clicked.emit(row))

        self._issue_cells: Set[tuple] = set()  # (row, col) 有异常的单元格

    def load_data(
        self,
        data: List[Dict[str, Any]],
        columns: Optional[List[str]] = None,
        issues: Optional[list] = None,
    ):
        """
        加载数据到表格。

        Args:
            data: 数据列表
            columns: 显示的列名列表（可选，默认全部）
            issues: 异常列表（用于高亮）
        """
        self.setSortingEnabled(False)
        self.clearContents()
        self._issue_cells.clear()

        if not data:
            self.setRowCount(0)
            self.setColumnCount(0)
            return

        # 确定列
        if columns:
            cols = columns
        else:
            cols = []
            for row in data:
                for k in row.keys():
                    if k not in cols and not k.startswith("_"):
                        cols.append(k)

        self.setColumnCount(len(cols))
        self.setHorizontalHeaderLabels(cols)
        self.setRowCount(len(data))

        # 构建异常索引: (row_index, field_name) -> severity
        issue_map = {}
        issue_rows = set()
        if issues:
            for issue in issues:
                key = (issue.row_index, issue.field_name)
                issue_map[key] = issue.severity
                issue_rows.add(issue.row_index)

        # 填充数据
        for r, row in enumerate(data):
            data_row_index = r + 1  # 数据行号从 1 开始
            for c, col_name in enumerate(cols):
                value = row.get(col_name, "")
                if value is None:
                    value = ""
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

                # 检查该单元格是否有异常
                issue_key = (data_row_index, col_name)
                if issue_key in issue_map:
                    severity = issue_map[issue_key]
                    bg = SEVERITY_COLORS.get(severity, QColor("#ffffff"))
                    fg = SEVERITY_TEXT_COLORS.get(severity, QColor("#000000"))
                    item.setBackground(QBrush(bg))
                    item.setForeground(QBrush(fg))
                    self._issue_cells.add((r, c))
                elif data_row_index in issue_rows:
                    # 该行有异常，整行淡色标记
                    item.setBackground(QBrush(QColor("#fef2f2")))

                self.setItem(r, c, item)

        self.setSortingEnabled(True)

        # 自动调整列宽
        for c in range(min(len(cols), 5)):
            self.resizeColumnToContents(c)

    def highlight_row(self, row: int, color: QColor = QColor("#dbeafe")):
        """高亮指定行"""
        for c in range(self.columnCount()):
            item = self.item(row, c)
            if item and (row, c) not in self._issue_cells:
                item.setBackground(QBrush(color))

    def filter_by_severity(self, severity: Optional[str], issues: list):
        """按异常级别筛选显示行"""
        if not severity:
            # 显示所有行
            for r in range(self.rowCount()):
                self.setRowHidden(r, False)
            return

        visible_rows = set()
        for issue in issues:
            if issue.severity == severity:
                visible_rows.add(issue.row_index - 1)  # 转0-indexed

        for r in range(self.rowCount()):
            self.setRowHidden(r, r not in visible_rows)
