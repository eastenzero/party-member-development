"""
import_page.py — 文件导入页

支持拖拽/点击导入 Excel，显示导入进度，自动触发全流程处理。
"""

import os
import time
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QProgressBar, QScrollArea, QPushButton,
)
from PySide6.QtCore import Qt, Signal, QThread

from ui.widgets.file_picker import FilePicker
from ui.widgets.message_panel import MessagePanel
from ui.widgets.stat_card import StatCard


class ProcessWorker(QThread):
    """后台处理线程"""

    progress = Signal(str, int)   # (消息, 进度百分比)
    finished = Signal(object)     # 处理结果
    error = Signal(str)           # 错误消息

    def __init__(self, file_path, parent=None):
        super().__init__(parent)
        self.file_path = file_path

    def run(self):
        try:
            from app.import_service import ImportService
            from app.validation_service import ValidationService

            # 1. 导入
            self.progress.emit(f"正在导入: {os.path.basename(self.file_path)}", 20)
            import_svc = ImportService()
            import_result = import_svc.import_file(self.file_path)

            if not import_result.success:
                self.error.emit(f"导入失败: {import_result.message}")
                return

            self.progress.emit(f"识别为: {import_result.table_type_name}，共 {import_result.record_count} 条数据", 40)

            # 2. 校验
            self.progress.emit("正在规范化和校验...", 60)
            val_svc = ValidationService()
            val_result = val_svc.validate(import_result)

            self.progress.emit(
                f"校验完成: {val_result.total_count} 条数据，{val_result.issue_count} 条异常",
                100,
            )

            self.finished.emit(val_result)

        except Exception as e:
            self.error.emit(f"处理失败: {str(e)}")


class ImportPage(QWidget):
    """文件导入页面"""

    process_complete = Signal(object)  # ValidationResult

    def __init__(self, parent=None):
        super().__init__(parent)
        self._workers = []
        self._results = []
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
        header = QLabel("📥 文件导入")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("导入 Excel 备案表，自动完成模板识别 → 规范化 → 规则校验 → 异常生成")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # 消息面板
        self.message = MessagePanel()
        layout.addWidget(self.message)

        # 文件选择器
        self.file_picker = FilePicker()
        self.file_picker.files_selected.connect(self._on_files_selected)
        layout.addWidget(self.file_picker)

        # 进度区域
        self.progress_frame = QFrame()
        self.progress_frame.setObjectName("stat_card")
        self.progress_frame.hide()
        prog_layout = QVBoxLayout(self.progress_frame)
        prog_layout.setContentsMargins(16, 12, 16, 12)
        prog_layout.setSpacing(8)

        prog_header = QHBoxLayout()
        self.progress_title = QLabel("⏳ 正在处理...")
        self.progress_title.setStyleSheet("font-size: 14px; font-weight: bold;")
        prog_header.addWidget(self.progress_title)
        prog_header.addStretch()
        prog_layout.addLayout(prog_header)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        prog_layout.addWidget(self.progress_bar)

        self.progress_detail = QLabel("")
        self.progress_detail.setStyleSheet("color: #64748b; font-size: 12px;")
        prog_layout.addWidget(self.progress_detail)

        layout.addWidget(self.progress_frame)

        # 处理结果卡片区域
        self.result_frame = QFrame()
        self.result_frame.setObjectName("stat_card")
        self.result_frame.hide()
        res_layout = QVBoxLayout(self.result_frame)
        res_layout.setContentsMargins(16, 12, 16, 12)
        res_layout.setSpacing(12)

        res_title = QLabel("✅ 处理完成")
        res_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #16a34a;")
        res_layout.addWidget(res_title)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        self.card_total = StatCard("总人数", "0", "👥", "blue")
        self.card_normal = StatCard("正常", "0", "✅", "green")
        self.card_issues = StatCard("异常", "0", "⚠️", "red")
        self.card_fixes = StatCard("规范化修正", "0", "🔧", "amber")
        cards_row.addWidget(self.card_total)
        cards_row.addWidget(self.card_normal)
        cards_row.addWidget(self.card_issues)
        cards_row.addWidget(self.card_fixes)
        res_layout.addLayout(cards_row)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.view_btn = QPushButton("📋 查看校验结果")
        self.view_btn.setObjectName("primary_btn")
        self.view_btn.clicked.connect(self._on_view_result)
        btn_row.addWidget(self.view_btn)
        res_layout.addLayout(btn_row)

        layout.addWidget(self.result_frame)

        # 历史文件列表
        self.history_frame = QFrame()
        self.history_frame.setObjectName("stat_card")
        self.history_frame.hide()
        hist_layout = QVBoxLayout(self.history_frame)
        hist_layout.setContentsMargins(16, 12, 16, 12)
        hist_title = QLabel("📁 已处理文件")
        hist_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #475569;")
        hist_layout.addWidget(hist_title)
        self.history_list = QLabel("")
        self.history_list.setStyleSheet("color: #64748b; font-size: 12px;")
        self.history_list.setWordWrap(True)
        hist_layout.addWidget(self.history_list)
        layout.addWidget(self.history_frame)

        layout.addStretch()

        scroll.setWidget(container)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _on_files_selected(self, files: list):
        """处理选中的文件列表"""
        self._results = []
        self._pending_files = list(files)
        self._processed_names = []
        self.message.clear_message()
        self.result_frame.hide()
        self.progress_frame.show()
        self.progress_bar.setValue(0)
        self._process_next()

    def _process_next(self):
        """处理下一个文件"""
        if not self._pending_files:
            # 全部完成
            self.progress_frame.hide()
            if self._results:
                last = self._results[-1]
                self._show_result(last)
            return

        file_path = self._pending_files.pop(0)
        worker = ProcessWorker(file_path)
        worker.progress.connect(self._on_progress)
        worker.finished.connect(self._on_finished)
        worker.error.connect(self._on_error)
        worker.start()
        self._workers.append(worker)

    def _on_progress(self, msg: str, percent: int):
        self.progress_bar.setValue(percent)
        self.progress_detail.setText(msg)

    def _on_finished(self, val_result):
        self._results.append(val_result)
        self._processed_names.append(val_result.file_name)

        # 记录到数据库
        try:
            from infra.db.sqlite_client import SQLiteClient
            from app.stats_service import StatsService
            db = SQLiteClient()
            db.initialize()
            stats_svc = StatsService(db)
            stats_svc.record_task(
                file_name=val_result.file_name,
                table_type=val_result.table_type,
                table_type_name=val_result.table_type_name,
                record_count=val_result.total_count,
                issue_count=val_result.issue_count,
                critical_count=val_result.critical_count,
                warning_count=val_result.warning_count,
                info_count=val_result.info_count,
                normalization_fixes=val_result.normalization_fixes,
                export_count=0,
                duration_ms=val_result.duration_ms,
            )
        except Exception:
            pass

        self._process_next()

    def _on_error(self, msg: str):
        self.message.show_message(msg, "error")
        self._process_next()

    def _show_result(self, val_result):
        """显示最后一个处理结果"""
        self.card_total.set_value(val_result.total_count)
        self.card_normal.set_value(val_result.normal_count)
        self.card_issues.set_value(val_result.issue_count)
        self.card_fixes.set_value(val_result.normalization_fixes)
        self.result_frame.show()

        # 历史
        if self._processed_names:
            self.history_list.setText("\n".join(
                f"  • {n}" for n in self._processed_names
            ))
            self.history_frame.show()

        self.message.show_message(
            f"已完成 {len(self._results)} 个文件的处理",
            "success",
            auto_hide_ms=5000,
        )

    def _on_view_result(self):
        """点击查看校验结果"""
        if self._results:
            self.process_complete.emit(self._results[-1])

    def get_last_result(self):
        """获取最后一个处理结果"""
        return self._results[-1] if self._results else None

    def get_all_results(self):
        """获取所有处理结果"""
        return self._results
