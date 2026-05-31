"""
fix_preview_dialog.py — 一键修正预览对话框

展示修正前 vs 修正后的对比，确认后执行修正。
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from typing import List, Dict, Any


class FixPreviewDialog(QDialog):
    """修正预览对话框"""

    def __init__(self, fix_items: List[Dict[str, Any]], parent=None):
        """
        Args:
            fix_items: 可修正项列表，每项包含:
                - row_index: 行号
                - person_name: 姓名
                - field_name: 字段名
                - original_value: 原始值
                - fixed_value: 修正后的值
                - fix_type: 修正类型描述
        """
        super().__init__(parent)
        self.fix_items = fix_items
        self.accepted_fixes = False
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("一键修正预览")
        self.setMinimumSize(800, 500)
        self.resize(900, 560)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        # 标题
        title = QLabel(f"🔧 共检测到 {len(self.fix_items)} 处可自动修正的格式问题")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #0f172a;")
        layout.addWidget(title)

        hint = QLabel("以下是修正前后的对比预览，确认无误后点击「确认修正」：")
        hint.setStyleSheet("font-size: 13px; color: #64748b;")
        layout.addWidget(hint)

        # 对比表格
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "行号", "姓名", "字段", "修正类型", "修正前", "修正后"
        ])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(1, 80)
        self.table.setColumnWidth(2, 120)
        self.table.setColumnWidth(3, 120)
        self.table.setColumnWidth(4, 180)

        self.table.setRowCount(len(self.fix_items))
        for row, item in enumerate(self.fix_items):
            self.table.setItem(row, 0, QTableWidgetItem(str(item.get("row_index", ""))))
            self.table.setItem(row, 1, QTableWidgetItem(str(item.get("person_name", ""))))
            self.table.setItem(row, 2, QTableWidgetItem(str(item.get("field_name", ""))))
            self.table.setItem(row, 3, QTableWidgetItem(str(item.get("fix_type", ""))))

            # 修正前 — 红色底 + 深色文字
            before_item = QTableWidgetItem(str(item.get("original_value", "")))
            before_item.setBackground(QBrush(QColor("#fef2f2")))
            before_item.setForeground(QBrush(QColor("#0f172a")))
            self.table.setItem(row, 4, before_item)

            # 修正后 — 绿色底 + 深色文字
            after_item = QTableWidgetItem(str(item.get("fixed_value", "")))
            after_item.setBackground(QBrush(QColor("#dcfce7")))
            after_item.setForeground(QBrush(QColor("#0f172a")))
            self.table.setItem(row, 5, after_item)

        layout.addWidget(self.table, 1)

        # 按钮
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        btn_cancel = QPushButton("取消")
        btn_cancel.setObjectName("secondary_btn")
        btn_cancel.setFixedWidth(100)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        btn_confirm = QPushButton(f"✅ 确认修正 ({len(self.fix_items)} 处)")
        btn_confirm.setObjectName("primary_btn")
        btn_confirm.setFixedWidth(180)
        btn_confirm.clicked.connect(self._on_confirm)
        btn_row.addWidget(btn_confirm)

        layout.addLayout(btn_row)

    def _on_confirm(self):
        self.accepted_fixes = True
        self.accept()
