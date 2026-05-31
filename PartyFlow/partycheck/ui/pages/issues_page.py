"""
issues_page.py — 问题清单页

以列表形式展示所有异常记录，支持按人/班级/学院分组查看和导出。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QComboBox, QTreeWidget, QTreeWidgetItem,
    QHeaderView, QFileDialog, QScrollArea, QLineEdit,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from ui.widgets.message_panel import MessagePanel
from ui.widgets.stat_card import StatCard


SEVERITY_COLORS = {
    "严重错误": QColor("#fecaca"),
    "一般错误": QColor("#fde68a"),
    "风险提示": QColor("#bfdbfe"),
}


class IssuesPage(QWidget):
    """问题清单页面"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._val_result = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # 标题
        header = QLabel("📝 问题清单")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("查看所有异常记录，支持分组查看和导出")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # 消息
        self.message = MessagePanel()
        layout.addWidget(self.message)

        # 统计
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        self.card_total = StatCard("异常总数", "0", "⚠️", "red")
        self.card_critical = StatCard("严重错误", "0", "🔴", "red")
        self.card_warning = StatCard("一般错误", "0", "🟡", "amber")
        self.card_info = StatCard("风险提示", "0", "🔵", "blue")
        cards_row.addWidget(self.card_total)
        cards_row.addWidget(self.card_critical)
        cards_row.addWidget(self.card_warning)
        cards_row.addWidget(self.card_info)
        layout.addLayout(cards_row)

        # 分组选择
        group_row = QHBoxLayout()
        group_row.addWidget(QLabel("分组方式:"))
        self.group_combo = QComboBox()
        self.group_combo.addItems(["按人员", "按班级", "按学院"])
        self.group_combo.currentTextChanged.connect(self._refresh_tree)
        self.group_combo.setFixedWidth(140)
        group_row.addWidget(self.group_combo)

        group_row.addWidget(QLabel("搜索:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入姓名或关键字...")
        self.search_input.textChanged.connect(self._on_search)
        self.search_input.setFixedWidth(180)
        group_row.addWidget(self.search_input)

        group_row.addStretch()

        layout.addLayout(group_row)

        # 树形列表
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["分组/姓名", "异常字段", "异常级别", "异常原因", "修改建议"])
        self.tree.setAlternatingRowColors(True)
        self.tree.setRootIsDecorated(True)
        self.tree.setAnimated(True)
        self.tree.header().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.tree.header().setStretchLastSection(True)
        self.tree.setColumnWidth(0, 200)
        self.tree.setColumnWidth(1, 120)
        self.tree.setColumnWidth(2, 80)
        self.tree.setColumnWidth(3, 260)
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                alternate-background-color: #f8fafc;
            }
            QTreeWidget::item {
                padding: 4px 8px;
            }
            QTreeWidget::item:selected {
                background-color: #dbeafe;
            }
        """)
        layout.addWidget(self.tree, 1)

        # 导出按钮
        export_row = QHBoxLayout()
        export_row.addStretch()
        btn_export = QPushButton("📤 导出问题清单")
        btn_export.setObjectName("primary_btn")
        btn_export.clicked.connect(self._export_issues)
        export_row.addWidget(btn_export)
        layout.addLayout(export_row)

    def load_result(self, val_result):
        """加载校验结果"""
        self._val_result = val_result

        if not val_result or not val_result.issue_collection:
            self.card_total.set_value(0)
            self.card_critical.set_value(0)
            self.card_warning.set_value(0)
            self.card_info.set_value(0)
            self.tree.clear()
            return

        ic = val_result.issue_collection
        self.card_total.set_value(ic.total)
        self.card_critical.set_value(ic.critical_count)
        self.card_warning.set_value(ic.warning_count)
        self.card_info.set_value(ic.info_count)

        self._refresh_tree()

    def _refresh_tree(self):
        """根据分组方式刷新树"""
        self.tree.clear()
        if not self._val_result or not self._val_result.issue_collection:
            return

        ic = self._val_result.issue_collection
        group_mode = self.group_combo.currentText()

        if group_mode == "按人员":
            groups = ic.get_by_person()
        elif group_mode == "按班级":
            groups = ic.get_by_class()
        else:
            groups = ic.get_by_college()

        for group_name, issues in groups.items():
            group_item = QTreeWidgetItem([
                f"{group_name} ({len(issues)} 条异常)", "", "", "", ""
            ])
            group_item.setExpanded(True)
            group_item.setFirstColumnSpanned(False)

            for issue in issues:
                child = QTreeWidgetItem([
                    issue.person_name,
                    issue.field_name,
                    issue.severity,
                    issue.message,
                    issue.suggestion,
                ])
                # 设置级别颜色
                bg = SEVERITY_COLORS.get(issue.severity)
                if bg:
                    for col in range(5):
                        child.setBackground(col, bg)
                group_item.addChild(child)

            self.tree.addTopLevelItem(group_item)

    def _on_search(self, keyword: str):
        """搜索关键字过滤"""
        keyword = keyword.strip().lower()
        for i in range(self.tree.topLevelItemCount()):
            group_item = self.tree.topLevelItem(i)
            visible_children = 0
            for j in range(group_item.childCount()):
                child = group_item.child(j)
                if not keyword:
                    child.setHidden(False)
                    visible_children += 1
                else:
                    match = False
                    for col in range(child.columnCount()):
                        if keyword in child.text(col).lower():
                            match = True
                            break
                    child.setHidden(not match)
                    if match:
                        visible_children += 1
            group_item.setHidden(visible_children == 0)

    def _export_issues(self):
        """导出问题清单"""
        if not self._val_result:
            self.message.show_message("请先导入并校验文件", "warning", 3000)
            return

        directory = QFileDialog.getExistingDirectory(self, "选择导出目录")
        if not directory:
            return

        try:
            from app.export_service import ExportService
            export_svc = ExportService()
            result = export_svc.export_all(self._val_result, directory)
            self.message.show_message(f"导出成功: {result.message}", "success", 5000)
        except Exception as e:
            self.message.show_message(f"导出失败: {str(e)}", "error")
