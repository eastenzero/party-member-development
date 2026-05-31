"""
message_panel.py — 消息/提示面板组件

支持 info / success / warning / error 四种样式。
"""

from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer


ICONS = {
    "info": "ℹ️",
    "success": "✅",
    "warning": "⚠️",
    "error": "❌",
}

OBJECT_NAMES = {
    "info": "message_info",
    "success": "message_success",
    "warning": "message_warning",
    "error": "message_error",
}


class MessagePanel(QFrame):
    """消息/提示面板"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("message_panel")
        self.hide()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)

        self._icon_label = QLabel()
        self._icon_label.setFixedWidth(24)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._icon_label)

        self._text_label = QLabel()
        self._text_label.setWordWrap(True)
        layout.addWidget(self._text_label, 1)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

    def show_message(self, text: str, level: str = "info", auto_hide_ms: int = 0):
        """
        显示消息。

        Args:
            text: 消息文本
            level: 消息级别 (info/success/warning/error)
            auto_hide_ms: 自动隐藏时间（毫秒），0 表示不自动隐藏
        """
        self._icon_label.setText(ICONS.get(level, "ℹ️"))
        self._text_label.setText(text)
        self.setObjectName(OBJECT_NAMES.get(level, "message_info"))
        self.style().unpolish(self)
        self.style().polish(self)
        self.show()

        if auto_hide_ms > 0:
            self._timer.start(auto_hide_ms)

    def clear_message(self):
        """清除消息"""
        self._timer.stop()
        self.hide()
