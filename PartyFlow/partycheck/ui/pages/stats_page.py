"""
stats_page.py — 统计与日志页

展示使用统计仪表盘和操作日志列表，支持导出统计报表。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QFileDialog, QScrollArea,
)
from PySide6.QtCore import Qt

from ui.widgets.stat_card import StatCard
from ui.widgets.message_panel import MessagePanel


class StatsPage(QWidget):
    """统计与日志页面"""

    def __init__(self, stats_service=None, parent=None):
        super().__init__(parent)
        self.stats_service = stats_service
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
        header = QLabel("📈 统计与日志")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("查看使用统计和操作日志")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # 消息
        self.message = MessagePanel()
        layout.addWidget(self.message)

        # ---- 统计卡片 ----
        stats_label = QLabel("使用统计")
        stats_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #475569;")
        layout.addWidget(stats_label)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)

        self.card_today_runs = StatCard("今日处理", "0", "📊", "blue")
        self.card_week_runs = StatCard("本周处理", "0", "📈", "green")
        self.card_month_runs = StatCard("本月处理", "0", "📅", "purple")
        self.card_total_runs = StatCard("累计处理", "0", "🏆", "amber")

        cards_row.addWidget(self.card_today_runs)
        cards_row.addWidget(self.card_week_runs)
        cards_row.addWidget(self.card_month_runs)
        cards_row.addWidget(self.card_total_runs)
        layout.addLayout(cards_row)

        # ---- 表类型分布图 (各表类型使用频次饼图) ----
        chart_label = QLabel("📊 各表类型使用频次")
        chart_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #475569;")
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
            no_chart = QLabel("📉 安装 matplotlib 后可查看饼图")
            no_chart.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_chart.setStyleSheet("color: #94a3b8; font-size: 14px; padding: 40px;")
            chart_layout.addWidget(no_chart)
            self._chart_available = False

        layout.addWidget(self.chart_frame)

        # ---- 操作日志 ----
        log_header = QHBoxLayout()
        log_label = QLabel("操作日志")
        log_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #475569;")
        log_header.addWidget(log_label)
        log_header.addStretch()

        btn_refresh = QPushButton("🔄 刷新")
        btn_refresh.setObjectName("secondary_btn")
        btn_refresh.clicked.connect(self.refresh)
        log_header.addWidget(btn_refresh)

        btn_export = QPushButton("📤 导出统计报表")
        btn_export.setObjectName("primary_btn")
        btn_export.clicked.connect(self._export_stats)
        log_header.addWidget(btn_export)

        layout.addLayout(log_header)

        # 日志表格
        self.log_table = QTableWidget()
        self.log_table.setAlternatingRowColors(True)
        self.log_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.log_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.log_table.verticalHeader().setVisible(False)
        self.log_table.horizontalHeader().setStretchLastSection(True)
        self.log_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.log_table.setSortingEnabled(True)
        self.log_table.setColumnCount(8)
        self.log_table.setHorizontalHeaderLabels([
            "时间", "文件名", "表格类型", "处理条数",
            "异常数", "严重", "一般", "耗时(ms)"
        ])
        self.log_table.setColumnWidth(0, 160)
        self.log_table.setColumnWidth(1, 240)
        self.log_table.setColumnWidth(2, 120)
        self.log_table.setColumnWidth(3, 80)
        self.log_table.setColumnWidth(4, 70)
        self.log_table.setColumnWidth(5, 60)
        self.log_table.setColumnWidth(6, 60)
        self.log_table.setMinimumHeight(300)
        layout.addWidget(self.log_table, 1)

        layout.addStretch()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def refresh(self):
        """刷新统计数据"""
        if not self.stats_service:
            return

        data = self.stats_service.get_dashboard_data()
        today = data.get("today", {})
        total = data.get("total", {})
        recent_logs = data.get("recent_logs", [])

        # 今日
        self.card_today_runs.set_value(today.get("run_count", 0))

        # 累计
        self.card_total_runs.set_value(total.get("total_runs", 0))

        # 本周/本月 — 从日志估算
        week_count = 0
        month_count = 0
        from datetime import datetime, timedelta
        now = datetime.now()
        for log in recent_logs:
            try:
                log_time = datetime.fromisoformat(str(log.get("created_at", "")))
                if (now - log_time).days <= 7:
                    week_count += 1
                if (now - log_time).days <= 30:
                    month_count += 1
            except Exception:
                pass
        self.card_week_runs.set_value(week_count)
        self.card_month_runs.set_value(month_count)

        # 日志表格
        self.log_table.setSortingEnabled(False)
        self.log_table.setRowCount(len(recent_logs))
        for row, log in enumerate(recent_logs):
            self.log_table.setItem(row, 0, QTableWidgetItem(str(log.get("created_at", ""))))
            self.log_table.setItem(row, 1, QTableWidgetItem(str(log.get("file_name", ""))))
            self.log_table.setItem(row, 2, QTableWidgetItem(str(log.get("table_type_name", ""))))

            count_item = QTableWidgetItem()
            count_item.setData(Qt.ItemDataRole.DisplayRole, log.get("record_count", 0))
            self.log_table.setItem(row, 3, count_item)

            issue_item = QTableWidgetItem()
            issue_item.setData(Qt.ItemDataRole.DisplayRole, log.get("issue_count", 0))
            self.log_table.setItem(row, 4, issue_item)

            crit_item = QTableWidgetItem()
            crit_item.setData(Qt.ItemDataRole.DisplayRole, log.get("critical_count", 0))
            self.log_table.setItem(row, 5, crit_item)

            warn_item = QTableWidgetItem()
            warn_item.setData(Qt.ItemDataRole.DisplayRole, log.get("warning_count", 0))
            self.log_table.setItem(row, 6, warn_item)

            dur_item = QTableWidgetItem()
            dur_item.setData(Qt.ItemDataRole.DisplayRole, log.get("duration_ms", 0))
            self.log_table.setItem(row, 7, dur_item)

        self.log_table.setSortingEnabled(True)

        # 渲染图表
        if self._chart_available and 'table_type_dist' in data:
            self._draw_chart(data['table_type_dist'])

    def _export_stats(self):
        """导出统计报表"""
        if not self.stats_service:
            self.message.show_message("统计服务不可用", "warning", 3000)
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出统计报表", "统计报表.xlsx",
            "Excel 文件 (*.xlsx)"
        )
        if not file_path:
            return

        try:
            data = self.stats_service.get_dashboard_data()
            recent_logs = data.get("recent_logs", [])

            from infra.excel.writer import write_data_to_excel
            log_data = []
            for log in recent_logs:
                log_data.append({
                    "时间": str(log.get("created_at", "")),
                    "文件名": str(log.get("file_name", "")),
                    "表格类型": str(log.get("table_type_name", "")),
                    "处理条数": log.get("record_count", 0),
                    "异常数": log.get("issue_count", 0),
                    "严重错误": log.get("critical_count", 0),
                    "一般错误": log.get("warning_count", 0),
                    "规范化修正": log.get("normalization_fixes", 0),
                    "导出文件数": log.get("export_count", 0),
                    "耗时(ms)": log.get("duration_ms", 0),
                })

            if write_data_to_excel(log_data, file_path, title="操作日志"):
                self.message.show_message(f"统计报表已导出: {file_path}", "success", 5000)
            else:
                self.message.show_message("导出失败", "error")
        except Exception as e:
            self.message.show_message(f"导出失败: {str(e)}", "error")

    def _draw_chart(self, table_type_dist):
        """绘制表类型占比饼图"""
        self.figure.clear()
        
        if not table_type_dist:
            # 没有数据时显示提示
            ax = self.figure.add_subplot(111)
            ax.set_facecolor('#ffffff')
            ax.text(0.5, 0.5, '暂无数据', horizontalalignment='center', verticalalignment='center', fontsize=12, color='#94a3b8')
            ax.axis('off')
            self.canvas.draw()
            return
            
        labels = [item.get("table_type_name", '未知') for item in table_type_dist]
        sizes = [item.get("count", 0) for item in table_type_dist]
        
        # 配色方案，与主题一致的色彩
        colors = ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe']
        
        ax = self.figure.add_subplot(111)
        ax.set_facecolor('#ffffff')
        
        # 画饼图
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, autopct='%1.1f%%',
            startangle=90, colors=colors,
            textprops=dict(color="#1e293b", fontsize=9),
            wedgeprops=dict(width=0.4, edgecolor='w') # 环形图效果
        )
        
        ax.axis('equal') 
        self.figure.tight_layout()
        self.canvas.draw()

