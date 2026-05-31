"""
export_page.py — 拆分导出页

选择拆分维度、导出目录，一键执行拆分导出并显示结果。
"""

import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QComboBox, QLineEdit, QFileDialog,
    QTreeWidget, QTreeWidgetItem, QHeaderView, QScrollArea,
)
from PySide6.QtCore import Qt

from ui.widgets.message_panel import MessagePanel
from ui.widgets.stat_card import StatCard


class ExportPage(QWidget):
    """拆分导出页面"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._val_result = None
        self._init_ui()

    def _init_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # 标题
        header = QLabel("📤 拆分导出")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("将汇总表按维度拆分导出为多个子文件")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # 消息
        self.message = MessagePanel()
        layout.addWidget(self.message)

        # ---- 配置区域 ----
        config_frame = QFrame()
        config_frame.setObjectName("stat_card")
        config_layout = QVBoxLayout(config_frame)
        config_layout.setContentsMargins(20, 16, 20, 16)
        config_layout.setSpacing(16)

        config_title = QLabel("⚙️ 导出配置")
        config_title.setStyleSheet("font-size: 14px; font-weight: bold;")
        config_layout.addWidget(config_title)

        # 拆分维度
        dim_row = QHBoxLayout()
        dim_row.setSpacing(12)
        dim_row.addWidget(QLabel("拆分维度:"))
        self.dim_combo = QComboBox()
        self.dim_combo.addItems(["按学院拆分", "按班级拆分", "按党支部拆分"])
        self.dim_combo.setFixedWidth(200)
        dim_row.addWidget(self.dim_combo)
        dim_row.addStretch()
        config_layout.addLayout(dim_row)

        # 导出目录
        dir_row = QHBoxLayout()
        dir_row.setSpacing(12)
        dir_row.addWidget(QLabel("导出目录:"))
        self.dir_input = QLineEdit()
        self.dir_input.setPlaceholderText("选择导出目录...")
        self.dir_input.setReadOnly(True)
        dir_row.addWidget(self.dir_input, 1)
        browse_btn = QPushButton("📁 浏览")
        browse_btn.setObjectName("secondary_btn")
        browse_btn.clicked.connect(self._browse_dir)
        dir_row.addWidget(browse_btn)
        config_layout.addLayout(dir_row)

        # 命名规则
        name_row = QHBoxLayout()
        name_row.setSpacing(12)
        name_row.addWidget(QLabel("文件命名:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("{表格类型}_{维度值}_{日期}")
        self.name_input.setText("{表格类型}_{维度值}_{日期}")
        name_row.addWidget(self.name_input, 1)
        config_layout.addLayout(name_row)

        # 操作按钮
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.export_all_btn = QPushButton("📄 导出全部结果")
        self.export_all_btn.setObjectName("secondary_btn")
        self.export_all_btn.clicked.connect(self._export_all)
        btn_row.addWidget(self.export_all_btn)

        self.export_btn = QPushButton("🚀 执行拆分导出")
        self.export_btn.setObjectName("primary_btn")
        self.export_btn.clicked.connect(self._execute_split)
        btn_row.addWidget(self.export_btn)

        config_layout.addLayout(btn_row)
        layout.addWidget(config_frame)

        # ---- 结果区域 ----
        self.result_frame = QFrame()
        self.result_frame.setObjectName("stat_card")
        self.result_frame.hide()

        res_layout = QVBoxLayout(self.result_frame)
        res_layout.setContentsMargins(20, 16, 20, 16)
        res_layout.setSpacing(12)

        res_title = QLabel("📁 导出结果")
        res_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #16a34a;")
        res_layout.addWidget(res_title)

        # 统计
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.card_files = StatCard("生成文件数", "0", "📄", "blue")
        self.card_groups = StatCard("分组数", "0", "📂", "green")
        stats_row.addWidget(self.card_files)
        stats_row.addWidget(self.card_groups)
        stats_row.addStretch()
        res_layout.addLayout(stats_row)

        # 文件列表
        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderLabels(["文件名", "大小", "路径"])
        self.file_tree.setAlternatingRowColors(True)
        self.file_tree.header().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.file_tree.header().setStretchLastSection(True)
        self.file_tree.setColumnWidth(0, 300)
        self.file_tree.setColumnWidth(1, 80)
        self.file_tree.setMinimumHeight(200)
        self.file_tree.setStyleSheet("""
            QTreeWidget {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
            }
            QTreeWidget::item { padding: 4px 8px; }
        """)
        res_layout.addWidget(self.file_tree)

        layout.addWidget(self.result_frame)

        layout.addStretch()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def load_result(self, val_result):
        """加载校验结果"""
        self._val_result = val_result

    def _browse_dir(self):
        d = QFileDialog.getExistingDirectory(self, "选择导出目录")
        if d:
            self.dir_input.setText(d)

    def _get_dimension(self) -> str:
        text = self.dim_combo.currentText()
        if "学院" in text:
            return "college"
        elif "班级" in text:
            return "class"
        elif "支部" in text:
            return "branch"
        return "college"

    def _export_all(self):
        """导出全部结果（非拆分）"""
        if not self._val_result:
            self.message.show_message("请先导入并校验文件", "warning", 3000)
            return

        out_dir = self.dir_input.text()
        if not out_dir:
            out_dir = QFileDialog.getExistingDirectory(self, "选择导出目录")
            if not out_dir:
                return
            self.dir_input.setText(out_dir)

        try:
            from app.export_service import ExportService
            svc = ExportService()
            result = svc.export_all(self._val_result, out_dir)
            self._show_result(result.files)
            self.message.show_message(f"导出成功: {result.message}", "success", 5000)
        except Exception as e:
            self.message.show_message(f"导出失败: {str(e)}", "error")

    def _execute_split(self):
        """执行拆分导出"""
        if not self._val_result:
            self.message.show_message("请先导入并校验文件", "warning", 3000)
            return

        out_dir = self.dir_input.text()
        if not out_dir:
            out_dir = QFileDialog.getExistingDirectory(self, "选择导出目录")
            if not out_dir:
                return
            self.dir_input.setText(out_dir)

        dimension = self._get_dimension()

        try:
            from app.export_service import ExportService
            svc = ExportService()
            result = svc.export_split(self._val_result, out_dir, dimension=dimension)

            if result.success:
                self._show_result(result.files)
                self.message.show_message(f"拆分导出成功: {result.message}", "success", 5000)
            else:
                self.message.show_message(f"拆分导出失败: {result.message}", "error")
        except Exception as e:
            self.message.show_message(f"拆分导出失败: {str(e)}", "error")

    def _show_result(self, files: list):
        """显示导出结果"""
        self.file_tree.clear()
        self.result_frame.show()

        self.card_files.set_value(len(files))

        groups = set()
        for f in files:
            name = os.path.basename(f)
            try:
                size = os.path.getsize(f)
                size_str = f"{size / 1024:.1f} KB"
            except Exception:
                size_str = "—"

            item = QTreeWidgetItem([name, size_str, f])
            self.file_tree.addTopLevelItem(item)
            groups.add(os.path.dirname(f))

        self.card_groups.set_value(len(groups))
