"""
rules_page.py — 规则配置页

以表格形式展示、编辑、启用/禁用规则，支持保存和重置。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QCheckBox, QMessageBox,
    QScrollArea, QFileDialog,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush

from ui.widgets.message_panel import MessagePanel


SEVERITY_COLORS = {
    "critical": QColor("#fecaca"),
    "warning": QColor("#fde68a"),
    "info": QColor("#bfdbfe"),
}


class RulesPage(QWidget):
    """规则配置页面"""

    def __init__(self, rule_config_service=None, parent=None):
        super().__init__(parent)
        self.rule_svc = rule_config_service
        self._rules = []
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # 标题
        header = QLabel("规则配置")
        header.setObjectName("page_header")
        layout.addWidget(header)

        sub = QLabel("查看和编辑校验规则，修改后实时生效")
        sub.setObjectName("page_subheader")
        layout.addWidget(sub)

        # 消息
        self.message = MessagePanel()
        layout.addWidget(self.message)

        # 筛选栏
        filter_row = QHBoxLayout()
        filter_row.setSpacing(12)

        filter_row.addWidget(QLabel("表格类型:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["全部", "入党积极分子", "发展对象", "预备党员", "预备党员转正"])
        self.type_combo.currentTextChanged.connect(self._on_filter)
        self.type_combo.setFixedWidth(160)
        filter_row.addWidget(self.type_combo)

        filter_row.addStretch()

        btn_import = QPushButton("导入规则")
        btn_import.setObjectName("secondary_btn")
        btn_import.clicked.connect(self._import_rules)
        filter_row.addWidget(btn_import)

        btn_export = QPushButton("导出规则")
        btn_export.setObjectName("secondary_btn")
        btn_export.clicked.connect(self._export_rules)
        filter_row.addWidget(btn_export)

        btn_reset = QPushButton("重置为默认")
        btn_reset.setObjectName("danger_btn")
        btn_reset.clicked.connect(self._reset_rules)
        filter_row.addWidget(btn_reset)

        btn_save = QPushButton("保存修改")
        btn_save.setObjectName("primary_btn")
        btn_save.clicked.connect(self._save_rules)
        filter_row.addWidget(btn_save)

        layout.addLayout(filter_row)

        # 规则表格
        self.table = QTableWidget()
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "启用", "规则编号", "规则名称", "适用表格", "严重级别",
            "发展阶段", "阶段内顺序", "规则描述", "阈值参数"
        ])
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(1, 120)
        self.table.setColumnWidth(2, 180)
        self.table.setColumnWidth(3, 120)
        self.table.setColumnWidth(4, 80)
        self.table.setColumnWidth(5, 80)
        self.table.setColumnWidth(6, 80)
        self.table.setColumnWidth(7, 280)
        layout.addWidget(self.table, 1)

    def refresh(self):
        """刷新规则列表"""
        if not self.rule_svc:
            return

        # 先尝试初始化默认规则
        try:
            self.rule_svc.init_default_rules()
        except Exception:
            pass

        self._rules = self.rule_svc.get_all_rules()
        self._load_table(self._rules)

    def _load_table(self, rules):
        """加载规则到表格（带阶段分组标题行）"""

        STAGE_NAMES = {
            1: "阶段一：提交入党申请书",
            2: "阶段二：入党积极分子的确定和培养教育",
            3: "阶段三：发展对象的确定和考察",
            4: "阶段四：预备党员的接收",
            5: "阶段五：预备党员的教育考察与转正",
            0: "继承条件（前置阶段满足即可）",
        }

        TYPE_MAP = {
            "activist": "入党积极分子",
            "development": "发展对象",
            "probationary": "预备党员",
            "full_member": "预备党员转正",
            "common": "通用",
        }

        SEVERITY_MAP = {
            "critical": "严重",
            "warning": "一般",
            "info": "提示",
        }

        # 按 stage 分组
        from collections import defaultdict
        grouped = defaultdict(list)
        for rule in rules:
            stage = rule.get("stage", 0)
            grouped[stage].append(rule)

        # 按阶段顺序排列：1→2→3→4→5，0放最后
        stage_order = sorted(grouped.keys(), key=lambda s: (s == 0, s))

        # 计算总行数：过滤后的规则数 + 分组标题行数
        total_rows = len(rules) + len(stage_order)
        self.table.setRowCount(total_rows)

        row_idx = 0
        # 保存 rule 对应的论表行索引，以便 _save_rules 正确曳取
        self._rule_row_map = {}  # table_row_idx -> rule dict

        for stage in stage_order:
            # --- 分组标题行 ---
            stage_name = STAGE_NAMES.get(stage, f"阶段 {stage}")
            header_item = QTableWidgetItem(f"│  {stage_name}")
            header_item.setFlags(Qt.ItemFlag.ItemIsEnabled)  # 不可选中不可编辑
            header_item.setBackground(QBrush(QColor("#c0392b")))
            header_item.setForeground(QBrush(QColor("#ffffff")))
            header_item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            self.table.setItem(row_idx, 0, header_item)
            self.table.setSpan(row_idx, 0, 1, 9)  # 合并单元格
            self.table.setRowHeight(row_idx, 28)
            row_idx += 1

            # --- 该阶段下的规则 ---
            stage_rules = sorted(grouped[stage], key=lambda r: r.get("stage_order", 0))
            for rule in stage_rules:
                self._rule_row_map[row_idx] = rule

                # 启用复选框
                cb = QCheckBox()
                cb.setChecked(bool(rule.get("enabled", 1)))
                cb_widget = QWidget()
                cb_layout = QHBoxLayout(cb_widget)
                cb_layout.addWidget(cb)
                cb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cb_layout.setContentsMargins(0, 0, 0, 0)
                self.table.setCellWidget(row_idx, 0, cb_widget)

                # 规则编号
                code_item = QTableWidgetItem(rule.get("rule_code", ""))
                code_item.setFlags(code_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_idx, 1, code_item)

                # 规则名称
                self.table.setItem(row_idx, 2, QTableWidgetItem(rule.get("rule_name", "")))

                # 适用表格
                table_type = rule.get("table_type", "")
                type_item = QTableWidgetItem(TYPE_MAP.get(table_type, table_type))
                type_item.setFlags(type_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_idx, 3, type_item)

                # 严重级别
                severity = rule.get("severity", "warning")
                sev_item = QTableWidgetItem(SEVERITY_MAP.get(severity, severity))
                bg = SEVERITY_COLORS.get(severity)
                if bg:
                    sev_item.setBackground(QBrush(bg))
                self.table.setItem(row_idx, 4, sev_item)

                # 发展阶段
                stage_val = rule.get("stage", 0)
                stage_str = f"阶段{stage_val}" if stage_val > 0 else "继承"
                stage_item = QTableWidgetItem(stage_str)
                stage_item.setFlags(stage_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_idx, 5, stage_item)

                # 阶段内顺序
                order_val = rule.get("stage_order", 0)
                order_str = str(order_val) if order_val > 0 else "-"
                order_item = QTableWidgetItem(order_str)
                order_item.setFlags(order_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(row_idx, 6, order_item)

                # 描述
                self.table.setItem(row_idx, 7, QTableWidgetItem(rule.get("description", "")))

                # 阈值
                self.table.setItem(row_idx, 8, QTableWidgetItem(rule.get("threshold_value", "")))

                row_idx += 1

    def _on_filter(self, type_text: str):
        """按类型筛选（隐蒙非目标展示，保留分组标题行）"""
        TYPE_REVERSE = {
            "入党积极分子": "activist",
            "发展对象": "development",
            "预备党员": "probationary",
            "预备党员转正": "full_member",
        }

        if type_text == "全部":
            for row in range(self.table.rowCount()):
                self.table.setRowHidden(row, False)
        else:
            target = TYPE_REVERSE.get(type_text, "")
            for row in range(self.table.rowCount()):
                rule = self._rule_row_map.get(row)
                if rule is None:
                    # 分组标题行，保持显示
                    self.table.setRowHidden(row, False)
                else:
                    self.table.setRowHidden(row, rule.get("table_type", "") != target)

    def _save_rules(self):
        """保存修改（只操作实际规则行，跳过分组标题行）"""
        if not self.rule_svc:
            return

        SEVERITY_REVERSE = {"严重": "critical", "一般": "warning", "提示": "info"}

        try:
            for row, rule in self._rule_row_map.items():
                # 获取启用状态
                cb_widget = self.table.cellWidget(row, 0)
                if cb_widget:
                    cb = cb_widget.findChild(QCheckBox)
                    enabled = cb.isChecked() if cb else True
                else:
                    enabled = True

                # 获取编辑后的值
                name_item = self.table.item(row, 2)
                sev_item = self.table.item(row, 4)
                desc_item = self.table.item(row, 7)
                thresh_item = self.table.item(row, 8)

                rule["rule_name"] = name_item.text() if name_item else rule.get("rule_name", "")
                raw_sev = sev_item.text() if sev_item else "warning"
                rule["severity"] = SEVERITY_REVERSE.get(raw_sev, raw_sev)
                rule["description"] = desc_item.text() if desc_item else rule.get("description", "")
                rule["threshold_value"] = thresh_item.text() if thresh_item else ""
                rule["enabled"] = enabled

                self.rule_svc.update_rule(rule)
                self.rule_svc.toggle_rule(rule["rule_code"], enabled)

            self.message.show_message("规则已保存", "success", 3000)
        except Exception as e:
            self.message.show_message(f"保存失败: {str(e)}", "error")

    def _reset_rules(self):
        """重置为默认规则"""
        reply = QMessageBox.question(
            self,
            "确认重置",
            "确定要重置所有规则为默认配置吗？\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.rule_svc.reset_to_defaults()
                self.refresh()
                self.message.show_message("已重置为默认规则", "success", 3000)
            except Exception as e:
                self.message.show_message(f"重置失败: {str(e)}", "error")

    def _export_rules(self):
        """导出规则为 JSON 文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出规则配置", "规则配置.json", "JSON 文件 (*.json)"
        )
        if not file_path:
            return
        try:
            import json
            rules = self.rule_svc.get_all_rules() if self.rule_svc else []
            export_data = []
            for r in rules:
                export_data.append({
                    "rule_code": r.get("rule_code", ""),
                    "rule_name": r.get("rule_name", ""),
                    "table_type": r.get("table_type", ""),
                    "description": r.get("description", ""),
                    "severity": r.get("severity", "warning"),
                    "enabled": bool(r.get("enabled", 1)),
                    "threshold_value": r.get("threshold_value", ""),
                })
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(export_data, f, ensure_ascii=False, indent=4)
            self.message.show_message(f"规则已导出: {file_path}", "success", 5000)
        except Exception as e:
            self.message.show_message(f"导出失败: {str(e)}", "error")

    def _import_rules(self):
        """从 JSON 文件导入规则"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入规则配置", "", "JSON 文件 (*.json)"
        )
        if not file_path:
            return
        try:
            import json
            with open(file_path, "r", encoding="utf-8") as f:
                rules_data = json.load(f)
            if not isinstance(rules_data, list):
                self.message.show_message("文件格式错误：应为 JSON 数组", "error")
                return
            count = 0
            for rule in rules_data:
                if "rule_code" in rule and "rule_name" in rule:
                    self.rule_svc.update_rule(rule)
                    count += 1
            self.refresh()
            self.message.show_message(f"已导入 {count} 条规则", "success", 5000)
        except Exception as e:
            self.message.show_message(f"导入失败: {str(e)}", "error")

