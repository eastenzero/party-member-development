"""
file_picker.py — 拖拽+点击文件选择器组件

支持拖拽导入和点击选择 Excel 文件。
"""

from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QPushButton, QFileDialog, QHBoxLayout,
)
from PySide6.QtCore import Qt, Signal


class FilePicker(QFrame):
    """文件选择器组件（拖拽+点击）"""

    files_selected = Signal(list)  # 选中文件路径列表

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("drop_zone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(180)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)

        # 图标
        icon_label = QLabel("📂")
        icon_label.setObjectName("drop_icon")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        # 主提示
        text_label = QLabel("拖拽 Excel 文件到此处")
        text_label.setObjectName("drop_text")
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(text_label)

        # 副提示
        hint_label = QLabel("支持 .xlsx 格式，可批量导入多个文件")
        hint_label.setObjectName("drop_hint")
        hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint_label)

        # 按钮
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        select_btn = QPushButton("📁 选择文件")
        select_btn.setObjectName("primary_btn")
        select_btn.setFixedWidth(140)
        select_btn.clicked.connect(self._on_select)
        btn_row.addWidget(select_btn)
        layout.addLayout(btn_row)

    def _on_select(self):
        """点击选择文件"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择 Excel 文件",
            "",
            "Excel 文件 (*.xlsx *.xls);;所有文件 (*)",
        )
        if files:
            self.files_selected.emit(files)

    # ---- 拖拽事件 ----
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            has_excel = any(
                u.toLocalFile().lower().endswith(('.xlsx', '.xls'))
                for u in urls
            )
            if has_excel:
                event.acceptProposedAction()
                self.setProperty("drag_active", True)
                self.style().unpolish(self)
                self.style().polish(self)
                return
        event.ignore()

    def dragLeaveEvent(self, event):
        self.setProperty("drag_active", False)
        self.style().unpolish(self)
        self.style().polish(self)

    def dropEvent(self, event):
        self.setProperty("drag_active", False)
        self.style().unpolish(self)
        self.style().polish(self)

        files = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith(('.xlsx', '.xls')):
                files.append(path)
        if files:
            self.files_selected.emit(files)
