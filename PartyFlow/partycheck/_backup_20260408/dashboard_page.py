"""
dashboard_page.py — 首页 / 数据仪表盘

展示关键统计卡片、最近处理时间、异常率趋势图。
新增：25步党员发展全流程图。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout,
    QFrame, QScrollArea, QPushButton, QSizePolicy,
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QFont, QPainterPath, QLinearGradient

from ui.widgets.stat_card import StatCard
from ui.widgets.stage_flow_widget import StageFlowWidget25


class DashboardPage(QWidget):
    """数据仪表盘页面（含25步发展流程图）"""

    def __init__(self, stats_service=None, parent=None):
        super().__init__(parent)
        self.stats_service = stats_service
        self._chart_available = False
        self._init_ui()

    def _init_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # 页面标题
        header = QLabel("数据仪表盘")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("实时查看处理概况和异常趋势")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # ════════════════════════════════
        # ① 25步党员发展全流程图
        # ════════════════════════════════
        flow_label = QLabel("党员发展全流程图")
        flow_label.setObjectName("section_title")
        layout.addWidget(flow_label)

        flow_sub = QLabel("参照《发展党员工作流程图》25步 · ⬛红色=正常推进 · ⬛琥珀金=存在问题 · ⬛灰色=尚未开始")
        flow_sub.setObjectName("page_subheader")
        layout.addWidget(flow_sub)

        self.stage_flow_frame = QFrame()
        self.stage_flow_frame.setObjectName("stat_card")
        flow_inner = QVBoxLayout(self.stage_flow_frame)
        flow_inner.setContentsMargins(12, 8, 12, 8)

        # 25步流程图组件
        self.stage_flow = StageFlowWidget25()
        self.stage_flow.stage_clicked.connect(self._on_step_clicked)
        flow_inner.addWidget(self.stage_flow)

        layout.addWidget(self.stage_flow_frame)

        # ---- 今日统计卡片 ----
        today_label = QLabel("今日数据")
        today_label.setObjectName("section_title")
        layout.addWidget(today_label)

        today_grid = QHBoxLayout()
        today_grid.setSpacing(16)

        self.card_today_runs = StatCard("今日处理次数", "0", "", "blue")
        self.card_today_records = StatCard("今日处理量", "0", "", "green")
        self.card_today_issues = StatCard("今日异常数", "0", "", "red")
        self.card_today_exports = StatCard("今日导出数", "0", "", "purple")

        today_grid.addWidget(self.card_today_runs)
        today_grid.addWidget(self.card_today_records)
        today_grid.addWidget(self.card_today_issues)
        today_grid.addWidget(self.card_today_exports)
        layout.addLayout(today_grid)

        # ---- 累计统计卡片 ----
        total_label = QLabel("累计数据")
        total_label.setObjectName("section_title")
        layout.addWidget(total_label)

        total_grid = QHBoxLayout()
        total_grid.setSpacing(16)

        self.card_total_runs = StatCard("累计处理次数", "0", "", "blue")
        self.card_total_records = StatCard("累计处理量", "0", "", "green")
        self.card_total_issues = StatCard("累计异常数", "0", "", "red")
        self.card_total_exports = StatCard("累计导出数", "0", "", "purple")

        total_grid.addWidget(self.card_total_runs)
        total_grid.addWidget(self.card_total_records)
        total_grid.addWidget(self.card_total_issues)
        total_grid.addWidget(self.card_total_exports)
        layout.addLayout(total_grid)

        # ---- 最近处理时间 + 异常率 ----
        info_row = QHBoxLayout()
        info_row.setSpacing(16)

        self.last_time_card = QFrame()
        self.last_time_card.setObjectName("stat_card")
        self.last_time_card.setProperty("variant", "blue")
        lt_layout = QVBoxLayout(self.last_time_card)
        lt_layout.setContentsMargins(16, 12, 16, 12)
        lt_title = QLabel("最近一次处理时间")
        lt_layout.addWidget(lt_title)
        self.last_time_label = QLabel("暂无记录")
        lt_layout.addWidget(self.last_time_label)
        info_row.addWidget(self.last_time_card)

        self.rate_card = QFrame()
        self.rate_card.setObjectName("stat_card")
        self.rate_card.setProperty("variant", "amber")
        rt_layout = QVBoxLayout(self.rate_card)
        rt_layout.setContentsMargins(16, 12, 16, 12)
        rt_title = QLabel("累计异常率")
        rt_layout.addWidget(rt_title)
        self.rate_label = QLabel("0.0%")
        rt_layout.addWidget(self.rate_label)
        info_row.addWidget(self.rate_card)

        layout.addLayout(info_row)

        # ---- 趋势图区域 (matplotlib 嵌入) ----
        chart_label = QLabel("最近 30 天处理趋势")
        chart_label.setObjectName("section_title")
        layout.addWidget(chart_label)

        self.chart_frame = QFrame()
        self.chart_frame.setObjectName("stat_card")
        self.chart_frame.setMinimumHeight(280)
        chart_layout = QVBoxLayout(self.chart_frame)
        chart_layout.setContentsMargins(12, 12, 12, 12)

        try:
            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            from matplotlib.figure import Figure
            import matplotlib
            matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei UI', 'SimHei', 'sans-serif']
            matplotlib.rcParams['axes.unicode_minus'] = False

            self.figure = Figure(figsize=(8, 3), dpi=100)
            self.figure.patch.set_facecolor('#ffffff')
            self.canvas = FigureCanvasQTAgg(self.figure)
            chart_layout.addWidget(self.canvas)
            self._chart_available = True
        except ImportError:
            no_chart = QLabel("安装 matplotlib 后可查看趋势图")
            no_chart.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chart_layout.addWidget(no_chart)
            self._chart_available = False

        layout.addWidget(self.chart_frame)

        # ---- 高频错误字段排行 ----
        if self._chart_available:
            bar_label = QLabel("高频错误字段排行")
            bar_label.setObjectName("section_title")
            layout.addWidget(bar_label)

            self.bar_frame = QFrame()
            self.bar_frame.setObjectName("stat_card")
            self.bar_frame.setMinimumHeight(220)
            bar_layout = QVBoxLayout(self.bar_frame)
            bar_layout.setContentsMargins(12, 12, 12, 12)

            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            from matplotlib.figure import Figure
            self.bar_figure = Figure(figsize=(8, 2.5), dpi=100)
            self.bar_figure.patch.set_facecolor('#ffffff')
            self.bar_canvas = FigureCanvasQTAgg(self.bar_figure)
            bar_layout.addWidget(self.bar_canvas)
            layout.addWidget(self.bar_frame)

        layout.addStretch()

        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _on_step_clicked(self, step_id: str):
        """点击流程图中的某个步骤"""
        from PySide6.QtWidgets import QToolTip
        from PySide6.QtGui import QCursor
        QToolTip.showText(QCursor.pos(), f"步骤 {step_id} 详情（待扩展）")

    def set_step_status(self, status: dict):
        """
        外部调用接口，更新流程图步骤状态。
        status 格式: { "01": "normal"|"warn"|"pending", ... }
        """
        self.stage_flow.set_step_status(status)

    def refresh(self):
        """刷新仪表盘数据"""
        if not self.stats_service:
            return

        data = self.stats_service.get_dashboard_data()
        today = data.get("today", {})
        total = data.get("total", {})
        recent_logs = data.get("recent_logs", [])
        daily_trend = data.get("daily_trend", [])

        # 今日
        self.card_today_runs.set_value(today.get("run_count", 0))
        self.card_today_records.set_value(today.get("processed_count", 0))
        self.card_today_issues.set_value(today.get("issue_count", 0))
        self.card_today_exports.set_value(today.get("export_count", 0))

        # 累计
        self.card_total_runs.set_value(total.get("total_runs", 0))
        self.card_total_records.set_value(total.get("total_processed", 0))
        self.card_total_issues.set_value(total.get("total_issues", 0))
        self.card_total_exports.set_value(total.get("total_exports", 0))

        # 最近处理时间
        if recent_logs:
            last = recent_logs[0]
            self.last_time_label.setText(str(last.get("created_at", "暂无记录")))
        else:
            self.last_time_label.setText("暂无记录")

        # 异常率
        total_processed = total.get("total_processed", 0)
        total_issues = total.get("total_issues", 0)
        if total_processed > 0:
            rate = total_issues / total_processed * 100
            self.rate_label.setText(f"{rate:.1f}%")
        else:
            self.rate_label.setText("0.0%")

        # 趋势图
        if self._chart_available and daily_trend:
            self._draw_chart(daily_trend)

    def _draw_chart(self, daily_trend):
        """绘制趋势图：处理量 + 异常数 + 异常率"""
        self.figure.clear()

        trend = sorted(daily_trend, key=lambda x: x.get("stat_date", ""))
        dates = [d.get("stat_date", "")[-5:] for d in trend]
        processed = [d.get("processed_count", 0) for d in trend]
        issues = [d.get("issue_count", 0) for d in trend]

        ax = self.figure.add_subplot(111)
        ax.set_facecolor('#ffffff')

        ax.fill_between(range(len(dates)), processed, alpha=0.15, color='#2563eb')
        ax.plot(range(len(dates)), processed, '-o', color='#2563eb',
                linewidth=2, markersize=4, label='处理量')
        ax.fill_between(range(len(dates)), issues, alpha=0.15, color='#dc2626')
        ax.plot(range(len(dates)), issues, '-s', color='#dc2626',
                linewidth=2, markersize=4, label='异常数')

        ax2 = ax.twinx()
        rates = []
        for p, iss in zip(processed, issues):
            rates.append((iss / p * 100) if p > 0 else 0)
        ax2.plot(range(len(dates)), rates, '--^', color='#d97706',
                 linewidth=1.5, markersize=3, alpha=0.8, label='异常率%')
        ax2.set_ylabel('异常率(%)', fontsize=9, color='#d97706')
        ax2.tick_params(axis='y', labelcolor='#d97706', labelsize=8)

        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels(dates, rotation=45, fontsize=8)

        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, fontsize=8, loc='upper left')

        ax.grid(True, alpha=0.3, linestyle='--')
        ax.spines['top'].set_visible(False)

        self.figure.tight_layout()
        self.canvas.draw()

    def draw_field_frequency(self, field_freq: dict):
        """绘制高频错误字段条形图"""
        if not self._chart_available or not hasattr(self, 'bar_figure'):
            return

        self.bar_figure.clear()

        if not field_freq:
            ax = self.bar_figure.add_subplot(111)
            ax.set_facecolor('#ffffff')
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            self.bar_canvas.draw()
            return

        items = list(field_freq.items())[:8]
        fields = [item[0] for item in reversed(items)]
        counts = [item[1] for item in reversed(items)]

        ax = self.bar_figure.add_subplot(111)
        ax.set_facecolor('#ffffff')
        bars = ax.barh(range(len(fields)), counts, color='#ef4444', height=0.6, edgecolor='none')

        for bar, count in zip(bars, counts):
            ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                    str(count), va='center', ha='left', fontsize=9, color='#475569')

        ax.set_yticks(range(len(fields)))
        ax.set_yticklabels(fields, fontsize=9)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='x', alpha=0.3, linestyle='--')

        self.bar_figure.tight_layout()
        self.bar_canvas.draw()
