"""
stage_flow_widget.py — 25步党员发展全流程图组件

参考《中国共产党发展党员工作流程图》，将25个子步骤按5大阶段
以 S 形蛇形排列，每个大阶段有红色横幅标题，子步骤用圆角矩形节点。

颜色逻辑：
  - 深红(#9B1B30) = 正常推进（匹配软件主色调）
  - 琥珀金(#D4A017) = 存在问题/警告
  - 浅灰(#D5D8DC) = 尚未开始
"""

import math
from PySide6.QtWidgets import QWidget, QSizePolicy
from PySide6.QtCore import Qt, Signal, QRectF, QPointF
from PySide6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QPainterPath,
    QLinearGradient, QRadialGradient, QPolygonF,
)

# ──────────────────────────────────────────────
# 颜色体系
# ──────────────────────────────────────────────
C_RED_DARK   = QColor("#7B1526")    # 深红底色
C_RED        = QColor("#9B1B30")    # 党务主红
C_RED_LIGHT  = QColor("#C0392B")    # 亮红
C_GOLD       = QColor("#C8A951")    # 金色点缀
C_AMBER      = QColor("#D4A017")    # 琥珀金（警告）
C_GRAY       = QColor("#D5D8DC")    # 浅灰（未开始）
C_GRAY_DARK  = QColor("#95A5A6")    # 深灰
C_WHITE      = QColor("#FFFFFF")
C_BG         = QColor("#F8F8F8")    # 背景色
C_BANNER_BG  = QColor("#8B1A1A")    # 阶段横幅背景
C_SHADOW     = QColor(0, 0, 0, 35)  # 阴影

# ──────────────────────────────────────────────
# 25步定义
# ──────────────────────────────────────────────
SECTIONS = [
    {
        "title": "一、申请入党",
        "rows": [
            [("01", "递交入党\n申请书"), ("02", "党组织\n派人谈话")],
        ],
    },
    {
        "title": "二、入党积极分子的确定和培养教育",
        "rows": [
            [("03", "推荐和确定\n入党积极分子"), ("04", "上级党委\n备案"), ("05", "指定\n培养联系人")],
            [("06", "培养教育\n考察")],
        ],
    },
    {
        "title": "三、发展对象的确定和考察",
        "rows": [
            [("07", "确认\n发展对象"), ("08", "报上级\n党委备案"), ("09", "确认入党\n介绍人")],
            [("11", "开展\n集中培训"), ("10", "进行\n政治审查")],
        ],
    },
    {
        "title": "四、预备党员的接收",
        "rows": [
            [("12", "支部委员会\n审查"), ("13", "上级党委\n预审"), ("14", "填写入党\n志愿书"), ("15", "支部大会\n讨论")],
            [("18", "报上一级\n党委备案"), ("17", "上级党委\n审批"), ("16", "上级党委\n派人谈话")],
        ],
    },
    {
        "title": "五、预备党员的教育考察和转正",
        "rows": [
            [("19", "编入党支部\n和党小组"), ("20", "入党\n宣誓"), ("21", "继续教育\n考察"), ("22", "提出\n转正申请")],
            [("25", "材料\n归档"), ("24", "上级党委\n审批"), ("23", "支部大会\n讨论")],
        ],
    },
]


class StageFlowWidget25(QWidget):
    """25步发展党员全流程图"""

    stage_clicked = Signal(str)  # 发射步骤编号，如 "01"

    # 布局参数
    NODE_W       = 88
    NODE_H       = 44
    NODE_R       = 8       # 圆角半径
    H_GAP        = 18      # 节点水平间距
    V_GAP        = 12      # 节点垂直间距
    SECTION_GAP  = 6       # 阶段之间间距
    BANNER_H     = 28      # 横幅高度
    PAD_X        = 30      # 左右边距
    PAD_Y        = 16      # 上下边距

    def __init__(self, parent=None):
        super().__init__(parent)
        self._step_status = {}   # step_id ("01"~"25") -> "normal"|"warn"|"pending"
        self._hovered = ""
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._layout_cache = []  # [(step_id, QRectF, section_idx, row_idx)]
        self._banner_cache = []  # [(title, QRectF)]
        self._rebuild_layout()

    def set_step_status(self, status: dict):
        """设置各步骤状态 { "01": "normal"|"warn"|"pending", ... }"""
        self._step_status = status
        self.update()

    # ──────── 布局计算 ────────

    def _rebuild_layout(self):
        self._layout_cache.clear()
        self._banner_cache.clear()

        cur_y = self.PAD_Y
        content_w = max(self.width(), 780) - 2 * self.PAD_X

        for sec_i, sec in enumerate(SECTIONS):
            # 横幅
            banner_rect = QRectF(self.PAD_X, cur_y, content_w, self.BANNER_H)
            self._banner_cache.append((sec["title"], banner_rect))
            cur_y += self.BANNER_H + 6

            for row_i, row in enumerate(sec["rows"]):
                n = len(row)
                # 计算本行需要的总宽度
                total_w = n * self.NODE_W + (n - 1) * self.H_GAP
                # 居中起始 x
                start_x = self.PAD_X + (content_w - total_w) / 2

                # 偶数行从左到右，奇数行从右到左（S 形）
                is_reverse = (row_i % 2 == 1)

                for col_i, (step_id, step_label) in enumerate(row):
                    if is_reverse:
                        x = start_x + (n - 1 - col_i) * (self.NODE_W + self.H_GAP)
                    else:
                        x = start_x + col_i * (self.NODE_W + self.H_GAP)
                    rect = QRectF(x, cur_y, self.NODE_W, self.NODE_H)
                    self._layout_cache.append((step_id, step_label, rect, sec_i, row_i, is_reverse))

                cur_y += self.NODE_H + self.V_GAP

            cur_y += self.SECTION_GAP

        total_h = int(cur_y + self.PAD_Y)
        self.setFixedHeight(total_h)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._rebuild_layout()

    # ──────── 绘制 ────────

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 背景
        bg_grad = QLinearGradient(0, 0, 0, self.height())
        bg_grad.setColorAt(0, QColor("#FDFDFD"))
        bg_grad.setColorAt(1, QColor("#F4F0EB"))
        painter.fillRect(self.rect(), QBrush(bg_grad))

        # 绘制阶段横幅
        for title, brect in self._banner_cache:
            self._draw_banner(painter, title, brect)

        # 绘制连接箭头（按步骤顺序连接）
        self._draw_connections(painter)

        # 绘制节点
        for step_id, step_label, rect, sec_i, row_i, is_rev in self._layout_cache:
            status = self._step_status.get(step_id, "pending")
            hovered = (step_id == self._hovered)
            self._draw_node(painter, step_id, step_label, rect, status, hovered)

        painter.end()

    def _draw_banner(self, painter, title, rect: QRectF):
        """绘制阶段横幅（红色渐变条）"""
        grad = QLinearGradient(rect.left(), rect.top(), rect.right(), rect.top())
        grad.setColorAt(0, C_BANNER_BG)
        grad.setColorAt(0.5, C_RED)
        grad.setColorAt(1, C_BANNER_BG)

        path = QPainterPath()
        path.addRoundedRect(rect, 4, 4)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(grad))
        painter.drawPath(path)

        # 左侧金色竖条装饰
        deco = QRectF(rect.left() + 4, rect.top() + 5, 3, rect.height() - 10)
        painter.setBrush(QBrush(C_GOLD))
        painter.drawRect(deco)

        # 右侧金色竖条
        deco2 = QRectF(rect.right() - 7, rect.top() + 5, 3, rect.height() - 10)
        painter.drawRect(deco2)

        # 文字
        painter.setPen(QPen(C_WHITE))
        font = QFont("Microsoft YaHei UI", 9, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(rect.adjusted(14, 0, -14, 0),
                         Qt.AlignmentFlag.AlignCenter, title)

    def _draw_node(self, painter, step_id, label, rect: QRectF, status, hovered):
        """绘制步骤节点（圆角矩形 + 编号 + 名称）"""
        # 阴影
        shadow_rect = rect.adjusted(2, 2, 2, 2)
        shadow_path = QPainterPath()
        shadow_path.addRoundedRect(shadow_rect, self.NODE_R, self.NODE_R)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(C_SHADOW))
        painter.drawPath(shadow_path)

        # 主体颜色
        if status == "warn":
            base = C_AMBER
        elif status == "normal":
            base = C_RED
        else:
            base = C_GRAY

        # 渐变填充
        grad = QLinearGradient(rect.left(), rect.top(), rect.left(), rect.bottom())
        grad.setColorAt(0, base.lighter(125))
        grad.setColorAt(0.4, base)
        grad.setColorAt(1, base.darker(115))

        path = QPainterPath()
        path.addRoundedRect(rect, self.NODE_R, self.NODE_R)

        painter.setBrush(QBrush(grad))
        # 边框
        if hovered:
            painter.setPen(QPen(C_GOLD, 2.5))
        else:
            painter.setPen(QPen(base.darker(130), 1))
        painter.drawPath(path)

        # 高亮光泽条（上半部分）
        gloss = QRectF(rect.left() + 2, rect.top() + 2,
                       rect.width() - 4, rect.height() * 0.35)
        gloss_path = QPainterPath()
        gloss_path.addRoundedRect(gloss, self.NODE_R - 1, self.NODE_R - 1)
        gloss_brush = QLinearGradient(gloss.left(), gloss.top(),
                                      gloss.left(), gloss.bottom())
        gloss_brush.setColorAt(0, QColor(255, 255, 255, 70))
        gloss_brush.setColorAt(1, QColor(255, 255, 255, 10))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(gloss_brush))
        painter.drawPath(gloss_path)

        # 编号圆圈（左侧）
        badge_r = 15
        badge_cx = rect.left() + 13
        badge_cy = rect.center().y()

        badge_grad = QRadialGradient(badge_cx, badge_cy, badge_r)
        if status == "warn":
            badge_grad.setColorAt(0, QColor("#F5C518"))
            badge_grad.setColorAt(1, QColor("#B8860B"))
        elif status == "normal":
            badge_grad.setColorAt(0, QColor("#E74C3C"))
            badge_grad.setColorAt(1, C_RED_DARK)
        else:
            badge_grad.setColorAt(0, QColor("#BDC3C7"))
            badge_grad.setColorAt(1, QColor("#95A5A6"))

        painter.setBrush(QBrush(badge_grad))
        painter.setPen(QPen(QColor(255, 255, 255, 120), 1))
        painter.drawEllipse(QPointF(badge_cx, badge_cy), badge_r / 2, badge_r / 2)

        # 编号文字
        painter.setPen(QPen(C_WHITE))
        num_font = QFont("Microsoft YaHei UI", 6, QFont.Weight.Bold)
        painter.setFont(num_font)
        painter.drawText(QRectF(badge_cx - badge_r / 2, badge_cy - badge_r / 2,
                                badge_r, badge_r),
                         Qt.AlignmentFlag.AlignCenter, step_id)

        # 名称文字
        text_color = C_WHITE if status != "pending" else QColor("#4A4A4A")
        painter.setPen(QPen(text_color))
        text_font = QFont("Microsoft YaHei UI", 7)
        painter.setFont(text_font)
        text_rect = QRectF(rect.left() + 22, rect.top() + 2,
                           rect.width() - 26, rect.height() - 4)
        painter.drawText(text_rect,
                         Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
                         label.replace("\n", ""))

    def _draw_connections(self, painter):
        """绘制步骤之间的连接箭头"""
        if len(self._layout_cache) < 2:
            return

        pen = QPen(C_GRAY_DARK, 1.5)
        pen.setStyle(Qt.PenStyle.SolidLine)
        painter.setPen(pen)
        painter.setBrush(QBrush(C_GRAY_DARK))

        for i in range(len(self._layout_cache) - 1):
            _, _, r1, s1, row1, rev1 = self._layout_cache[i]
            _, _, r2, s2, row2, rev2 = self._layout_cache[i + 1]

            c1 = r1.center()
            c2 = r2.center()

            # 同一行：水平连接
            if abs(c1.y() - c2.y()) < 5:
                if c2.x() > c1.x():
                    p1 = QPointF(r1.right(), c1.y())
                    p2 = QPointF(r2.left(), c2.y())
                else:
                    p1 = QPointF(r1.left(), c1.y())
                    p2 = QPointF(r2.right(), c2.y())
                painter.drawLine(p1, p2)
                self._draw_arrowhead(painter, p1, p2)
            else:
                # 不同行：先竖向下再拐弯
                # 从上一个节点底部出发
                if rev1:
                    start_x = r1.left() + r1.width() / 2
                else:
                    start_x = r1.left() + r1.width() / 2

                mid_y = r1.bottom() + self.V_GAP / 2

                p1 = QPointF(start_x, r1.bottom())
                p_mid1 = QPointF(start_x, mid_y)

                end_x = r2.left() + r2.width() / 2
                p_mid2 = QPointF(end_x, mid_y)
                p2 = QPointF(end_x, r2.top())

                # L 形 or Z 形路径
                path = QPainterPath()
                path.moveTo(p1)
                path.lineTo(p_mid1)
                if abs(start_x - end_x) > 5:
                    path.lineTo(p_mid2)
                path.lineTo(p2)
                painter.drawPath(path)
                self._draw_arrowhead(painter, QPointF(end_x, mid_y), p2)

    def _draw_arrowhead(self, painter, p_from: QPointF, p_to: QPointF):
        """在 p_to 处绘制小箭头"""
        angle = math.atan2(p_to.y() - p_from.y(), p_to.x() - p_from.x())
        al, aa = 7, math.radians(28)
        arr = QPolygonF([
            p_to,
            QPointF(p_to.x() - al * math.cos(angle - aa),
                    p_to.y() - al * math.sin(angle - aa)),
            QPointF(p_to.x() - al * math.cos(angle + aa),
                    p_to.y() - al * math.sin(angle + aa)),
        ])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(C_GRAY_DARK))
        painter.drawPolygon(arr)
        painter.setPen(QPen(C_GRAY_DARK, 1.5))

    # ──────── 交互 ────────

    def mouseMoveEvent(self, event):
        hit = self._hit_test(event.pos())
        if hit != self._hovered:
            self._hovered = hit
            self.update()

    def leaveEvent(self, event):
        self._hovered = ""
        self.update()

    def mousePressEvent(self, event):
        hit = self._hit_test(event.pos())
        if hit:
            self.stage_clicked.emit(hit)

    def _hit_test(self, pos) -> str:
        """返回命中的 step_id，空串表示未命中"""
        for step_id, _, rect, *_ in self._layout_cache:
            if rect.contains(QPointF(pos)):
                return step_id
        return ""
