"""
member_stage_panel.py — 个人发展阶段面板（方案B）

展示某个党员候选人当前处于哪个阶段，
以及每个阶段内各项条件的满足情况（✅已满足 / ❌未满足 / ⏳待处理）。

使用示例：
    panel = MemberStagePanel()
    panel.load_member(member_data, issues_for_member)
    # 可嵌入到对话框或侧边栏中
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QDialog, QDialogButtonBox, QSizePolicy,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont,
    QPainterPath, QLinearGradient, QPolygonF,
)
from PySide6.QtCore import QPointF
import math


# ──────────────────────────────────────────────────────────
# 阶段定义（五阶段 + 每个阶段的条件项描述）
# ──────────────────────────────────────────────────────────
STAGES_PERSONAL = [
    {
        "id": 1,
        "short": "提交\n申请书",
        "full": "阶段一：提交入党申请书",
        "conditions": [
            ("ACT_AGE_18",    "年满18周岁（具体到年月日）"),
            ("ACT_TALK_1M",   "党支部一个月内派人谈话"),
        ],
    },
    {
        "id": 2,
        "short": "入党\n积极分子",
        "full": "阶段二：入党积极分子的确定和培养教育",
        "conditions": [
            ("ACT_PUBLICITY_7D", "确定积极分子后公示7天"),
            ("ACT_ACTIVIST_2M",  "从申请书到确定积极分子满2个月"),
        ],
    },
    {
        "id": 3,
        "short": "发展\n对象",
        "full": "阶段三：发展对象的确定和考察",
        "conditions": [
            ("DEV_TRAIN_1Y",     "入党积极分子培养教育满1年"),
            ("DEV_VOTE_LOGIC",   "投票人数=赞成+反对+弃权"),
            ("DEV_VOTE_MAJORITY","反对票+弃权票合计≤投票人数20%"),
        ],
    },
    {
        "id": 4,
        "short": "接收\n预备党员",
        "full": "阶段四：预备党员的接收",
        "conditions": [
            ("PRE_DEV_2M",    "发展对象到接收为预备党员不超过2个月"),
            ("PRE_ID_FORMAT", "身份证号格式合规（18位）"),
            ("PRE_ID_BIRTH",  "身份证号与出生日期一致"),
        ],
    },
    {
        "id": 5,
        "short": "转为\n正式党员",
        "full": "阶段五：预备党员的教育考察与转正",
        "conditions": [
            ("FULL_PROBATION_1Y", "预备期满1年方可转正"),
            ("FULL_ID_FORMAT",    "身份证号格式合规（18位）"),
        ],
    },
]

COLOR_RED     = QColor("#c0392b")
COLOR_ORANGE  = QColor("#e67e22")
COLOR_GREEN   = QColor("#27ae60")
COLOR_GRAY    = QColor("#bdc3c7")
COLOR_GOLD    = QColor("#c8a951")
COLOR_WHITE   = QColor("#ffffff")
COLOR_DARK    = QColor("#2c3e50")
COLOR_LIGHT   = QColor("#ecf0f1")


class PersonalStageFlow(QWidget):
    """
    个人版五阶段 S 形流程图。

    current_stage: 当前所处阶段（1~5），0 表示未知
    stage_status : { stage_id: "ok"|"warn"|"pending"|"done" }
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_stage = 0
        self._stage_status = {}
        self.setMinimumHeight(220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_data(self, current_stage: int, stage_status: dict):
        self._current_stage = current_stage
        self._stage_status = stage_status
        self.update()

    def _node_rects(self):
        w, h = self.width(), self.height()
        pad_x, pad_y = 55, 30
        nw, nh = 86, 58
        left_x  = pad_x + nw // 2
        right_x = w - pad_x - nw // 2
        row_h   = (h - 2 * pad_y - nh) // 2
        r1y = pad_y + nh // 2
        r2y = r1y + row_h + nh // 2
        r3y = r2y + row_h + nh // 2
        r3y = min(r3y, h - pad_y - nh // 2)
        return [
            (left_x,  r1y, nw, nh),
            (right_x, r1y, nw, nh),
            (right_x, r2y, nw, nh),
            (left_x,  r2y, nw, nh),
            (left_x,  r3y, nw, nh),
        ]

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rects = self._node_rects()

        # 箭头
        connections = [(0,1,"right"), (1,2,"down"), (2,3,"left"), (3,4,"down")]
        for si, di, d in connections:
            self._draw_arrow(painter, rects[si], rects[di], d)

        # 节点
        for i, rect in enumerate(rects):
            stage = STAGES_PERSONAL[i]
            sid = stage["id"]
            status = self._stage_status.get(sid, "pending")
            is_current = (sid == self._current_stage)
            self._draw_node(painter, rect, stage["short"], status, is_current, sid)

        painter.end()

    def _draw_arrow(self, painter, sr, dr, direction):
        sx, sy, sw, sh = sr
        dx, dy, dw, dh = dr
        hw_s, hh_s = sw//2, sh//2
        hw_d, hh_d = dw//2, dh//2

        if direction == "right":
            p1, p2 = (sx+hw_s, sy), (dx-hw_d, dy)
        elif direction == "left":
            p1, p2 = (sx-hw_s, sy), (dx+hw_d, dy)
        elif direction == "down":
            p1, p2 = (sx, sy+hh_s), (dx, dy-hh_d)
        else:
            return

        pen = QPen(QColor("#95a5a6"), 2)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor("#95a5a6")))
        painter.drawLine(int(p1[0]), int(p1[1]), int(p2[0]), int(p2[1]))

        angle = math.atan2(p2[1]-p1[1], p2[0]-p1[0])
        al, aa = 9, math.radians(25)
        arrow = QPolygonF([
            QPointF(*p2),
            QPointF(p2[0]-al*math.cos(angle-aa), p2[1]-al*math.sin(angle-aa)),
            QPointF(p2[0]-al*math.cos(angle+aa), p2[1]-al*math.sin(angle+aa)),
        ])
        painter.drawPolygon(arrow)

    def _draw_node(self, painter, rect, label, status, is_current, stage_id):
        cx, cy, nw, nh = rect
        hw, hh = nw//2, nh//2

        if status == "done":
            base_color = COLOR_GREEN
        elif status == "warn":
            base_color = COLOR_ORANGE
        elif status == "ok":
            base_color = COLOR_RED
        else:
            base_color = COLOR_GRAY

        path = QPainterPath()
        path.moveTo(cx, cy-hh)
        path.lineTo(cx+hw, cy)
        path.lineTo(cx, cy+hh)
        path.lineTo(cx-hw, cy)
        path.closeSubpath()

        grad = QLinearGradient(cx-hw, cy-hh, cx+hw, cy+hh)
        grad.setColorAt(0, base_color.lighter(130))
        grad.setColorAt(1, base_color)
        painter.setBrush(QBrush(grad))

        # 边框
        if is_current:
            pen = QPen(COLOR_GOLD, 3)
        else:
            pen = QPen(base_color.darker(130), 1.5)
        painter.setPen(pen)
        painter.drawPath(path)

        # 阶段标签
        painter.setPen(QPen(COLOR_WHITE))
        font = QFont("Microsoft YaHei UI", 7, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(
            int(cx-hw+3), int(cy-hh+4), int(nw-6), int(nh-4),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, label
        )

        # 当前阶段标注
        if is_current:
            tag_font = QFont("Microsoft YaHei UI", 7)
            painter.setFont(tag_font)
            painter.setPen(QPen(COLOR_GOLD))
            painter.drawText(
                int(cx-hw), int(cy+hh+2), int(nw), 16,
                Qt.AlignmentFlag.AlignCenter, "▲ 当前"
            )

        # 状态图标（右上角）
        icon_map = {"done": "✓", "warn": "!", "ok": "✓", "pending": ""}
        icon = icon_map.get(status, "")
        if icon:
            ic_x = cx + hw - 10
            ic_y = cy - hh - 4
            ic_font = QFont("Microsoft YaHei UI", 8, QFont.Weight.Bold)
            painter.setFont(ic_font)
            ic_color = COLOR_GREEN if status in ("done", "ok") else COLOR_ORANGE
            painter.setPen(QPen(ic_color))
            painter.drawText(int(ic_x-8), int(ic_y-8), 16, 16,
                             Qt.AlignmentFlag.AlignCenter, icon)


class MemberStagePanel(QWidget):
    """
    个人发展阶段详情面板。
    
    嵌入规则：
        panel = MemberStagePanel(parent=some_widget)
        panel.load_member(row_data, issues_list)
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # 姓名标题
        self.name_label = QLabel("— 请选择人员 —")
        self.name_label.setObjectName("page_header")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.name_label)

        self.stage_label = QLabel("")
        self.stage_label.setObjectName("page_subheader")
        self.stage_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.stage_label)

        # 流程图
        self.flow = PersonalStageFlow()
        layout.addWidget(self.flow)

        # 条件详情滚动区
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setMinimumHeight(200)

        self.detail_container = QWidget()
        self.detail_layout = QVBoxLayout(self.detail_container)
        self.detail_layout.setContentsMargins(8, 8, 8, 8)
        self.detail_layout.setSpacing(6)
        scroll.setWidget(self.detail_container)
        layout.addWidget(scroll, 1)

    def load_member(self, row_data: dict, issues: list):
        """
        加载一个成员的数据并渲染阶段面板。

        Args:
            row_data: 该成员的原始数据行（dict）
            issues:   该成员的问题列表（list of Issue/dict）
        """
        name = row_data.get("姓名", "未知")
        self.name_label.setText(f"📋 {name}  的发展阶段概览")

        # 整理有问题的规则编码集合
        issue_rules: set = set()
        for issue in issues:
            rc = issue.get("rule_code") if isinstance(issue, dict) else getattr(issue, "rule_code", None)
            if rc:
                issue_rules.add(rc)

        # 判断每个阶段状态
        stage_status = {}
        current_stage = 0

        for stage in STAGES_PERSONAL:
            sid = stage["id"]
            conds = stage["conditions"]
            rule_codes = {c[0] for c in conds}
            has_issue = bool(issue_rules & rule_codes)

            # 判断该阶段是否有任何数据（简单判断：看是否有相关日期字段）
            has_data = self._stage_has_data(sid, row_data)

            if not has_data:
                stage_status[sid] = "pending"
            elif has_issue:
                stage_status[sid] = "warn"
                if current_stage == 0:
                    current_stage = sid
            else:
                stage_status[sid] = "done"

        if current_stage == 0:
            # 全部通过，取最高已有数据的阶段
            for stage in reversed(STAGES_PERSONAL):
                if stage_status.get(stage["id"]) == "done":
                    current_stage = stage["id"]
                    break

        # 当前阶段标为"ok"（当前处理中但无问题）
        if current_stage > 0 and stage_status.get(current_stage) == "done":
            stage_status[current_stage] = "ok"

        stage_name = next((s["full"] for s in STAGES_PERSONAL if s["id"] == current_stage), "未知阶段")
        self.stage_label.setText(f"当前阶段：{stage_name}")

        self.flow.set_data(current_stage, stage_status)

        # 渲染条件详情
        self._render_conditions(stage_status, issue_rules)

    def _stage_has_data(self, stage_id: int, row: dict) -> bool:
        """按阶段判断该成员是否有相关数据"""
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

    def _render_conditions(self, stage_status: dict, issue_rules: set):
        """渲染条件详情区域"""
        # 清空旧内容
        while self.detail_layout.count():
            item = self.detail_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for stage in STAGES_PERSONAL:
            sid = stage["id"]
            status = stage_status.get(sid, "pending")

            # 阶段标题
            title_frame = QFrame()
            title_frame.setObjectName("stat_card")
            title_layout_h = QHBoxLayout(title_frame)
            title_layout_h.setContentsMargins(10, 6, 10, 6)

            status_icon = {
                "done": ("✅", "#27ae60"),
                "ok":   ("🔶", "#e67e22"),
                "warn": ("❌", "#c0392b"),
                "pending": ("⏳", "#95a5a6"),
            }.get(status, ("⏳", "#95a5a6"))

            icon_lbl = QLabel(status_icon[0])
            icon_lbl.setFont(QFont("Segoe UI Emoji", 11))
            title_layout_h.addWidget(icon_lbl)

            title_lbl = QLabel(stage["full"])
            title_lbl.setFont(QFont("Microsoft YaHei UI", 9, QFont.Weight.Bold))
            title_lbl.setStyleSheet(f"color: {status_icon[1]};")
            title_layout_h.addWidget(title_lbl, 1)

            self.detail_layout.addWidget(title_frame)

            # 条件列表
            for rule_code, cond_desc in stage["conditions"]:
                cond_frame = QFrame()
                cond_h = QHBoxLayout(cond_frame)
                cond_h.setContentsMargins(28, 2, 10, 2)

                if status == "pending":
                    dot, dot_color = "○", "#95a5a6"
                elif rule_code in issue_rules:
                    dot, dot_color = "✗", "#c0392b"
                else:
                    dot, dot_color = "✓", "#27ae60"

                dot_lbl = QLabel(dot)
                dot_lbl.setStyleSheet(f"color: {dot_color}; font-weight: bold;")
                dot_lbl.setFixedWidth(20)
                cond_h.addWidget(dot_lbl)

                cond_lbl = QLabel(cond_desc)
                cond_lbl.setFont(QFont("Microsoft YaHei UI", 8))
                cond_lbl.setStyleSheet(f"color: {'#7f8c8d' if status=='pending' else ('#c0392b' if rule_code in issue_rules else '#2c3e50')};")
                cond_h.addWidget(cond_lbl, 1)

                self.detail_layout.addWidget(cond_frame)

        self.detail_layout.addStretch()


class MemberStagePanelDialog(QDialog):
    """
    将 MemberStagePanel 包装为对话框，方便从校验结果页面弹出。

    使用示例：
        dlg = MemberStagePanelDialog(row_data, issues, parent=self)
        dlg.exec()
    """

    def __init__(self, row_data: dict, issues: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("党员发展阶段详情")
        self.setMinimumSize(520, 680)
        self.resize(560, 720)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)

        self.panel = MemberStagePanel()
        self.panel.load_member(row_data, issues)
        layout.addWidget(self.panel)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)
