"""
main_window.py — 主窗口

左侧导航栏 + 右侧内容区布局，统一管理所有页面切换。
"""

import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame,
    QStatusBar, QSizePolicy,
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon

from ui.pages.dashboard_page import DashboardPage
from ui.pages.import_page import ImportPage
from ui.pages.validation_page import ValidationPage
from ui.pages.issues_page import IssuesPage
from ui.pages.export_page import ExportPage
from ui.pages.rules_page import RulesPage
from ui.pages.stats_page import StatsPage

from app.stats_service import StatsService
from app.rule_config_service import RuleConfigService
from infra.db.sqlite_client import SQLiteClient


# 导航项定义: (图标, 文本, 页面索引)
NAV_ITEMS = [
    ("📊", "数据仪表盘", 0),
    ("📥", "文件导入", 1),
    ("📋", "校验结果", 2),
    ("📝", "问题清单", 3),
    ("📤", "拆分导出", 4),
    ("⚙️", "规则配置", 5),
    ("📈", "统计日志", 6),
]


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("党务智检 — 发展党员备案表智能处理系统")
        self.setMinimumSize(1200, 780)
        self.resize(1360, 860)

        # 初始化服务
        self.db = SQLiteClient()
        self.db.initialize()
        self.stats_service = StatsService(self.db)
        self.rule_config_service = RuleConfigService(self.db)

        # 加载主题
        self._load_theme()

        # 构建 UI
        self._init_ui()

        # 默认显示仪表盘并刷新
        self._switch_page(0)

    def _load_theme(self):
        """加载 QSS 主题"""
        theme_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme.qss")
        if os.path.exists(theme_path):
            with open(theme_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

    def _init_ui(self):
        """构建主界面"""
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ======== 左侧导航栏 ========
        nav_panel = QFrame()
        nav_panel.setObjectName("nav_panel")
        nav_panel.setFixedWidth(220)
        nav_layout = QVBoxLayout(nav_panel)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(0)

        # Logo / 标题
        title = QLabel("党务智检")
        title.setObjectName("nav_title")
        nav_layout.addWidget(title)

        subtitle = QLabel("PartyCheck v1.0")
        subtitle.setObjectName("nav_subtitle")
        nav_layout.addWidget(subtitle)

        # 分隔线
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: rgba(255,255,255,0.2);")
        nav_layout.addWidget(sep)
        nav_layout.addSpacing(8)

        # 导航按钮
        self._nav_buttons = []
        for icon, text, idx in NAV_ITEMS:
            btn = QPushButton(f"  {text}")
            btn.setObjectName("nav_btn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, i=idx: self._switch_page(i))
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            nav_layout.addWidget(btn)
            self._nav_buttons.append(btn)

        nav_layout.addStretch()

        # 底部版本信息
        ver_label = QLabel("  © 2026 PartyCheck")
        ver_label.setStyleSheet("color: #e8c0c0; font-size: 11px; padding: 8px 16px;")
        nav_layout.addWidget(ver_label)

        main_layout.addWidget(nav_panel)

        # ======== 右侧内容区 ========
        content_area = QFrame()
        content_area.setObjectName("content_area")
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.stacked = QStackedWidget()

        # 0. 仪表盘
        self.dashboard_page = DashboardPage(stats_service=self.stats_service)
        self.stacked.addWidget(self.dashboard_page)

        # 1. 文件导入
        self.import_page = ImportPage()
        self.import_page.process_complete.connect(self._on_import_complete)
        self.stacked.addWidget(self.import_page)

        # 2. 校验结果
        self.validation_page = ValidationPage()
        self.validation_page.navigate_to_issues.connect(lambda: self._switch_page(3))
        self.validation_page.autofix_applied.connect(self._on_autofix_applied)
        self.stacked.addWidget(self.validation_page)

        # 3. 问题清单
        self.issues_page = IssuesPage()
        self.stacked.addWidget(self.issues_page)

        # 4. 拆分导出
        self.export_page = ExportPage()
        self.stacked.addWidget(self.export_page)

        # 5. 规则配置
        self.rules_page = RulesPage(rule_config_service=self.rule_config_service)
        self.stacked.addWidget(self.rules_page)

        # 6. 统计日志
        self.stats_page = StatsPage(stats_service=self.stats_service)
        self.stacked.addWidget(self.stats_page)

        content_layout.addWidget(self.stacked)
        main_layout.addWidget(content_area, 1)

        # ======== 状态栏 ========
        status = QStatusBar()
        self.setStatusBar(status)
        self._status_label = QLabel("就绪")
        status.addWidget(self._status_label)

    def _switch_page(self, index: int):
        """切换页面"""
        self.stacked.setCurrentIndex(index)

        # 更新导航按钮样式
        for i, btn in enumerate(self._nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        # 页面刷新逻辑
        if index == 0:
            self.dashboard_page.refresh()
        elif index == 5:
            self.rules_page.refresh()
        elif index == 6:
            self.stats_page.refresh()

        # 更新状态栏
        page_names = [item[1] for item in NAV_ITEMS]
        self._status_label.setText(f"当前页面: {page_names[index]}")

    def _on_import_complete(self, val_result):
        """导入完成后自动分发结果"""
        # 加载到各页面
        self.validation_page.load_result(val_result)
        self.issues_page.load_result(val_result)
        self.export_page.load_result(val_result)

        # 更新仪表盘的高频错误字段图
        if val_result.issue_collection:
            field_freq = val_result.issue_collection.get_field_frequency()
            self.dashboard_page.draw_field_frequency(field_freq)

        # 更新仪表盘25步流程图状态
        self.dashboard_page.update_flow_from_validation(val_result)

        # 自动跳转到校验结果页
        self._switch_page(2)

    def _on_autofix_applied(self, val_result):
        """一键修正后更新关联页面"""
        self.issues_page.load_result(val_result)
        self.export_page.load_result(val_result)

        # 更新仪表盘的高频错误字段图
        if val_result.issue_collection:
            field_freq = val_result.issue_collection.get_field_frequency()
            self.dashboard_page.draw_field_frequency(field_freq)

        # 更新仪表盘25步流程图状态
        self.dashboard_page.update_flow_from_validation(val_result)

