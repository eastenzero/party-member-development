"""
validation_page.py — 校验结果页

展示统计概览、数据表格预览（异常高亮）、异常详情面板，支持筛选和导出。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QComboBox, QSplitter, QScrollArea,
    QTextEdit, QFileDialog, QMessageBox, QLineEdit,
)
from PySide6.QtCore import Qt, Signal

from ui.widgets.stat_card import StatCard
from ui.widgets.result_table import ResultTable
from ui.widgets.message_panel import MessagePanel


class ValidationPage(QWidget):
    """校验结果页面"""

    navigate_to_issues = Signal()
    autofix_applied = Signal(object)  # 修正后的 ValidationResult

    def __init__(self, parent=None):
        super().__init__(parent)
        self._val_result = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # 标题
        header = QLabel("校验结果")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("查看数据校验详情，异常行已高亮标注")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # 消息
        self.message = MessagePanel()
        layout.addWidget(self.message)

        # ---- 统计卡片 ----
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)

        self.card_total = StatCard("总人数", "0", "", "blue")
        self.card_normal = StatCard("正常", "0", "", "green")
        self.card_issues = StatCard("异常", "0", "", "red")
        self.card_critical = StatCard("严重错误", "0", "", "red")
        self.card_warning = StatCard("一般错误", "0", "", "amber")
        self.card_info = StatCard("风险提示", "0", "", "blue")

        cards_row.addWidget(self.card_total)
        cards_row.addWidget(self.card_normal)
        cards_row.addWidget(self.card_issues)
        cards_row.addWidget(self.card_critical)
        cards_row.addWidget(self.card_warning)
        cards_row.addWidget(self.card_info)
        layout.addLayout(cards_row)

        # ---- 筛选栏 ----
        filter_row = QHBoxLayout()
        filter_row.setSpacing(12)

        filter_row.addWidget(QLabel("异常级别:"))
        self.severity_combo = QComboBox()
        self.severity_combo.addItems(["全部", "严重错误", "一般错误", "风险提示"])
        self.severity_combo.currentTextChanged.connect(self._apply_filters)
        self.severity_combo.setFixedWidth(140)
        filter_row.addWidget(self.severity_combo)

        filter_row.addWidget(QLabel("班级:"))
        self.class_combo = QComboBox()
        self.class_combo.addItem("全部")
        self.class_combo.currentTextChanged.connect(self._apply_filters)
        self.class_combo.setFixedWidth(160)
        filter_row.addWidget(self.class_combo)

        filter_row.addWidget(QLabel("搜索:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("输入姓名或学号...")
        self.search_input.textChanged.connect(self._apply_filters)
        self.search_input.setFixedWidth(160)
        filter_row.addWidget(self.search_input)

        filter_row.addStretch()
        layout.addLayout(filter_row)

        # ---- 主内容: 表格 + 详情 ----
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # 左边: 数据表格
        table_frame = QFrame()
        table_frame.setObjectName("stat_card")
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)

        self.table = ResultTable()
        self.table.row_clicked.connect(self._on_row_clicked)
        table_layout.addWidget(self.table)

        splitter.addWidget(table_frame)

        # 右边: 异常详情
        detail_frame = QFrame()
        detail_frame.setObjectName("stat_card")
        detail_frame.setMinimumWidth(300)
        detail_frame.setMaximumWidth(420)
        detail_layout = QVBoxLayout(detail_frame)
        detail_layout.setContentsMargins(12, 12, 12, 12)
        detail_layout.setSpacing(8)

        detail_title = QLabel("异常详情")
        detail_layout.addWidget(detail_title)

        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setPlaceholderText("点击表格中的行查看异常详情...")
        detail_layout.addWidget(self.detail_text)

        # 查看发展阶段按钮
        self.btn_view_stage = QPushButton("🔍 查看发展阶段")
        self.btn_view_stage.setObjectName("primary_btn")
        self.btn_view_stage.setToolTip("查看该人员的五阶段发展进度")
        self.btn_view_stage.clicked.connect(self._on_view_stage)
        self.btn_view_stage.setEnabled(False)
        detail_layout.addWidget(self.btn_view_stage)

        splitter.addWidget(detail_frame)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter, 1)

        # ---- 操作栏 ----
        action_row = QHBoxLayout()
        action_row.setSpacing(12)

        self.btn_autofix = QPushButton("一键修正")
        self.btn_autofix.setObjectName("success_btn")
        self.btn_autofix.setToolTip("自动修正低风险格式问题（空格、日期格式、全角半角）")
        self.btn_autofix.clicked.connect(self._on_autofix)
        action_row.addWidget(self.btn_autofix)

        btn_export_norm = QPushButton("导出规范化表")
        btn_export_norm.setObjectName("secondary_btn")
        btn_export_norm.clicked.connect(lambda: self._export("normalized"))
        action_row.addWidget(btn_export_norm)

        btn_export_marked = QPushButton("导出带标记表")
        btn_export_marked.setObjectName("secondary_btn")
        btn_export_marked.clicked.connect(lambda: self._export("marked"))
        action_row.addWidget(btn_export_marked)

        btn_export_issues = QPushButton("导出问题清单")
        btn_export_issues.setObjectName("primary_btn")
        btn_export_issues.clicked.connect(lambda: self._export("issues"))
        action_row.addWidget(btn_export_issues)

        action_row.addStretch()

        btn_view_issues = QPushButton("查看问题清单")
        btn_view_issues.setObjectName("success_btn")
        btn_view_issues.clicked.connect(self.navigate_to_issues.emit)
        action_row.addWidget(btn_view_issues)

        layout.addLayout(action_row)

    def load_result(self, val_result):
        """加载校验结果"""
        self._val_result = val_result

        # 更新卡片
        self.card_total.set_value(val_result.total_count)
        self.card_normal.set_value(val_result.normal_count)
        self.card_issues.set_value(val_result.issue_count)
        self.card_critical.set_value(val_result.critical_count)
        self.card_warning.set_value(val_result.warning_count)
        self.card_info.set_value(val_result.info_count)

        # 构建显示列
        display_cols = [c for c in val_result.headers if c is not None and not c.startswith("_")]
        clean_data = [
            {k: v for k, v in row.items() if k is not None and not k.startswith("_")}
            for row in val_result.normalized_data
        ]

        # 加载表格
        self.table.load_data(clean_data, columns=display_cols, issues=val_result.issues)

        # 填充班级筛选
        self.class_combo.blockSignals(True)
        self.class_combo.clear()
        self.class_combo.addItem("全部")
        classes = set()
        for row in val_result.normalized_data:
            cls = row.get("班级", "")
            if cls:
                classes.add(str(cls))
        for c in sorted(classes):
            self.class_combo.addItem(c)
        self.class_combo.blockSignals(False)

        # 清空详情
        self.detail_text.clear()

        self.message.show_message(
            f"已加载校验结果: {val_result.table_type_name}, "
            f"{val_result.total_count} 条数据, {val_result.issue_count} 条异常",
            "info",
            auto_hide_ms=5000,
        )

    def _on_row_clicked(self, row: int):
        """点击表格行，显示该行异常详情"""
        if not self._val_result:
            return

        data_row_index = row + 1  # 行号从 1 开始
        row_issues = [i for i in self._val_result.issues if i.row_index == data_row_index]

        # 保存当前选中行数据，供"查看发展阶段"按钮使用
        self._selected_row_data = self._val_result.normalized_data[row] if row < len(self._val_result.normalized_data) else {}
        self._selected_row_issues = row_issues
        self.btn_view_stage.setEnabled(True)

        if not row_issues:
            name = self._selected_row_data.get("姓名", f"行{data_row_index}")
            self.detail_text.setHtml(
                f"<h3>{name} (行 {data_row_index})</h3>"
                f"<p style='color: #16a34a;'>该行数据正常，无异常</p>"
            )
            return

        name = row_issues[0].person_name
        html = f"<h3>{name} (行 {data_row_index})</h3>"
        html += f"<p style='color: #64748b;'>共 {len(row_issues)} 条异常</p><hr>"

        for issue in row_issues:
            color_map = {"严重错误": "#dc2626", "一般错误": "#d97706", "风险提示": "#2563eb"}
            color = color_map.get(issue.severity, "#475569")
            html += f"""
            <div style='margin: 8px 0; padding: 8px; background: #f8fafc; border-radius: 6px; border-left: 3px solid {color};'>
                <span style='color: {color}; font-weight: bold;'>[{issue.severity}]</span>
                <strong>{issue.field_name}</strong><br>
                <span style='color: #64748b;'>原始值: {issue.original_value}</span><br>
                <span>{issue.message}</span><br>
            """
            if issue.suggestion:
                html += f"<span style='color: #16a34a;'>{issue.suggestion}</span><br>"
            if issue.rule_basis:
                html += f"<span style='color: #94a3b8; font-size: 11px;'>{issue.rule_basis}</span>"
            html += "</div>"

        self.detail_text.setHtml(html)

    def _apply_filters(self):
        """应用全部筛选条件：异常级别、班级、搜索关键字"""
        if not self._val_result:
            return

        severity = self.severity_combo.currentText()
        class_name = self.class_combo.currentText()
        keyword = self.search_input.text().strip().lower()

        # 找出满足异常级别的行
        severity_rows = set()
        if severity != "全部":
            for issue in self._val_result.issues:
                if issue.severity == severity:
                    severity_rows.add(issue.row_index - 1)
        else:
            severity_rows = set(range(len(self._val_result.normalized_data)))

        for r in range(self.table.rowCount()):
            if r >= len(self._val_result.normalized_data):
                continue
                
            row_data = self._val_result.normalized_data[r]
            
            # 1. 班级筛选
            match_class = True
            if class_name != "全部":
                match_class = str(row_data.get("班级", "")) == class_name

            # 2. 搜索关键字筛选 (姓名或学号)
            match_search = True
            if keyword:
                name = str(row_data.get("姓名", "")).lower()
                student_id = str(row_data.get("学号", "")).lower()
                id_number = str(row_data.get("身份证号", "")).lower()
                match_search = (keyword in name) or (keyword in student_id) or (keyword in id_number)
                
            # 3. 异常级别筛选
            match_severity = r in severity_rows

            hide = not (match_class and match_search and match_severity)
            self.table.setRowHidden(r, hide)

    def _on_autofix(self):
        """一键修正低风险格式问题"""
        if not self._val_result:
            self.message.show_message("请先导入并校验文件", "warning", 3000)
            return

        # 扫描可修正项：利用规范化记录中的修正信息
        from core.normalizer import normalize_row, clean_text, normalize_date_field, full_to_half

        fix_items = []
        for r, row in enumerate(self._val_result.original_data):
            row_index = r + 1
            person_name = str(row.get("姓名", "")).strip() or f"行{row_index}"

            for field_name, value in row.items():
                if field_name.startswith("_") or value is None:
                    continue

                original_str = str(value).strip() if value else ""
                if not original_str:
                    continue

                # 检查空格问题
                if isinstance(value, str) and (value != value.strip() or "  " in value):
                    fixed = clean_text(value)
                    if fixed and fixed != original_str:
                        fix_items.append({
                            "row_index": row_index,
                            "person_name": person_name,
                            "field_name": field_name,
                            "original_value": value,
                            "fixed_value": fixed,
                            "fix_type": "去除多余空格",
                        })
                        continue

                # 检查全角字符
                if isinstance(value, str):
                    half = full_to_half(value)
                    if half != value:
                        fix_items.append({
                            "row_index": row_index,
                            "person_name": person_name,
                            "field_name": field_name,
                            "original_value": value,
                            "fixed_value": half.strip(),
                            "fix_type": "全角转半角",
                        })
                        continue

        if not fix_items:
            self.message.show_message("没有检测到可自动修正的格式问题", "success", 3000)
            return

        # 弹出预览对话框
        from ui.widgets.fix_preview_dialog import FixPreviewDialog
        dialog = FixPreviewDialog(fix_items, self)
        if dialog.exec() and dialog.accepted_fixes:
            self._apply_fixes(fix_items)

    def _apply_fixes(self, fix_items):
        """应用修正并重新校验"""
        # 修改 original_data 中对应的字段
        for item in fix_items:
            row_idx = item["row_index"] - 1
            if row_idx < len(self._val_result.original_data):
                self._val_result.original_data[row_idx][item["field_name"]] = item["fixed_value"]

        # 重新校验
        try:
            from app.import_service import ImportResult
            from app.validation_service import ValidationService

            import_result = ImportResult(
                success=True,
                file_name=self._val_result.file_name,
                table_type=self._val_result.table_type,
                table_type_name=self._val_result.table_type_name,
                headers=self._val_result.headers,
                data=self._val_result.original_data,
                record_count=len(self._val_result.original_data),
            )

            val_svc = ValidationService()
            new_result = val_svc.validate(import_result)

            # 通知主窗口更新
            self.load_result(new_result)
            self._val_result = new_result

            # 通知发出信号以更新其他页面
            self.autofix_applied.emit(new_result)

            self.message.show_message(
                f"已修正 {len(fix_items)} 处格式问题，重新校验完成",
                "success",
                auto_hide_ms=5000,
            )
        except Exception as e:
            self.message.show_message(f"修正后重新校验失败: {str(e)}", "error")

    def _export(self, export_type: str):
        """导出操作"""
        if not self._val_result:
            self.message.show_message("请先导入并校验文件", "warning", 3000)
            return

        directory = QFileDialog.getExistingDirectory(self, "选择导出目录")
        if not directory:
            return

        try:
            from app.export_service import ExportService
            export_svc = ExportService()

            if export_type == "normalized" or export_type == "marked" or export_type == "issues":
                result = export_svc.export_all(self._val_result, directory)
                self.message.show_message(
                    f"导出成功: {result.message}",
                    "success",
                    auto_hide_ms=5000,
                )
            else:
                self.message.show_message("未知导出类型", "error", 3000)
        except Exception as e:
            self.message.show_message(f"导出失败: {str(e)}", "error")

    def _on_view_stage(self):
        """弹出个人发展阶段面板"""
        if not hasattr(self, '_selected_row_data') or not self._selected_row_data:
            self.message.show_message("请先点击表格中的某一行", "warning", 3000)
            return

        from ui.widgets.member_stage_panel import MemberStagePanelDialog

        # 将 Issue 对象转为 dict 列表，便于 MemberStagePanel 处理
        issues_dicts = []
        for issue in self._selected_row_issues:
            issues_dicts.append({
                "rule_code": getattr(issue, "rule_code", ""),
                "field_name": getattr(issue, "field_name", ""),
                "severity": getattr(issue, "severity", ""),
                "message": getattr(issue, "message", ""),
            })

        dlg = MemberStagePanelDialog(self._selected_row_data, issues_dicts, parent=self)
        dlg.exec()
