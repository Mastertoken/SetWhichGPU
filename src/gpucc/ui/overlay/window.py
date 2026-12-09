"""Frameless, translucent, topmost overlay window. Renders an OverlayState; contains no logic."""

from __future__ import annotations

import html
import math
import os
import re
import time
from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager

from PySide6.QtCore import (
    QAbstractAnimation,
    QEasingCurve,
    QEvent,
    QObject,
    QPoint,
    QPointF,
    QRectF,
    QSize,
    Qt,
    QTimer,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QHideEvent,
    QKeyEvent,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPaintEvent,
    QPen,
    QPolygonF,
    QResizeEvent,
    QScreen,
    QShowEvent,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QAbstractScrollArea,
    QFileDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from gpucc.branding import APP_NAME
from gpucc.core.models import GpuKey
from gpucc.i18n import tr
from gpucc.ui.icons import app_pixmap
from gpucc.ui.overlay.analysis_panel import ANALYSIS_WIDTH, AnalysisPanel
from gpucc.ui.overlay.applist import AppGroup, AppListRow
from gpucc.ui.overlay.charts import SeriesChart
from gpucc.ui.overlay.colors import APP_COLOR
from gpucc.ui.overlay.viewmodel import GpuRow, Level, OverlayState

WIDTH = 480
SIDE_WIDTH = 270
SCREEN_MARGIN = 8  # px kept free above and below when the overlay is as tall as the screen
BRAND_ICON_PX = 22
WHEEL_STEP_PX = 72  # one wheel notch
WHEEL_ANIM_MS = 180
WHEEL_IDLE_S = 1.5  # list counts as "being scrolled" this long after the last wheel event
RADIUS = 14
_ROLE_KEY = Qt.ItemDataRole.UserRole
_ROLE_SEARCH = Qt.ItemDataRole.UserRole + 1
_ROLE_HEADER = Qt.ItemDataRole.UserRole + 2
_GROUP_VALUES = frozenset(g.value for g in AppGroup)
FOCUS_GRACE_S = 0.3

_HEX_COLOR = re.compile(r"#[0-9A-Fa-f]{6}")
_LEVEL_COLOR = {Level.OK: "#4CC38A", Level.WARN: "#F2B33D", Level.MUTED: "#8A9099", Level.ERROR: "#F0605D"}

STYLE = """
QWidget { color: #E8EAED; font-family: 'Segoe UI'; font-size: 10pt; }
QLabel#title { font-size: 15pt; font-weight: 600; }
QLabel#brand { color: #B4E6D2; font-size: 9.5pt; font-weight: 600; letter-spacing: 0.5px; }
QLabel#subtle { color: #9AA0A6; font-size: 9pt; }
QLabel#section { color: #9AA0A6; font-size: 8.5pt; font-weight: 600; letter-spacing: 1px; }
QLabel#key { color: #9AA0A6; }
QLabel#badge { color: #0F1115; background: #9AA0A6; border-radius: 6px; padding: 0 6px;
               font-size: 8pt; font-weight: 600; }
QLabel#badgeUse { color: #0F1115; background: #4CC38A; border-radius: 6px; padding: 0 6px;
                  font-size: 8pt; font-weight: 600; }
QLabel#badgePref { color: #0F1115; background: #7AA7FF; border-radius: 6px; padding: 0 6px;
                   font-size: 8pt; font-weight: 600; }
QFrame#sep { background: rgba(255,255,255,0.08); max-height: 1px; min-height: 1px; border: none; }
QFrame#card { background: rgba(255,255,255,0.04); border-radius: 10px; border: 1px solid transparent; }
QFrame#card[selectable="true"]:hover { background: rgba(255,255,255,0.08); }
QFrame#card[selected="true"] { background: rgba(122,167,255,0.12); border: 1px solid #7AA7FF; }
QLabel#radio { color: #7AA7FF; font-size: 11pt; }
QFrame#side { background: rgba(255,255,255,0.035); border: none;
              border-right: 1px solid rgba(255,255,255,0.08);
              border-top-left-radius: 14px; border-bottom-left-radius: 14px; }
QFrame#sideRight { background: rgba(255,255,255,0.035); border: none;
                   border-left: 1px solid rgba(255,255,255,0.08);
                   border-top-right-radius: 14px; border-bottom-right-radius: 14px; }
QGraphicsView, QTreeWidget { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08);
                              border-radius: 8px; color: #E8EAED; }
QTreeWidget::item:selected { background: rgba(122,167,255,0.18); color: #E8EAED; }
QHeaderView { background: transparent; border: none; }
QHeaderView::section { background: #2A2E36; color: #9AA0A6; border: none; padding: 3px 6px; }
QComboBox { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px;
            padding: 3px 8px; color: #E8EAED; }
QComboBox QAbstractItemView { background: #1E2128; color: #E8EAED; selection-background-color: rgba(122,167,255,0.30); }
QSlider::groove:horizontal { height: 4px; background: rgba(255,255,255,0.12); border-radius: 2px; }
QSlider::handle:horizontal { background: #7AA7FF; width: 12px; margin: -5px 0; border-radius: 6px; }
QSlider::handle:horizontal:disabled { background: #4A4F57; }
QPushButton#rescan:disabled { color: #6B7078; }
QLineEdit { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.08);
            border-radius: 8px; padding: 4px 8px; selection-background-color: #7AA7FF; }
QLineEdit:focus { border: 1px solid #7AA7FF; }
QListWidget#apps { background: transparent; border: none; outline: none; }
QListWidget#apps::item { border-radius: 8px; color: #9AA0A6; font-size: 8pt; font-weight: 600; }
QListWidget#apps::item:hover { background: rgba(255,255,255,0.06); }
QListWidget#apps::item:selected { background: rgba(122,167,255,0.18); }
QPushButton#follow { color: #E8EAED; background: rgba(122,167,255,0.18); border: 1px solid #7AA7FF;
                     border-radius: 8px; padding: 4px 8px; text-align: left; font-size: 9pt; }
QPushButton#follow:hover { background: rgba(122,167,255,0.28); }
QPushButton#rescan { color: #E8EAED; background: rgba(122,167,255,0.18); border: 1px solid #7AA7FF;
                     border-radius: 8px; padding: 3px 10px; font-size: 8.5pt; }
QPushButton#rescan:hover { background: rgba(122,167,255,0.28); }
QPushButton#rescan:disabled { color: #9AA0A6; background: rgba(122,167,255,0.08);
                              border: 1px solid rgba(122,167,255,0.35); }
QScrollBar:vertical { background: transparent; width: 8px; }
QScrollBar::handle:vertical { background: rgba(255,255,255,0.15); border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QPushButton#gamemode { color: #F2B33D; background: rgba(242,179,61,0.10); border: 1px solid rgba(242,179,61,0.45);
                       border-radius: 8px; padding: 5px 10px; text-align: left; }
QPushButton#gamemode:hover { background: rgba(242,179,61,0.20); }
QPushButton#apply { color: #0F1115; background: #7AA7FF; border: none; border-radius: 8px;
                    padding: 5px 16px; font-weight: 600; }
QPushButton#apply:hover { background: #9BBEFF; }
QPushButton#apply:disabled { color: #6B7078; background: rgba(255,255,255,0.06); }
QProgressBar { background: rgba(255,255,255,0.08); border: none; border-radius: 3px;
               max-height: 6px; min-height: 6px; }
QProgressBar::chunk { background: #7AA7FF; border-radius: 3px; }
QPushButton#pin { color: #9AA0A6; background: rgba(255,255,255,0.06); border: none;
                  border-radius: 8px; padding: 3px 10px; font-size: 8.5pt; }
QPushButton#pin:hover { background: rgba(255,255,255,0.12); color: #E8EAED; }
QPushButton#close { color: #9AA0A6; background: rgba(255,255,255,0.06); border: none;
                    border-radius: 7px; padding: 1px 7px; font-size: 8.5pt; }
QPushButton#close:hover { background: #E5534B; color: #FFFFFF; }
QPushButton#pin[active="true"] { color: #0F1115; background: #7AA7FF; font-weight: 600; }
"""


def _label(text: str = "", name: str | None = None, wrap: bool = False) -> QLabel:
    lbl = QLabel(text)
    if name:
        lbl.setObjectName(name)
    lbl.setWordWrap(wrap)
    lbl.setTextFormat(Qt.TextFormat.PlainText)
    return lbl


def _sep() -> QFrame:
    f = QFrame()
    f.setObjectName("sep")
    return f


class _ToggleHeader(QLabel):
    """Section header with ▸/▾ that expands or collapses the section below it on click."""

    clicked = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("section")
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()  # no window drag
        else:
            super().mousePressEvent(event)


class _SelectableCard(QFrame):
    """Card that can act as a radio option. Click selects (never applies)."""

    clicked = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("card")
        self.radio = _label("○", "radio")
        self._selectable = False

    def set_selection(self, selectable: bool, selected: bool) -> None:
        self._selectable = selectable
        self.radio.setVisible(selectable)
        self.radio.setText("●" if selected else "○")
        self.setCursor(Qt.CursorShape.PointingHandCursor if selectable else Qt.CursorShape.ArrowCursor)
        for prop, value in (("selectable", selectable), ("selected", selectable and selected)):
            if self.property(prop) != value:
                self.setProperty(prop, value)
                self.style().unpolish(self)
                self.style().polish(self)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if self._selectable and event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
        else:
            super().mousePressEvent(event)  # → window drag


class _DefaultCard(_SelectableCard):
    def __init__(self) -> None:
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 7, 12, 7)
        lay.setSpacing(8)
        self.text = _label()
        lay.addWidget(self.radio)
        lay.addWidget(self.text, 1)


TOTAL_COLOR = "#7A86FF"  # whole GPU, only if the card has no colour of its own
CHART_HEIGHT = 40


class _LoadChart(SeriesChart):
    """Load over the last 30 s: whole GPU (card colour) + selected app (white)."""

    def __init__(self) -> None:
        super().__init__(CHART_HEIGHT)

    def set_series(
        self, total: Sequence[tuple[float, float]], app: Sequence[tuple[float, float]], color: str = ""
    ) -> None:
        self.set_data([(total, color or TOTAL_COLOR, True), (app, APP_COLOR, True)], 100.0)


SPINNER_SIZE = 112
SPINNER_ICON = 44
SPINNER_COLOR = "#7AA7FF"
SPINNER_STEP_DEG = 6  # per frame
SPINNER_FRAME_MS = 16


class _LoadingSpinner(QWidget):
    """Two rotating arrows (refresh symbol) with the app icon resting in the middle."""

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumHeight(SPINNER_SIZE + 16)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._angle = 0.0
        self._icon = app_pixmap(SPINNER_ICON * 2)  # 2x for crisp scaling on high-DPI screens
        self._timer = QTimer(self)
        self._timer.setInterval(SPINNER_FRAME_MS)
        self._timer.timeout.connect(self._step)
        self.setToolTip(tr("Loading applications and games …"))

    def showEvent(self, event: QShowEvent) -> None:
        self._timer.start()  # animate only while visible
        super().showEvent(event)

    def hideEvent(self, event: QHideEvent) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def _step(self) -> None:
        self._angle = (self._angle + SPINNER_STEP_DEG) % 360
        self.update()

    def paintEvent(self, _event: QPaintEvent) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        cx, cy = self.width() / 2, self.height() / 2
        r = SPINNER_SIZE * 0.36
        stroke = SPINNER_SIZE * 0.075
        color = QColor(SPINNER_COLOR)
        p.save()
        p.translate(cx, cy)
        p.rotate(self._angle)
        pen = QPen(color, stroke)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        box = QRectF(-r, -r, 2 * r, 2 * r)
        head = stroke * 1.9  # arrowhead half width
        for start in (28.0, 208.0):  # upper arc ends right (pointing down), lower arc ends left (pointing up)
            p.drawArc(box, int((start + 8) * 16), 124 * 16)
            a = math.radians(start)
            px, py = r * math.cos(a), -r * math.sin(a)
            dx, dy = math.sin(a), math.cos(a)  # clockwise tangent (screen y points down)
            nx, ny = math.cos(a), -math.sin(a)  # radial
            tri = QPolygonF(
                [
                    QPointF(px + dx * head * 1.3, py + dy * head * 1.3),
                    QPointF(px + nx * head - dx * head * 0.4, py + ny * head - dy * head * 0.4),
                    QPointF(px - nx * head - dx * head * 0.4, py - ny * head - dy * head * 0.4),
                ]
            )
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawPolygon(tri)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
        p.restore()
        target = QRectF(cx - SPINNER_ICON / 2, cy - SPINNER_ICON / 2, SPINNER_ICON, SPINNER_ICON)
        p.drawPixmap(target, self._icon, QRectF(self._icon.rect()))
        p.end()


class _GpuCard(_SelectableCard):
    def __init__(self) -> None:
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 9)
        lay.setSpacing(4)
        top = QHBoxLayout()
        top.setSpacing(6)
        top.addWidget(self.radio)
        self.name = _label()
        self.name.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        self.badge = _label(name="badge")
        self.use = _label(tr("in use"), "badgeUse")
        self.pref = _label(tr("preferred"), "badgePref")
        self._color = ""
        self.util = _label()
        self.util.setToolTip(tr("Load of the whole graphics card – all applications together"))
        top.addWidget(self.name)
        top.addWidget(self.badge)
        top.addWidget(self.use)
        top.addWidget(self.pref)
        top.addStretch(1)
        top.addWidget(self.util)
        lay.addLayout(top)
        self.chart = _LoadChart()
        self.chart.setToolTip(
            tr("Last 30 seconds. Card colour: whole graphics card (all apps). White: the selected app.")
        )
        lay.addWidget(self.chart)
        legend = QHBoxLayout()
        legend.setSpacing(10)
        self.app_share = _label()
        self.app_share.setStyleSheet(f"color: {APP_COLOR}; font-size: 9pt; font-weight: 600;")
        self.app_share.setToolTip(tr("Share of the selected application in this graphics card's load"))
        self.metrics = _label(name="subtle")
        self.span = _label(tr("last 30 s"), "subtle")
        legend.addWidget(self.app_share)
        legend.addWidget(self.metrics)
        legend.addStretch(1)
        legend.addWidget(self.span)
        lay.addLayout(legend)

    def set_row(self, row: GpuRow) -> None:
        self.name.setText(row.name)
        self.badge.setText(row.badge)
        self.badge.setVisible(bool(row.badge))
        self.use.setVisible(row.used_by_target)
        self.pref.setVisible(row.preferred)
        self.util.setText(row.util_text)
        color = row.color or TOTAL_COLOR
        if color != self._color:  # each card keeps its own colour for name, total and chart line
            self._color = color
            self.name.setStyleSheet(f"color: {color};")
            self.util.setStyleSheet(f"color: {color}; font-weight: 600;")
        self.chart.set_series(row.total_series, row.app_series, color)
        self.app_share.setText(f"▬ {row.app_text}" if row.app_text else "")
        self.app_share.setVisible(bool(row.app_text))
        self.metrics.setText("   ".join(p for p in (row.vram_text, row.temp_text, row.power_text) if p))


class _SmoothWheel(QObject):
    """Animated mouse-wheel scrolling for a scroll area (touchpads keep native pixel scrolling)."""

    def __init__(self, area: QAbstractScrollArea) -> None:
        super().__init__(area)
        self._bar = area.verticalScrollBar()
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(WHEEL_ANIM_MS)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(lambda v: self._bar.setValue(round(float(v))))
        self._target = 0
        self._last_wheel = 0.0

    def recently_used(self) -> bool:
        return (
            self._anim.state() == QAbstractAnimation.State.Running or time.monotonic() - self._last_wheel < WHEEL_IDLE_S
        )

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if event.type() != QEvent.Type.Wheel or not isinstance(event, QWheelEvent):
            return False
        self._last_wheel = time.monotonic()
        if not event.pixelDelta().isNull():
            return False  # precise touchpad delta → let Qt scroll pixel by pixel
        steps = event.angleDelta().y() / 120
        if not steps:
            return False
        running = self._anim.state() == QAbstractAnimation.State.Running
        base = self._target if running else self._bar.value()
        self._target = max(self._bar.minimum(), min(self._bar.maximum(), round(base - steps * WHEEL_STEP_PX)))
        self._anim.stop()
        self._anim.setStartValue(self._bar.value())
        self._anim.setEndValue(self._target)
        self._anim.start()
        return True


class _AppPanel(QFrame):
    """Collapsible list of applications (running, background, saved)."""

    app_selected = Signal(str)
    follow_requested = Signal()
    rescan_requested = Signal()
    add_requested = Signal()
    remove_requested = Signal(str)  # key of an entry the user added
    expanded_changed = Signal(object)  # frozenset of expanded group values – the app stores it

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("side")
        self.setFixedWidth(SIDE_WIDTH)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 16, 12, 16)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.addWidget(_label(tr("APPLICATIONS"), "section"))
        head.addStretch(1)
        self.rescan_button = QPushButton(tr("⟳ Rescan"))
        self.rescan_button.setObjectName("rescan")  # same accent look as "+ Add program"
        self.rescan_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rescan_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.rescan_button.setToolTip(tr("Rescan installed games and running applications (F5)"))
        self.rescan_button.clicked.connect(self.rescan_requested)
        head.addWidget(self.rescan_button)
        lay.addLayout(head)
        self.scan_status = _label(name="subtle", wrap=True)
        lay.addWidget(self.scan_status)
        self.follow_button = QPushButton(tr("↺  Follow active application"))
        self.follow_button.setObjectName("follow")
        self.follow_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.follow_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.follow_button.clicked.connect(self.follow_requested)
        lay.addWidget(self.follow_button)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Search …"))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self._apply_filter)
        lay.addWidget(self.search)
        self.list = QListWidget()
        self.list.setObjectName("apps")
        self.list.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # The main column decides the window height; the list just fills it.
        self.list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        self.list.itemClicked.connect(self._on_item)
        # Double-click/Enter activates apps only – a header already folded on the first click.
        self.list.itemActivated.connect(lambda item: None if item.data(_ROLE_HEADER) else self._on_item(item))
        self._wheel = _SmoothWheel(self.list)
        self.list.viewport().installEventFilter(self._wheel)
        self.list.installEventFilter(self)
        self.list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._on_context_menu)
        lay.addWidget(self.list, 1)
        self.spinner = _LoadingSpinner()  # replaces the list while the first scan/list is loading
        self.spinner.setVisible(False)
        lay.addWidget(self.spinner, 1)
        self._built = False
        self.add_button = QPushButton(tr("+ Add program …"))
        self.add_button.setObjectName("follow")
        self.add_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.add_button.setToolTip(tr("Add a program that is not listed – choose its .exe file"))
        self.add_button.clicked.connect(self.add_requested)
        lay.addWidget(self.add_button)
        self._custom: set[str] = set()
        self._signature: tuple[tuple[AppGroup, str], ...] = ()
        self._labels: dict[str, tuple[QListWidgetItem, QLabel, str]] = {}
        self._current: str | None = None
        self._pending: tuple[tuple[AppListRow, ...], str | None] | None = None
        self._expanded: set[str] = set()  # categories are collapsed unless the user opened them
        self._headers: dict[str, tuple[QListWidgetItem, str, int]] = {}  # group → (item, label, count)

    @property
    def has_rows(self) -> bool:
        """The list has been built at least once (it may legitimately be empty)."""
        return self._built

    def set_loading(self, loading: bool) -> None:
        self.spinner.setVisible(loading)
        self.list.setVisible(not loading)

    def _on_context_menu(self, pos: QPoint) -> None:
        item = self.list.itemAt(pos)
        key = item.data(_ROLE_KEY) if item is not None else None
        if not key or key not in self._custom:
            return
        menu = QMenu(self)
        remove = menu.addAction(tr("Remove from list"))
        if menu.exec(self.list.viewport().mapToGlobal(pos)) is remove:
            self.remove_requested.emit(key)

    def set_scan_state(self, scanning: bool, counts: tuple[int, int] | None) -> None:
        """counts = (games, programs) of the last finished scan."""
        self.rescan_button.setEnabled(not scanning)
        self.rescan_button.setText(tr("⟳ Scanning …") if scanning else tr("⟳ Rescan"))
        if scanning:
            self.scan_status.setText(tr("Scanning installed programs and games …"))
        elif counts is not None:
            self.scan_status.setText(tr("{apps} programs · {games} games found", apps=counts[1], games=counts[0]))
        self.scan_status.setVisible(scanning or counts is not None)

    # ------------------------------------------------------------------ updates
    def set_rows(self, rows: Sequence[AppListRow], current_key: str | None, following: bool) -> None:
        """Refresh without disturbing scrolling: texts update in place, re-ordering waits for the user."""
        self.follow_button.setVisible(not following)
        rows = tuple(rows)
        self._built = True
        self._custom = {r.key for r in rows if r.custom}
        signature = tuple((r.group, r.key) for r in rows)
        if signature == self._signature:
            self._update_in_place(rows, current_key)
            self._pending = None
        elif self._user_is_scrolling():
            self._pending = (rows, current_key)  # applied when the mouse leaves the list
        else:
            self._rebuild(rows, current_key)
            self._pending = None

    def _user_is_scrolling(self) -> bool:
        return bool(self._signature) and (self.list.underMouse() or self._wheel.recently_used())

    @staticmethod
    def _html(row: AppListRow) -> str:
        sub = f"<div style='color:#9AA0A6; font-size:8.5pt'>{html.escape(row.subtitle)}</div>" if row.subtitle else ""
        # Colour only from our own palette (#RRGGBB) – never text from outside – so no style injection.
        color = f" color:{row.color};" if _HEX_COLOR.fullmatch(row.color) else ""
        return f"<div style='font-weight:600;{color}'>{html.escape(row.title)}</div>{sub}"

    def _update_in_place(self, rows: tuple[AppListRow, ...], current_key: str | None) -> None:
        for row in rows:
            item, label, old = self._labels[row.key]
            text = self._html(row)
            if text != old:
                label.setText(text)
                item.setData(_ROLE_SEARCH, f"{row.title} {row.key}".lower())
                item.setSizeHint(QSize(SIDE_WIDTH - 40, label.sizeHint().height() + 2))
                self._labels[row.key] = (item, label, text)
        self._select(current_key)

    def _rebuild(self, rows: tuple[AppListRow, ...], current_key: str | None) -> None:
        scroll = self.list.verticalScrollBar().value()
        self.list.setUpdatesEnabled(False)
        self.list.clear()
        self._labels = {}
        self._headers = {}
        counts: dict[str, int] = {}
        for row in rows:
            counts[row.group.value] = counts.get(row.group.value, 0) + 1
        group = None
        for row in rows:
            if row.group != group:
                group = row.group
                header = QListWidgetItem()
                header.setFlags(Qt.ItemFlag.ItemIsEnabled)  # clickable (folds), not selectable
                header.setData(_ROLE_HEADER, group.value)
                header.setToolTip(tr("Click to expand or collapse"))
                self._headers[group.value] = (header, group.label.upper(), counts[group.value])
                self.list.addItem(header)
            item = QListWidgetItem()
            item.setData(_ROLE_KEY, row.key)
            item.setData(_ROLE_SEARCH, f"{row.title} {row.key}".lower())
            text = self._html(row)
            label = QLabel(text)
            label.setTextFormat(Qt.TextFormat.RichText)
            label.setContentsMargins(8, 4, 6, 4)
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            item.setSizeHint(QSize(SIDE_WIDTH - 40, label.sizeHint().height() + 2))
            self.list.addItem(item)
            self.list.setItemWidget(item, label)
            self._labels[row.key] = (item, label, text)
        self._signature = tuple((r.group, r.key) for r in rows)
        self._current = None
        self._select(current_key)
        self._apply_filter(self.search.text())
        self.list.verticalScrollBar().setValue(scroll)
        self.list.setUpdatesEnabled(True)

    def _select(self, key: str | None) -> None:
        if key == self._current:
            return
        self._current = key
        self.list.clearSelection()
        entry = self._labels.get(key) if key else None
        if entry is not None:
            entry[0].setSelected(True)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.list and event.type() == QEvent.Type.Leave and self._pending is not None:
            rows, current = self._pending
            self._pending = None
            self._rebuild(rows, current)
        return False

    # ------------------------------------------------------------------ collapsible categories
    @property
    def expanded_groups(self) -> frozenset[str]:
        return frozenset(self._expanded)

    def set_expanded_groups(self, groups: Iterable[str]) -> None:
        """Restore the saved fold state (no signal: nothing changed from the user's point of view)."""
        self._expanded = {g for g in groups if g in _GROUP_VALUES}
        self._apply_filter(self.search.text())

    def toggle_group(self, group: str) -> None:
        self._expanded.symmetric_difference_update({group})
        self._apply_filter(self.search.text())
        self.expanded_changed.emit(frozenset(self._expanded))

    def _apply_filter(self, text: str) -> None:
        """Search shows every match, folded or not; without a search folded categories show only their header."""
        needle = text.strip().lower()
        matching: dict[str, int] = {}
        current_group = ""
        for i in range(self.list.count()):
            item = self.list.item(i)
            header = item.data(_ROLE_HEADER)
            if header:
                current_group = str(header)
                continue
            match = not needle or needle in str(item.data(_ROLE_SEARCH))
            if match:
                matching[current_group] = matching.get(current_group, 0) + 1
            item.setHidden(not match or (not needle and current_group not in self._expanded))
        for group, (item, label, count) in self._headers.items():
            open_ = bool(needle) or group in self._expanded
            shown = matching.get(group, 0) if needle else count
            item.setText(f"{'▾' if open_ else '▸'}  {label}  ({shown})")
            item.setHidden(shown == 0)

    def _on_item(self, item: QListWidgetItem) -> None:
        header = item.data(_ROLE_HEADER)
        if header:
            if not self.search.text().strip():  # while searching every category is open anyway
                self.toggle_group(str(header))
            return
        key = item.data(_ROLE_KEY)
        if key:
            self.app_selected.emit(str(key))


APPLY_INSET = 14  # px between the floating "Apply" button and the right edge of the chosen entry

#: Letters with a meaning of their own (footer) – never taken as the start of a search.
_SHORTCUT_KEYS = frozenset({Qt.Key.Key_A, Qt.Key.Key_L, Qt.Key.Key_F, Qt.Key.Key_P})


class OverlayWindow(QWidget):
    """Transient by default (closes on focus loss). Pinned: stays visible while the user works."""

    closed = Signal(str)  # reason
    pinned_changed = Signal(bool)
    apply_requested = Signal(object)  # GpuKey | None (None = Windows-Standard)
    app_selected = Signal(str)  # app key from the side panel
    follow_requested = Signal()
    rescan_requested = Signal()
    apps_panel_toggled = Signal(bool)
    analysis_toggled = Signal(bool)
    gamemode_requested = Signal(object)  # GpuKey to disable while the game runs
    program_chosen = Signal(str)  # .exe path picked via "Add program"
    custom_remove_requested = Signal(str)  # app key of a user-added entry

    def __init__(self) -> None:
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, False)
        self.setWindowTitle(APP_NAME)
        self.setStyleSheet(STYLE)
        self.setFixedWidth(WIDTH)
        self._apps_open = False
        self._analysis_open = False
        self._dialog_open = False  # a file dialog of ours has the focus → don't close on focus loss
        self._shown_at = 0.0
        self._show_processes = False
        self._pinned = False
        self._drag_offset: QPoint | None = None
        self._positions: dict[str, QPoint] = {}  # screen name → user-chosen position (session only)
        self._screen_name = ""
        self._cards: dict[GpuKey, _GpuCard] = {}
        self._state: OverlayState | None = None
        self._selection: GpuKey | None = None  # None = Windows-Standard
        self._touched = False  # user changed the selection since the last apply / target switch
        self._selection_target: tuple[str, str] | None = None

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.apps_panel = _AppPanel()
        self.apps_panel.setVisible(False)
        self.apps_panel.app_selected.connect(self.app_selected)
        self.apps_panel.follow_requested.connect(self.follow_requested)
        self.apps_panel.rescan_requested.connect(self.rescan_requested)
        self.apps_panel.add_requested.connect(self.choose_program)
        self.apps_panel.remove_requested.connect(self.custom_remove_requested)
        outer.addWidget(self.apps_panel)
        main = QWidget()
        main.setFixedWidth(WIDTH)
        outer.addWidget(main)
        self.analysis_panel = AnalysisPanel()
        self.analysis_panel.setVisible(False)
        outer.addWidget(self.analysis_panel)
        root = QVBoxLayout(main)
        root.setContentsMargins(20, 14, 20, 16)
        root.setSpacing(10)

        brand = QHBoxLayout()
        brand.setSpacing(8)
        self.brand_icon = QLabel()
        self.brand_icon.setPixmap(app_pixmap(BRAND_ICON_PX))
        self.brand_icon.setFixedSize(BRAND_ICON_PX, BRAND_ICON_PX)
        self.brand_icon.setScaledContents(True)
        brand.addWidget(self.brand_icon)
        brand.addWidget(_label(APP_NAME, "brand"))
        brand.addStretch(1)
        self.hotkey = _label(name="subtle")
        self.hotkey.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        brand.addWidget(self.hotkey)
        root.addLayout(brand)

        titles = QVBoxLayout()
        titles.setSpacing(1)
        self.title = _label(name="title")
        self.subtitle = _label(name="subtle")
        self.details = _label(name="subtle")
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)
        titles.addWidget(self.details)
        root.addLayout(titles)
        self.pin_button = QPushButton()
        self.pin_button.setObjectName("pin")
        self.pin_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pin_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.pin_button.clicked.connect(self.toggle_pinned)
        self.apps_button = QPushButton(tr("☰ Applications"))
        self.apps_button.setObjectName("pin")
        self.apps_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.apps_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.apps_button.clicked.connect(self.toggle_apps_panel)
        self.close_button = QPushButton("✕")
        self.close_button.setObjectName("close")
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.close_button.setToolTip(tr("Close (also when pinned) · Esc"))
        self.close_button.clicked.connect(lambda: self.dismiss("close_button"))
        brand.addWidget(self.close_button)  # top right: hotkey hint + close
        self.analysis_button = QPushButton(tr("📈 Analysis"))
        self.analysis_button.setObjectName("pin")
        self.analysis_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.analysis_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.analysis_button.setToolTip(tr("Performance and frame analysis (F)"))
        self.analysis_button.clicked.connect(self.toggle_analysis_panel)
        buttons = QHBoxLayout()  # own line below the title: the title keeps the full width
        buttons.setSpacing(6)
        buttons.addWidget(self.apps_button)
        buttons.addWidget(self.analysis_button)
        buttons.addWidget(self.pin_button)
        buttons.addStretch(1)
        root.addLayout(buttons)

        self.status_block = QWidget()
        grid = QGridLayout(self.status_block)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(4)
        self.observed = _label(wrap=True)
        self.preferred = _label(wrap=True)
        self.status = _label(wrap=True)
        grid.addWidget(_label(tr("Uses"), "key"), 0, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.observed, 0, 1)
        grid.addWidget(_label(tr("Preference"), "key"), 1, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.preferred, 1, 1)
        grid.addWidget(_label(tr("Status"), "key"), 2, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.status, 2, 1)
        grid.setColumnStretch(1, 1)
        root.addWidget(_sep())
        root.addWidget(self.status_block)
        self.gamemode_button = QPushButton()
        self.gamemode_button.setObjectName("gamemode")
        self.gamemode_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.gamemode_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.gamemode_button.setVisible(False)
        self.gamemode_button.clicked.connect(self._on_gamemode_clicked)
        root.addWidget(self.gamemode_button)

        # Loaded models of local AI runtimes (ADR-0003). Their names come from other programs → plain text only.
        self.ai_header = _label(name="section")
        self.ai_label = _label(wrap=True)
        self.ai_label.setTextFormat(Qt.TextFormat.PlainText)
        for w in (self.ai_header, self.ai_label):
            w.setVisible(False)
            root.addWidget(w)

        root.addWidget(_sep())
        self.cards_header = _label(tr("GRAPHICS CARDS"), "section")
        root.addWidget(self.cards_header)
        self.default_card = _DefaultCard()
        self.default_card.clicked.connect(lambda: self.select(None))
        root.addWidget(self.default_card)
        self.cards_box = QVBoxLayout()
        self.cards_box.setSpacing(6)
        root.addLayout(self.cards_box)

        self.apply_row = QWidget()
        apply_lay = QHBoxLayout(self.apply_row)
        apply_lay.setContentsMargins(0, 2, 0, 0)
        self.apply_hint = _label(name="subtle", wrap=True)
        apply_lay.addWidget(self.apply_hint, 1)
        root.addWidget(self.apply_row)
        # "Apply" floats over the newly chosen entry (not part of any layout). Its parent is the window, not the
        # card: GPU cards are recreated when the GPU set changes and would take the button with them.
        self.apply_button = QPushButton(tr("Apply"), self)
        self.apply_button.setObjectName("apply")
        self.apply_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.apply_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.apply_button.setToolTip(tr("Apply the chosen GPU (Enter)"))
        self.apply_button.clicked.connect(self.request_apply)
        shadow = QGraphicsDropShadowEffect(self.apply_button)
        shadow.setBlurRadius(18)
        shadow.setOffset(0, 3)
        shadow.setColor(QColor(0, 0, 0, 170))
        self.apply_button.setGraphicsEffect(shadow)
        self.apply_button.hide()

        self.proc_header = _ToggleHeader()
        self.proc_header.setToolTip(tr("Show or hide per-GPU usage (P)"))
        self.proc_header.clicked.connect(self.toggle_processes)
        root.addWidget(self.proc_header)
        self.proc_label = _label(name="subtle", wrap=True)
        root.addWidget(self.proc_label)

        self.notes = _label(name="subtle", wrap=True)
        root.addWidget(self.notes)
        self.footer = _label(name="subtle")
        root.addWidget(self.footer)
        self._update_pin_ui()
        self._keep_keys_for_shortcuts()

    def _keep_keys_for_shortcuts(self) -> None:
        """The footer shortcuts (A, L, F, P, ↑/↓, Enter, Esc) must reach the window: only text fields may take
        the keyboard focus. Lists, trees, combo boxes and sliders stay mouse-operated – otherwise a click on
        them would swallow letters (type-ahead search) and arrow keys."""
        for child in self.findChildren(QWidget):
            if isinstance(child, QLineEdit):
                child.installEventFilter(self)  # Esc: clear the text, then give the keys back
            elif child.focusPolicy() != Qt.FocusPolicy.NoFocus:
                child.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if (
            isinstance(watched, QLineEdit)
            and event.type() == QEvent.Type.KeyPress
            and isinstance(event, QKeyEvent)
            and event.key() == Qt.Key.Key_Escape
        ):
            if watched.text():
                watched.clear()
            else:
                watched.clearFocus()  # the next Esc closes the overlay, letters are shortcuts again
            return True
        return super().eventFilter(watched, event)

    # ------------------------------------------------------------------ apps side panel
    @property
    def apps_open(self) -> bool:
        return self._apps_open

    def toggle_apps_panel(self) -> None:
        self.set_apps_open(not self._apps_open)

    def set_apps_open(self, open_: bool) -> None:
        if open_ == self._apps_open:
            return
        self._apps_open = open_
        # The panel opens to the left so the main content stays where it is (clamped to the screen).
        screen = self.screen().availableGeometry() if self.screen() else None
        x = self.x() - SIDE_WIDTH if open_ else self.x() + SIDE_WIDTH
        self.apps_panel.setVisible(open_)
        self.setFixedWidth(self._total_width())
        if screen is not None and self.isVisible():
            x = max(screen.left(), min(x, screen.right() - self.width()))
            self.move(x, self.y())
        self.apps_button.setProperty("active", open_)
        self.apps_button.style().unpolish(self.apps_button)
        self.apps_button.style().polish(self.apps_button)
        self.fit_to_content()
        self.apps_panel_toggled.emit(open_)
        if not open_ and self.apps_panel.search.hasFocus():
            self.apps_panel.search.clearFocus()
        # The search field gets the focus only when the user types (see keyPressEvent) – an automatic focus
        # would turn the shortcut letters into search text.

    def set_app_list(self, rows: Sequence[AppListRow], current_key: str | None, following: bool) -> None:
        self.apps_panel.set_rows(rows, current_key, following)

    def _total_width(self) -> int:
        return WIDTH + (SIDE_WIDTH if self._apps_open else 0) + (ANALYSIS_WIDTH if self._analysis_open else 0)

    # ------------------------------------------------------------------ analysis panel (right, ADR-0004)
    @property
    def analysis_open(self) -> bool:
        return self._analysis_open

    def toggle_analysis_panel(self) -> None:
        self.set_analysis_open(not self._analysis_open)

    def set_analysis_open(self, open_: bool) -> None:
        if open_ == self._analysis_open:
            return
        self._analysis_open = open_
        self.analysis_panel.setVisible(open_)
        self.setFixedWidth(self._total_width())
        screen = self.screen().availableGeometry() if self.screen() else None
        if screen is not None and self.isVisible() and self.x() + self.width() > screen.right():
            self.move(max(screen.left(), screen.right() - self.width()), self.y())  # opens to the right
        self.analysis_button.setProperty("active", open_)
        self.analysis_button.style().unpolish(self.analysis_button)
        self.analysis_button.style().polish(self.analysis_button)
        self.fit_to_content()
        self.analysis_toggled.emit(open_)

    # ------------------------------------------------------------------ pinning
    @property
    def pinned(self) -> bool:
        return self._pinned

    def set_pinned(self, pinned: bool) -> None:
        if pinned == self._pinned:
            return
        self._pinned = pinned
        self._update_pin_ui()
        self.pinned_changed.emit(pinned)

    def toggle_pinned(self) -> None:
        self.set_pinned(not self._pinned)

    def _update_pin_ui(self) -> None:
        self.pin_button.setText(tr("📌 Pinned") if self._pinned else tr("📌 Pin"))
        self.pin_button.setProperty("active", self._pinned)
        self.pin_button.style().unpolish(self.pin_button)
        self.pin_button.style().polish(self.pin_button)
        self.footer.setText(
            tr("Pinned · A unpin · L applications · F analysis · ↑/↓ + Enter GPU · Esc closes")
            if self._pinned
            else tr("Esc closes · A pin · L applications · F analysis · ↑/↓ + Enter GPU · P processes")
        )
        self._update_opacity()

    def _update_opacity(self) -> None:
        self.setWindowOpacity(0.82 if self._pinned and not self.isActiveWindow() else 1.0)

    # ------------------------------------------------------------------ rendering
    def apply_state(self, state: OverlayState) -> None:  # not "render": shadows QWidget.render
        fm = QFontMetrics(self.subtitle.font())
        self.title.setText(state.title)
        self.subtitle.setText(fm.elidedText(state.subtitle, Qt.TextElideMode.ElideMiddle, self._subtitle_width()))
        self.subtitle.setToolTip(state.subtitle)
        self.details.setText(state.details)
        self.details.setVisible(bool(state.details))
        self.hotkey.setText(state.hotkey_text)

        self.status_block.setVisible(state.has_target)
        self.gamemode_button.setVisible(state.gamemode_gpu is not None)
        self.gamemode_button.setText(state.gamemode_label)
        show_ai = state.has_target and bool(state.ai_title)
        self.ai_header.setText(state.ai_title)
        self.ai_label.setText("\n".join(state.ai_lines))
        self.ai_header.setVisible(show_ai)
        self.ai_label.setVisible(show_ai)
        for lbl, text, level in (
            (self.observed, state.observed_text, state.observed_level),
            (self.preferred, state.preferred_text, state.preferred_level),
            (self.status, state.status_text, state.status_level),
        ):
            lbl.setText(f"●  {text}")
            lbl.setStyleSheet(f"color: {_LEVEL_COLOR[level]};" if level is not Level.MUTED else "")

        keys = [r.key for r in state.gpus]
        if keys != list(self._cards):
            for card in self._cards.values():
                card.deleteLater()
            self._cards = {}
            for k in keys:
                card = _GpuCard()
                card.clicked.connect(lambda k=k: self.select(k))
                self.cards_box.addWidget(card)
                self._cards[k] = card
        for row in state.gpus:
            self._cards[row.key].set_row(row)

        # Selection follows the stored preference until the user picks something else.
        identity = (state.title, state.subtitle)
        if identity != self._selection_target or not self._touched:
            self._selection_target = identity
            self._selection = state.current_choice
            self._touched = False
        self._state = state
        self._update_selection_ui()

        show_procs = state.has_target and bool(state.processes)
        self._update_proc_header()
        self.proc_header.setVisible(show_procs)
        self.proc_label.setVisible(show_procs and self._show_processes)
        self.proc_label.setText(
            "\n".join(f"{p.gpu_name}: {p.activity_text} · VRAM {p.vram_text}" for p in state.processes)
        )
        self.notes.setText("\n".join(state.notes))
        self.notes.setVisible(bool(state.notes))
        self.fit_to_content()

    def fit_to_content(self) -> None:
        """Height that fits the content. QWidget.adjustSize() caps windows at 2/3 of the screen height,
        which squeezed the GPU cards when the status text wrapped onto several lines."""
        layout = self.layout()
        if layout is not None:
            layout.activate()
        height = self.heightForWidth(self.width()) if self.hasHeightForWidth() else -1
        height = max(height, self.minimumSizeHint().height())
        screen = self.screen()
        area = screen.availableGeometry() if screen is not None else None
        if area is not None:
            height = min(height, area.height() - 2 * SCREEN_MARGIN)
        self.resize(self.width(), height)
        self._place_apply_button()
        if area is not None and self.isVisible() and self.y() + height > area.bottom() - SCREEN_MARGIN:
            # Grown while open (longer status, process list): slide up instead of leaving the screen.
            self.move(self.x(), max(area.top() + SCREEN_MARGIN, area.bottom() - SCREEN_MARGIN - height))

    def _subtitle_width(self) -> int:
        """The title column has the full width (buttons are on their own line)."""
        return WIDTH - 2 * 20 - 4

    def _on_gamemode_clicked(self) -> None:
        if self._state is not None and self._state.gamemode_gpu is not None:
            self.gamemode_requested.emit(self._state.gamemode_gpu)

    # ------------------------------------------------------------------ selection
    def _options(self) -> list[GpuKey | None]:
        if self._state is None or not self._state.can_assign:
            return []
        return [None, *(r.key for r in self._state.gpus if r.assignable)]

    @property
    def selection(self) -> GpuKey | None:
        return self._selection

    @property
    def can_apply(self) -> bool:
        s = self._state
        return s is not None and s.can_assign and self._touched and self._selection != s.current_choice

    def select(self, choice: GpuKey | None) -> None:
        if choice not in self._options():
            return
        self._selection = choice
        self._touched = True
        self._update_selection_ui()

    def _move_selection(self, step: int) -> None:
        options = self._options()
        if not options:
            return
        idx = options.index(self._selection) if self._selection in options else 0
        self.select(options[(idx + step) % len(options)])

    def request_apply(self) -> None:
        if self.can_apply:
            self.apply_requested.emit(self._selection)

    def mark_applied(self) -> None:
        """Called by the controller after a successful write; selection follows the new preference."""
        self._touched = False

    def _update_selection_ui(self) -> None:
        s = self._state
        active = s is not None and s.has_target
        selectable = s is not None and s.can_assign
        self.cards_header.setText(tr("GPU FOR THIS APPLICATION") if active else tr("GRAPHICS CARDS"))
        self.default_card.setVisible(active)
        self.apply_row.setVisible(active)
        if s is None:
            return
        self.default_card.text.setText(s.default_label)
        self.default_card.set_selection(selectable, self._selection is None)
        for row in s.gpus:
            card = self._cards.get(row.key)
            if card is not None:
                card.set_selection(selectable and row.assignable, self._selection == row.key)
        self._place_apply_button()
        if not selectable:
            self.apply_hint.setText(s.assign_reason)
        elif self.can_apply:
            self.apply_hint.setText(tr("Takes effect the next time the application starts."))
        else:
            self.apply_hint.setText(tr("Choose a GPU (click or ↑/↓) and apply (Enter)."))

    def _apply_target(self) -> _SelectableCard | None:
        """The entry the user newly chose – the one "Apply" floats over – or None if there is nothing to apply."""
        if not self.can_apply:
            return None
        card = self.default_card if self._selection is None else self._cards.get(self._selection)
        return card if card is not None and not card.isHidden() else None

    def _place_apply_button(self) -> None:
        card = self._apply_target()
        if card is None:
            self.apply_button.hide()
            return
        button = self.apply_button
        button.adjustSize()
        anchor = card.chart if isinstance(card, _GpuCard) else card  # GPU card: over the chart, right side
        top_left = card.mapTo(self, QPoint(0, 0))
        center_y = anchor.mapTo(self, QPoint(0, anchor.height() // 2)).y()
        x = top_left.x() + card.width() - button.width() - APPLY_INSET
        y = center_y - button.height() // 2
        button.move(x, max(top_left.y() + 2, min(y, top_left.y() + card.height() - button.height() - 2)))
        button.show()
        button.raise_()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        # Cards move when the window grows (status text, side panels) – place after the layout has run.
        QTimer.singleShot(0, self._place_apply_button)

    def toggle_processes(self) -> None:
        self._show_processes = not self._show_processes
        self.proc_label.setVisible(self._show_processes and self.proc_header.isVisible())
        self._update_proc_header()
        self.fit_to_content()

    def _update_proc_header(self) -> None:
        arrow = "▾" if self._show_processes else "▸"
        self.proc_header.setText(f"{tr('GPU USAGE OF THE APPLICATION')} {arrow}")

    # ------------------------------------------------------------------ show / hide
    def show_on(self, screen: QScreen) -> None:
        self.fit_to_content()
        self._screen_name = screen.name()
        g = screen.availableGeometry()
        remembered = self._positions.get(self._screen_name)
        if remembered is not None and g.contains(remembered):
            self.move(remembered)
        else:
            self.move(g.center().x() - self.width() // 2, g.top() + max(40, (g.height() - self.height()) // 3))
        self._shown_at = time.monotonic()
        self.show()
        self.raise_()
        self.activateWindow()

    @contextmanager
    def keep_open(self) -> Iterator[None]:
        """For our own dialogs/UAC prompts: losing the focus to them must not close the overlay."""
        self._dialog_open = True
        try:
            yield
        finally:
            self._dialog_open = False
            if self.isVisible():
                self.raise_()
                self.activateWindow()

    def choose_program(self) -> None:
        """File dialog for a program that is not listed. The overlay stays open meanwhile."""
        start = os.environ.get("PROGRAMFILES", "C:\\")
        self._dialog_open = True
        try:
            path, _ = QFileDialog.getOpenFileName(self, tr("Add program"), start, tr("Programs (*.exe)"))
        finally:
            self._dialog_open = False
        self.raise_()
        self.activateWindow()
        if path:
            self.program_chosen.emit(path)

    def dismiss(self, reason: str) -> None:
        if self.isVisible():
            self.hide()
            self.set_pinned(False)
            self.closed.emit(reason)

    # ------------------------------------------------------------------ dragging
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self._drag_offset is not None:
            self._drag_offset = None
            self._positions[self._screen_name] = self.pos()
        super().mouseReleaseEvent(event)

    def paintEvent(self, _event: QPaintEvent) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), RADIUS, RADIUS)
        p.fillPath(path, QColor(20, 22, 27, 232))
        p.setPen(QColor(255, 255, 255, 28))
        p.drawPath(path)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        mods = event.modifiers() & ~Qt.KeyboardModifier.KeypadModifier
        search = self.apps_panel.search
        if event.key() == Qt.Key.Key_F and mods == Qt.KeyboardModifier.ControlModifier:
            self.set_apps_open(True)
            search.setFocus()
            search.selectAll()
            return
        text = event.text()
        if (
            self._apps_open
            and mods in (Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.ShiftModifier)
            and event.key() not in _SHORTCUT_KEYS
            and text
            and text.isprintable()
            and not text.isspace()
        ):
            search.setFocus()  # type-to-search: any other character starts the search
            search.insert(text)
            return
        if event.key() == Qt.Key.Key_Escape:
            self.dismiss("escape")
        elif event.key() == Qt.Key.Key_A:
            self.toggle_pinned()
        elif event.key() == Qt.Key.Key_L:
            self.toggle_apps_panel()
        elif event.key() == Qt.Key.Key_F:
            self.toggle_analysis_panel()
        elif event.key() == Qt.Key.Key_F5:
            self.set_apps_open(True)
            if self.apps_panel.rescan_button.isEnabled():
                self.rescan_requested.emit()
        elif event.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            self._move_selection(-1 if event.key() == Qt.Key.Key_Up else 1)
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.request_apply()
        elif event.key() == Qt.Key.Key_P:
            self.toggle_processes()
        else:
            super().keyPressEvent(event)

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.ActivationChange and self.isVisible():
            self._update_opacity()
            if (
                not self._pinned
                and not self._dialog_open
                and not self.isActiveWindow()
                and time.monotonic() - self._shown_at > FOCUS_GRACE_S
            ):
                self.dismiss("focus_lost")
        super().changeEvent(event)
