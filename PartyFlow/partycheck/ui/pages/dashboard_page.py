"""
dashboard_page.py — 首页 / 数据仪表盘

展示关键统计卡片、最近处理时间、异常率趋势图。
新增：25步发展党员全流程图（QWidget 布局版）。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QSizePolicy,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ui.widgets.stat_card import StatCard
from ui.widgets.stage_flow_widget import StageFlowWidget25


class DashboardPage(QWidget):
    """数据仪表盘页面"""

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

        # ── 页面标题 ──
        header = QLabel("数据仪表盘")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("实时查看处理概况和异常趋势")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # ══════════════════════════════════
        # ① 今日统计卡片
        # ══════════════════════════════════
        today_label = QLabel("今日数据")
        today_label.setObjectName("section_title")
        layout.addWidget(today_label)

        today_grid = QHBoxLayout()
        today_grid.setSpacing(16)
        self.card_today_runs    = StatCard("今日处理次数", "0", "", "")
        self.card_today_records = StatCard("今日处理量",   "0", "", "")
        self.card_today_issues  = StatCard("今日异常数",   "0", "", "")
        self.card_today_exports = StatCard("今日导出数",   "0", "", "")
        for c in [self.card_today_runs, self.card_today_records,
                  self.card_today_issues, self.card_today_exports]:
            today_grid.addWidget(c)
        layout.addLayout(today_grid)

        # ── 累计统计卡片 ──
        total_label = QLabel("累计数据")
        total_label.setObjectName("section_title")
        layout.addWidget(total_label)

        total_grid = QHBoxLayout()
        total_grid.setSpacing(16)
        self.card_total_runs    = StatCard("累计处理次数", "0", "", "")
        self.card_total_records = StatCard("累计处理量",   "0", "", "")
        self.card_total_issues  = StatCard("累计异常数",   "0", "", "")
        self.card_total_exports = StatCard("累计导出数",   "0", "", "")
        for c in [self.card_total_runs, self.card_total_records,
                  self.card_total_issues, self.card_total_exports]:
            total_grid.addWidget(c)
        layout.addLayout(total_grid)

        # ── 最近处理时间 + 异常率 ──
        info_row = QHBoxLayout()
        info_row.setSpacing(16)

        last_card = QFrame()
        last_card.setObjectName("stat_card")
        last_card.setProperty("variant", "blue")
        lt = QVBoxLayout(last_card)
        lt.setContentsMargins(16, 12, 16, 12)
        lt.addWidget(QLabel("🕐 最近一次处理时间"))
        self.last_time_label = QLabel("暂无记录")
        self.last_time_label.setStyleSheet("font-size:15px; font-weight:bold;")
        lt.addWidget(self.last_time_label)
        info_row.addWidget(last_card, 3)

        rate_card = QFrame()
        rate_card.setObjectName("stat_card")
        rate_card.setProperty("variant", "amber")
        rt = QVBoxLayout(rate_card)
        rt.setContentsMargins(16, 12, 16, 12)
        rt.addWidget(QLabel("📊 累计异常率"))
        self.rate_label = QLabel("0.0%")
        self.rate_label.setStyleSheet("font-size:15px; font-weight:bold;")
        rt.addWidget(self.rate_label)
        info_row.addWidget(rate_card, 1)

        layout.addLayout(info_row)

        # ══════════════════════════════════
        # ② 25步流程图
        # ══════════════════════════════════
        flow_title = QLabel("发展党员全流程图")
        flow_title.setObjectName("section_title")
        layout.addWidget(flow_title)

        flow_sub = QLabel("参照《发展党员工作流程图》25步 · 🔴正常推进 · 🟡存在问题 · ⚫尚未开始")
        flow_sub.setObjectName("page_subheader")
        layout.addWidget(flow_sub)

        flow_card = QFrame()
        flow_card.setObjectName("stat_card")
        flow_inner = QVBoxLayout(flow_card)
        flow_inner.setContentsMargins(16, 16, 16, 16)

        self.stage_flow = StageFlowWidget25()
        self.stage_flow.stage_clicked.connect(self._on_step_clicked)
        flow_inner.addWidget(self.stage_flow)

        layout.addWidget(flow_card)

        # ══════════════════════════════════
        # ③ 趋势图 (matplotlib)
        # ══════════════════════════════════
        chart_label = QLabel("最近 30 天处理趋势")
        chart_label.setObjectName("section_title")
        layout.addWidget(chart_label)

        chart_card = QFrame()
        chart_card.setObjectName("stat_card")
        chart_card.setMinimumHeight(280)
        chart_layout = QVBoxLayout(chart_card)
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

        layout.addWidget(chart_card)

        # ── 高频错误字段排行 ──
        if self._chart_available:
            bar_label = QLabel("高频错误字段排行")
            bar_label.setObjectName("section_title")
            layout.addWidget(bar_label)

            bar_card = QFrame()
            bar_card.setObjectName("stat_card")
            bar_card.setMinimumHeight(200)
            bar_layout = QVBoxLayout(bar_card)
            bar_layout.setContentsMargins(12, 12, 12, 12)

            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            from matplotlib.figure import Figure
            self.bar_figure = Figure(figsize=(8, 2.5), dpi=100)
            self.bar_figure.patch.set_facecolor('#ffffff')
            self.bar_canvas = FigureCanvasQTAgg(self.bar_figure)
            bar_layout.addWidget(self.bar_canvas)
            layout.addWidget(bar_card)

        layout.addStretch()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    # ── 回调 ──────────────────────────────────

    def _on_step_clicked(self, step_id: str):
        from PySide6.QtWidgets import QToolTip
        from PySide6.QtGui import QCursor
        QToolTip.showText(QCursor.pos(), f"步骤 {step_id}")

    def set_step_status(self, status: dict):
        """外部接口：{ "01": "normal"|"warn"|"pending" }"""
        self.stage_flow.set_step_status(status)

    def update_flow_from_validation(self, val_result):
        """
        根据校验结果更新25步流程图的状态。

        映射逻辑：根据表格类型和异常情况，将5个阶段映射到25步。
        - 有数据且无异常 → normal
        - 有数据但有异常 → warn
        - 无数据（尚未到达） → pending
        """
        # 阶段 → 25步步骤的映射
        STAGE_TO_STEPS = {
            1: ["01", "02"],                                    # 申请入党
            2: ["03", "04", "05", "06"],                        # 积极分子确定和培养
            3: ["07", "08", "09", "10", "11"],                  # 发展对象确定和考察
            4: ["12", "13", "14", "15", "16", "17", "18"],      # 预备党员接收
            5: ["19", "20", "21", "22", "23", "24", "25"],      # 教育考察与转正
        }

        # 表格类型 → 已覆盖的阶段范围
        TABLE_TYPE_STAGES = {
            "activist":     [1, 2],
            "development":  [1, 2, 3],
            "probationary": [1, 2, 3, 4],
            "full_member":  [1, 2, 3, 4, 5],
        }

        table_type = getattr(val_result, 'table_type', '')
        covered_stages = TABLE_TYPE_STAGES.get(table_type, [])

        # 收集各阶段的异常规则
        import json, os
        rules_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "infra", "config", "rules.json")
        stage_has_issue = {}
        try:
            with open(rules_path, "r", encoding="utf-8") as f:
                all_rules = json.load(f)

            # 按阶段分组规则编码
            stage_rule_codes = {}
            for rule in all_rules:
                s = rule.get("stage", 0)
                stage_rule_codes.setdefault(s, set()).add(rule["rule_code"])

            # 检查校验结果中哪些阶段有异常
            issue_rules = set()
            for issue in val_result.issues:
                rc = getattr(issue, "rule_code", None)
                if rc:
                    issue_rules.add(rc)

            for stage_id, codes in stage_rule_codes.items():
                stage_has_issue[stage_id] = bool(issue_rules & codes)

        except Exception:
            pass

        # 构建25步状态
        step_status = {}
        for stage_id, steps in STAGE_TO_STEPS.items():
            if stage_id in covered_stages:
                if stage_has_issue.get(stage_id, False):
                    status = "warn"
                else:
                    status = "normal"
            else:
                status = "pending"

            for step in steps:
                step_status[step] = status

        self.stage_flow.set_step_status(step_status)

    # ── 数据刷新 ──────────────────────────────

    def refresh(self):
        if not self.stats_service:
            return

        data = self.stats_service.get_dashboard_data()
        today = data.get("today", {})
        total = data.get("total", {})
        recent_logs = data.get("recent_logs", [])
        daily_trend = data.get("daily_trend", [])

        self.card_today_runs.set_value(today.get("run_count", 0))
        self.card_today_records.set_value(today.get("processed_count", 0))
        self.card_today_issues.set_value(today.get("issue_count", 0))
        self.card_today_exports.set_value(today.get("export_count", 0))

        self.card_total_runs.set_value(total.get("total_runs", 0))
        self.card_total_records.set_value(total.get("total_processed", 0))
        self.card_total_issues.set_value(total.get("total_issues", 0))
        self.card_total_exports.set_value(total.get("total_exports", 0))

        if recent_logs:
            self.last_time_label.setText(str(recent_logs[0].get("created_at", "暂无记录")))
        else:
            self.last_time_label.setText("暂无记录")

        total_processed = total.get("total_processed", 0)
        total_issues    = total.get("total_issues", 0)
        if total_processed > 0:
            self.rate_label.setText(f"{total_issues / total_processed * 100:.1f}%")
        else:
            self.rate_label.setText("0.0%")

        if self._chart_available and daily_trend:
            self._draw_chart(daily_trend)

    def _draw_chart(self, daily_trend):
        self.figure.clear()
        trend = sorted(daily_trend, key=lambda x: x.get("stat_date", ""))
        dates     = [d.get("stat_date", "")[-5:] for d in trend]
        processed = [d.get("processed_count", 0) for d in trend]
        issues    = [d.get("issue_count", 0) for d in trend]

        ax = self.figure.add_subplot(111)
        ax.set_facecolor('#ffffff')
        ax.fill_between(range(len(dates)), processed, alpha=0.12, color='#c0392b')
        ax.plot(range(len(dates)), processed, '-o', color='#c0392b',
                linewidth=2, markersize=4, label='处理量')
        ax.fill_between(range(len(dates)), issues, alpha=0.12, color='#d4a017')
        ax.plot(range(len(dates)), issues, '-s', color='#d4a017',
                linewidth=2, markersize=4, label='异常数')

        ax2 = ax.twinx()
        rates = [(iss / p * 100) if p > 0 else 0 for p, iss in zip(processed, issues)]
        ax2.plot(range(len(dates)), rates, '--^', color='#8B1A1A',
                 linewidth=1.5, markersize=3, alpha=0.8, label='异常率%')
        ax2.set_ylabel('异常率(%)', fontsize=9, color='#8B1A1A')
        ax2.tick_params(axis='y', labelcolor='#8B1A1A', labelsize=8)

        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels(dates, rotation=45, fontsize=8)
        lines1, labs1 = ax.get_legend_handles_labels()
        lines2, labs2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labs1 + labs2, fontsize=8, loc='upper left')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.spines['top'].set_visible(False)
        self.figure.tight_layout()
        self.canvas.draw()

    def draw_field_frequency(self, field_freq: dict):
        if not self._chart_available or not hasattr(self, 'bar_figure'):
            return
        self.bar_figure.clear()
        if not field_freq:
            ax = self.bar_figure.add_subplot(111)
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center',
                    fontsize=12, color='#94a3b8')
            ax.axis('off')
            self.bar_canvas.draw()
            return

        items  = list(field_freq.items())[:8]
        fields = [i[0] for i in reversed(items)]
        counts = [i[1] for i in reversed(items)]

        ax = self.bar_figure.add_subplot(111)
        ax.set_facecolor('#ffffff')
        bars = ax.barh(range(len(fields)), counts, color='#c0392b', height=0.6, edgecolor='none')
        for bar, cnt in zip(bars, counts):
            ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                    str(cnt), va='center', ha='left', fontsize=9, color='#475569')
        ax.set_yticks(range(len(fields)))
        ax.set_yticklabels(fields, fontsize=9)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        self.bar_figure.tight_layout()
        self.bar_canvas.draw()
