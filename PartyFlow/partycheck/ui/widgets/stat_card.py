"""
stat_card.py — 统计卡片组件

可配置的统计卡片，支持数字+标题+图标+趋势指示。
"""

from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt


class StatCard(QFrame):
    """统计卡片组件"""

    def __init__(
        self,
        title: str = "",
        value: str = "0",
        icon: str = "",
        variant: str = "blue",
        trend: str = "",
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("stat_card")
        self.setProperty("variant", variant)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        # 顶部: 图标 + 趋势
        top_row = QHBoxLayout()
        self._icon_label = QLabel(icon)
        self._icon_label.setObjectName("card_icon")
        top_row.addWidget(self._icon_label)
        top_row.addStretch()

        if trend:
            self._trend_label = QLabel(trend)
            if trend.startswith("+") or trend.startswith("↑"):
                self._trend_label.setObjectName("card_trend_up")
            else:
                self._trend_label.setObjectName("card_trend_down")
            top_row.addWidget(self._trend_label)
        else:
            self._trend_label = None

        layout.addLayout(top_row)

        # 数值
        self._value_label = QLabel(str(value))
        self._value_label.setObjectName("card_value")
        layout.addWidget(self._value_label)

        # 标题
        self._title_label = QLabel(title)
        self._title_label.setObjectName("card_title")
        layout.addWidget(self._title_label)

    def set_value(self, value):
        """更新数值"""
        self._value_label.setText(str(value))

    def set_trend(self, trend: str):
        """更新趋势"""
        if self._trend_label:
            self._trend_label.setText(trend)
            if trend.startswith("+") or trend.startswith("↑"):
                self._trend_label.setObjectName("card_trend_up")
            else:
                self._trend_label.setObjectName("card_trend_down")
            self._trend_label.style().unpolish(self._trend_label)
            self._trend_label.style().polish(self._trend_label)

    def set_icon(self, icon: str):
        """更新图标"""
        self._icon_label.setText(icon)
