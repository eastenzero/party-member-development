"""
member_stage_panel.py — 个人发展阶段面板（卡片流版）

仿照仪表盘 StageFlowWidget25 的横排卡片+阶段横幅风格，
展示某个候选人当前所处阶段及各条件满足情况。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QDialog, QDialogButtonBox, QSizePolicy,
)
from PySide6.QtCore import Qt


# ──────────────────────────────────────────────────────────
# 阶段定义（五阶段 + 每个阶段的条件项描述）
# ──────────────────────────────────────────────────────────
STAGES_PERSONAL = [
    {
        "id": 1,
        "full": "阶段一：提交入党申请书",
        "phase_title": "一、提交入党申请书",
        "conditions": [
            ("ACT_AGE_18",    "年满18周岁（具体到年月日）"),
            ("ACT_TALK_1M",   "党支部一个月内派人谈话"),
        ],
    },
    {
        "id": 2,
        "full": "阶段二：入党积极分子的确定和培养教育",
        "phase_title": "二、入党积极分子的确定和培养教育",
        "conditions": [
            ("ACT_PUBLICITY_7D", "确定积极分子后公示7天"),
            ("ACT_ACTIVIST_2M",  "从申请书到确定积极分子满2个月"),
        ],
    },
    {
        "id": 3,
        "full": "阶段三：发展对象的确定和考察",
        "phase_title": "三、发展对象的确定和考察",
        "conditions": [
            ("DEV_TRAIN_1Y",      "入党积极分子培养教育满1年"),
            ("DEV_VOTE_LOGIC",    "投票人数=赞成+反对+弃权"),
            ("DEV_VOTE_MAJORITY", "反对票+弃权票合计≤投票人数20%"),
        ],
    },
    {
        "id": 4,
        "full": "阶段四：预备党员的接收",
        "phase_title": "四、预备党员的接收",
        "conditions": [
            ("PRE_DEV_2M",    "发展对象到接收不超过2个月"),
            ("PRE_ID_FORMAT", "身份证号格式合规（18位）"),
            ("PRE_ID_BIRTH",  "身份证号与出生日期一致"),
        ],
    },
    {
        "id": 5,
        "full": "阶段五：预备党员的教育考察与转正",
        "phase_title": "五、预备党员的教育考察与转正",
        "conditions": [
            ("FULL_PROBATION_1Y", "预备期满1年方可转正"),
            ("FULL_ID_FORMAT",    "身份证号格式合规（18位）"),
        ],
    },
]


# ──────────────────────────────────────────────────────────
# 子组件
# ──────────────────────────────────────────────────────────

class PhaseHeader(QFrame):
    """阶段横幅标题 — 红色/橙色/灰色胶囊"""

    def __init__(self, title: str, status: str = "pending", parent=None):
        super().__init__(parent)
        self.setFixedHeight(36)
        if status in ("done", "ok"):
            bg = "#dc2626"
        elif status == "warn":
            bg = "#d97706"
        else:
            bg = "#94a3b8"
        self.setStyleSheet(f"""
            PhaseHeader {{
                background-color: {bg};
                border-radius: 18px;
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        lbl = QLabel(title)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet(
            "color: #ffffff; font-size: 13px; font-weight: bold; background: transparent;"
        )
        layout.addWidget(lbl)


class ConditionCard(QFrame):
    """单个条件检查卡片（仿 StepCard 风格）"""

    def __init__(self, number: str, text: str, status: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(52)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 左侧编号徽章
        badge = QLabel(number)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedWidth(38)

        # 中间文本
        text_lbl = QLabel(text)
        text_lbl.setWordWrap(True)
        text_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        # 右侧状态图标
        icon_map = {"done": "✓", "warn": "✗", "pending": "○"}
        icon_lbl = QLabel(icon_map.get(status, "○"))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setFixedWidth(30)

        layout.addWidget(badge)
        layout.addWidget(text_lbl, 1)
        layout.addWidget(icon_lbl)

        if status == "done":
            border, badge_bg, card_bg, text_fg, icon_fg = (
                "#dc2626", "#dc2626", "#fef2f2", "#991b1b", "#16a34a"
            )
        elif status == "warn":
            border, badge_bg, card_bg, text_fg, icon_fg = (
                "#d97706", "#d97706", "#fffbeb", "#92400e", "#dc2626"
            )
        else:
            border, badge_bg, card_bg, text_fg, icon_fg = (
                "#cbd5e1", "#94a3b8", "#f8fafc", "#64748b", "#94a3b8"
            )

        self.setStyleSheet(f"""
            ConditionCard {{
                border: 2px solid {border};
                border-radius: 8px;
                background-color: {card_bg};
            }}
        """)
        badge.setStyleSheet(f"""
            background-color: {badge_bg};
            color: #ffffff;
            font-size: 12px;
            font-weight: bold;
            border-top-left-radius: 6px;
            border-bottom-left-radius: 6px;
        """)
        text_lbl.setStyleSheet(f"""
            color: {text_fg};
            font-size: 12px;
            font-weight: bold;
            padding: 4px 8px;
            background: transparent;
        """)
        icon_lbl.setStyleSheet(f"""
            color: {icon_fg};
            font-size: 14px;
            font-weight: bold;
            background: transparent;
        """)


class ArrowLabel(QLabel):
    """方向箭头"""

    def __init__(self, direction: str = "right", parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText({"right": "➤", "left": "◄", "down": "▼"}.get(direction, "➤"))
        self.setStyleSheet(
            "color: #dc2626; font-size: 16px; background: transparent; border: none;"
        )
        if direction == "down":
            self.setFixedHeight(22)
        else:
            self.setFixedWidth(28)
            self.setFixedHeight(52)


# ──────────────────────────────────────────────────────────
# 主面板
# ──────────────────────────────────────────────────────────

class MemberStagePanel(QWidget):
    """个人发展阶段详情面板（卡片流版）"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(6)

        # 姓名标题
        self.name_label = QLabel("— 请选择人员 —")
        self.name_label.setObjectName("page_header")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.addWidget(self.name_label)

        self.stage_label = QLabel("")
        self.stage_label.setObjectName("page_subheader")
        self.stage_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.addWidget(self.stage_label)

        # 图例行
        legend = QHBoxLayout()
        legend.setSpacing(16)
        legend.addStretch()
        for color, label in [("#dc2626", "已完成"), ("#d97706", "存在问题"), ("#94a3b8", "未开始")]:
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 14px; background: transparent;")
            txt = QLabel(label)
            txt.setStyleSheet("color: #64748b; font-size: 12px; background: transparent;")
            legend.addWidget(dot)
            legend.addWidget(txt)
        legend.addStretch()
        outer.addLayout(legend)

        # 滚动区域（放卡片流）
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self._flow_container = QWidget()
        self._flow_layout = QVBoxLayout(self._flow_container)
        self._flow_layout.setContentsMargins(12, 8, 12, 8)
        self._flow_layout.setSpacing(4)
        scroll.setWidget(self._flow_container)
        outer.addWidget(scroll, 1)

    # ── 数据加载 ────────────────────────────────────────────

    def load_member(self, row_data: dict, issues: list):
        name = row_data.get("姓名", "未知")
        self.name_label.setText(f"{name}  的发展阶段概览")

        issue_rules: set = set()
        for issue in issues:
            rc = (issue.get("rule_code") if isinstance(issue, dict)
                  else getattr(issue, "rule_code", None))
            if rc:
                issue_rules.add(rc)

        stage_status: dict = {}
        current_stage: int = 0

        for stage in STAGES_PERSONAL:
            sid = stage["id"]
            rule_codes = {c[0] for c in stage["conditions"]}
            has_data = self._stage_has_data(sid, row_data)
            has_issue = bool(issue_rules & rule_codes)

            if not has_data:
                stage_status[sid] = "pending"
            elif has_issue:
                stage_status[sid] = "warn"
                if current_stage == 0:
                    current_stage = sid
            else:
                stage_status[sid] = "done"

        if current_stage == 0:
            for stage in reversed(STAGES_PERSONAL):
                if stage_status.get(stage["id"]) == "done":
                    current_stage = stage["id"]
                    break

        if current_stage > 0 and stage_status.get(current_stage) == "done":
            stage_status[current_stage] = "ok"

        stage_name = next(
            (s["full"] for s in STAGES_PERSONAL if s["id"] == current_stage),
            "未知阶段"
        )
        self.stage_label.setText(f"当前阶段：{stage_name}")
        self._render_flow(stage_status, issue_rules)

    def _stage_has_data(self, stage_id: int, row: dict) -> bool:
        checks = {
            1: ["入党申请书时间(年月日)", "入党申请书时间（年月日）"],
            2: ["确定为入党积极分子时间(年月日)", "确定为入党积极分子时间（年月日）"],
            3: ["确定为发展对象时间(年月日)", "确定为发展对象时间（年月日）"],
            4: ["入党时间(年月日)", "入党时间（年月日）"],
            5: ["转正时间(年月日)", "转正时间（年月日）", "预备期满时间（年月日）"],
        }
        for field in checks.get(stage_id, []):
            if row.get(field):
                return True
        return False

    # ── 渲染 ────────────────────────────────────────────────

    def _render_flow(self, stage_status: dict, issue_rules: set):
        # 清空旧卡片
        while self._flow_layout.count():
            item = self._flow_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        for i, stage in enumerate(STAGES_PERSONAL):
            sid = stage["id"]
            status = stage_status.get(sid, "pending")

            # 阶段横幅（居中显示，宽度约 60%）
            header_row = QHBoxLayout()
            header_row.addStretch(1)
            header = PhaseHeader(stage["phase_title"], status)
            header.setMinimumWidth(400)
            header_row.addWidget(header, 3)
            header_row.addStretch(1)
            self._flow_layout.addLayout(header_row)
            self._flow_layout.addSpacing(6)

            # 条件卡片横排
            conds = stage["conditions"]
            row_layout = QHBoxLayout()
            row_layout.setSpacing(0)
            row_layout.setContentsMargins(0, 0, 0, 0)

            for j, (rule_code, desc) in enumerate(conds):
                if j > 0:
                    row_layout.addWidget(ArrowLabel("right"))
                if status == "pending":
                    card_status = "pending"
                elif rule_code in issue_rules:
                    card_status = "warn"
                else:
                    card_status = "done"
                card = ConditionCard(f"{j+1:02d}", desc, card_status)
                row_layout.addWidget(card, 1)

            self._flow_layout.addLayout(row_layout)

            # 阶段间向下箭头
            if i < len(STAGES_PERSONAL) - 1:
                self._flow_layout.addSpacing(4)
                self._flow_layout.addWidget(
                    ArrowLabel("down"), alignment=Qt.AlignmentFlag.AlignLeft
                )
                self._flow_layout.addSpacing(4)

        self._flow_layout.addStretch()


# ──────────────────────────────────────────────────────────
# 对话框包装
# ──────────────────────────────────────────────────────────

class MemberStagePanelDialog(QDialog):
    """将 MemberStagePanel 包装为可弹出的对话框"""

    def __init__(self, row_data: dict, issues: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("发展党员阶段详情 - 党务智检")
        self.setMinimumSize(760, 620)
        self.resize(880, 700)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 12)
        layout.setSpacing(8)

        self.panel = MemberStagePanel()
        self.panel.load_member(row_data, issues)
        layout.addWidget(self.panel)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)
