"""
stage_flow_widget.py — 25步发展党员全流程图（QWidget 布局版）

参考 party-membership-flowchart 项目的 React 实现，
用 QWidget 网格布局代替 QPainter 自绘，确保稳定渲染。
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QSizePolicy, QScrollArea, QGridLayout,
)
from PySide6.QtCore import Qt, Signal


# ── 25 步数据 ─────────────────────────────────
PHASES = [
    {
        "title": "一、申请入党",
        "rows": [
            [("01", "递交入党申请书"), ("02", "党组织派人谈话")],
        ],
    },
    {
        "title": "二、入党积极分子的确定和培养教育",
        "rows": [
            [("05", "指定培养联系人"), ("04", "上级党委备案"), ("03", "推荐和确定入党积极分子")],
            [("06", "培养教育考察")],
        ],
        "row_dirs": ["left", "single"],
    },
    {
        "title": "三、发展对象的确定和考察",
        "rows": [
            [("07", "确认发展对象"), ("08", "报上级党委备案"), ("09", "确认入党介绍人")],
            [("11", "开展集中培训"), ("10", "进行政治审查")],
        ],
        "row_dirs": ["right", "left"],
    },
    {
        "title": "四、预备党员的接收",
        "rows": [
            [("12", "支部委员会审查"), ("13", "上级党委预审"), ("14", "填写入党志愿书"), ("15", "支部大会讨论")],
            [("18", "报上一级党委备案"), ("17", "上级党委审批"), ("16", "上级党委派人谈话")],
        ],
        "row_dirs": ["right", "left"],
    },
    {
        "title": "五、预备党员的教育考察和转正",
        "rows": [
            [("19", "编入党支部和党小组"), ("20", "入党宣誓"), ("21", "继续教育考察"), ("22", "提出转正申请")],
            [("25", "材料归档"), ("24", "上级党委审批"), ("23", "支部大会讨论")],
        ],
        "row_dirs": ["right", "left"],
    },
]


class StepCard(QFrame):
    """单个步骤卡片"""
    clicked = Signal(str)

    def __init__(self, step_id: str, title: str, parent=None):
        super().__init__(parent)
        self.step_id = step_id
        self._status = "pending"
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(48)
        self.setMinimumWidth(100)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 编号区
        self.badge = QLabel(step_id)
        self.badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge.setFixedWidth(36)
        layout.addWidget(self.badge)

        # 标题区
        self.title_label = QLabel(title)
        self.title_label.setWordWrap(True)
        layout.addWidget(self.title_label, 1)

        self._apply_style()

    def set_status(self, status: str):
        self._status = status
        self._apply_style()

    def _apply_style(self):
        if self._status == "normal":
            border_color = "#c0392b"
            badge_bg = "#c0392b"
            badge_fg = "#ffffff"
            title_bg = "#fef2f2"
            title_fg = "#8B1A1A"
        elif self._status == "warn":
            border_color = "#d4a017"
            badge_bg = "#d4a017"
            badge_fg = "#ffffff"
            title_bg = "#fffbeb"
            title_fg = "#92400e"
        else:
            border_color = "#cbd5e1"
            badge_bg = "#94a3b8"
            badge_fg = "#ffffff"
            title_bg = "#f8fafc"
            title_fg = "#475569"

        self.setStyleSheet(f"""
            StepCard {{
                border: 2px solid {border_color};
                border-radius: 8px;
                background-color: {title_bg};
            }}
            StepCard:hover {{
                border-color: #c8a951;
                background-color: #fffdf0;
            }}
        """)
        self.badge.setStyleSheet(f"""
            background-color: {badge_bg};
            color: {badge_fg};
            font-size: 13px;
            font-weight: bold;
            border-top-left-radius: 6px;
            border-bottom-left-radius: 6px;
            padding: 2px;
        """)
        self.title_label.setStyleSheet(f"""
            color: {title_fg};
            font-size: 11px;
            font-weight: bold;
            padding: 4px 8px;
            background: transparent;
        """)

    def mousePressEvent(self, event):
        self.clicked.emit(self.step_id)


class ArrowLabel(QLabel):
    """箭头标签"""
    def __init__(self, direction="right", parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrows = {"right": "➤", "left": "◄", "down": "▼"}
        self.setText(arrows.get(direction, "➤"))
        self.setStyleSheet("color: #c0392b; font-size: 18px; background: transparent; border: none;")
        if direction == "down":
            self.setFixedHeight(24)
        else:
            self.setFixedWidth(28)
            self.setFixedHeight(48)


class PhaseHeader(QFrame):
    """阶段横幅标题"""
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setFixedHeight(36)
        self.setStyleSheet("""
            PhaseHeader {
                background-color: #c0392b;
                border-radius: 18px;
                border: 3px solid #ffffff;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        lbl = QLabel(title)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: #ffffff; font-size: 14px; font-weight: bold; background: transparent;")
        layout.addWidget(lbl)


class StageFlowWidget25(QWidget):
    """25步流程图组件（QWidget 布局版）"""

    stage_clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cards = {}
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(0)

        for phase_i, phase in enumerate(PHASES):
            row_dirs = phase.get("row_dirs", ["right"] * len(phase["rows"]))

            # 阶段横幅
            header = PhaseHeader(phase["title"])
            main_layout.addWidget(header, alignment=Qt.AlignmentFlag.AlignCenter)
            main_layout.addSpacing(8)

            for row_i, row in enumerate(phase["rows"]):
                direction = row_dirs[row_i] if row_i < len(row_dirs) else "right"

                row_layout = QHBoxLayout()
                row_layout.setSpacing(0)
                row_layout.setContentsMargins(0, 0, 0, 0)

                if direction == "single":
                    # 单个卡片居左
                    card = StepCard(row[0][0], row[0][1])
                    card.clicked.connect(self.stage_clicked.emit)
                    self._cards[row[0][0]] = card
                    row_layout.addWidget(card)
                    row_layout.addStretch(2)
                elif direction == "right":
                    for col_i, (sid, title) in enumerate(row):
                        if col_i > 0:
                            row_layout.addWidget(ArrowLabel("right"))
                        card = StepCard(sid, title)
                        card.clicked.connect(self.stage_clicked.emit)
                        self._cards[sid] = card
                        row_layout.addWidget(card, 1)
                elif direction == "left":
                    for col_i, (sid, title) in enumerate(row):
                        if col_i > 0:
                            row_layout.addWidget(ArrowLabel("left"))
                        card = StepCard(sid, title)
                        card.clicked.connect(self.stage_clicked.emit)
                        self._cards[sid] = card
                        row_layout.addWidget(card, 1)

                main_layout.addLayout(row_layout)

                # 行间向下箭头
                if row_i < len(phase["rows"]) - 1:
                    down_arrow = ArrowLabel("down")
                    if direction == "right":
                        align = Qt.AlignmentFlag.AlignRight
                    else:
                        align = Qt.AlignmentFlag.AlignLeft
                    main_layout.addWidget(down_arrow, alignment=align)

            # 阶段间向下箭头
            if phase_i < len(PHASES) - 1:
                sep_arrow = ArrowLabel("down")
                main_layout.addWidget(sep_arrow, alignment=Qt.AlignmentFlag.AlignLeft)
                main_layout.addSpacing(4)

    def set_step_status(self, status: dict):
        """status: {"01": "normal"|"warn"|"pending", ...}"""
        for sid, st in status.items():
            if sid in self._cards:
                self._cards[sid].set_status(st)
