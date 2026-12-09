from PySide6.QtCore import QEvent, Qt

from gpucc.core.models import Confidence, ObservedGpu, ProcessGpuSummary, TargetApp
from gpucc.ui.overlay.viewmodel import build_state
from gpucc.ui.overlay.window import OverlayWindow


def test_render_and_escape(qtbot, discovery, keys):
    w = OverlayWindow()
    qtbot.addWidget(w)
    target = TargetApp(1, 2, r"C:\x\Unity.exe", "t", "c", file_description="Unity Editor")
    obs = ObservedGpu(keys["intel"], Confidence.HIGH, (ProcessGpuSummary(keys["intel"], 12.0, 1 << 30, {"3D": 12.0}),))
    w.apply_state(
        build_state(
            target=target, discovery=discovery, snapshot=None, observed=obs, preferred=None, hotkey_text="Strg+Alt+G"
        )
    )
    assert w.title.text() == "Unity Editor"
    assert len(w._cards) == 3
    w.apply_state(
        build_state(target=None, discovery=discovery, snapshot=None, observed=None, preferred=None, hotkey_text="")
    )
    assert w.status_block.isHidden()

    from PySide6.QtGui import QGuiApplication

    reasons = []
    w.closed.connect(reasons.append)
    w.show_on(QGuiApplication.primaryScreen())
    qtbot.waitExposed(w)
    qtbot.keyClick(w, Qt.Key.Key_Escape)
    assert reasons == ["escape"] and not w.isVisible()


def test_close_button_closes_even_when_pinned(qtbot):
    from PySide6.QtGui import QGuiApplication

    w = OverlayWindow()
    qtbot.addWidget(w)
    reasons = []
    w.closed.connect(reasons.append)
    w.show_on(QGuiApplication.primaryScreen())
    w.set_pinned(True)
    qtbot.mouseClick(w.close_button, Qt.MouseButton.LeftButton)
    assert reasons == ["close_button"] and not w.isVisible() and not w.pinned


def test_loaded_ai_models_section_is_plain_text(qtbot, discovery):
    from gpucc.localai.runtimes import LoadedModel, ModelReport

    w = OverlayWindow()
    qtbot.addWidget(w)
    target = TargetApp(0, 7, r"C:\x\ollama.exe", "", "")
    common = dict(target=target, discovery=discovery, snapshot=None, observed=None, preferred=None, hotkey_text="")
    report = ModelReport("Ollama", True, (LoadedModel("<b>bold</b>"),))
    w.apply_state(build_state(**common, ai_runtime="Ollama", ai_enabled=True, ai_report=report))
    assert not w.ai_header.isHidden() and w.ai_header.text() == "GELADENE KI-MODELLE (OLLAMA)"
    assert w.ai_label.textFormat() == Qt.TextFormat.PlainText and "<b>bold</b>" in w.ai_label.text()
    w.apply_state(build_state(**common, ai_runtime="Ollama", ai_enabled=False))
    assert w.ai_header.isHidden() and w.ai_label.isHidden()


def test_process_section_toggles_on_click_and_p(qtbot, discovery, keys):
    w = OverlayWindow()
    qtbot.addWidget(w)
    target = TargetApp(1, 2, r"C:\x\blender.exe", "t", "c")
    obs = ObservedGpu(keys["nvidia"], Confidence.HIGH, (ProcessGpuSummary(keys["nvidia"], 90.0, 1 << 30, {}),))
    w.apply_state(
        build_state(target=target, discovery=discovery, snapshot=None, observed=obs, preferred=None, hotkey_text="")
    )
    w.show()
    qtbot.waitExposed(w)
    start = w.proc_label.isVisible()
    qtbot.mouseClick(w.proc_header, Qt.MouseButton.LeftButton)
    assert w.proc_label.isVisible() is not start
    assert ("▾" if w.proc_label.isVisible() else "▸") in w.proc_header.text()
    qtbot.keyClick(w, Qt.Key.Key_P)
    assert w.proc_label.isVisible() is start
    assert w._drag_offset is None  # clicking the header must not start a window drag


def test_long_status_never_squeezes_the_gpu_cards(qtbot, discovery, keys):
    """Regression: adjustSize() capped the window at 2/3 of the screen height."""
    from gpucc.assignment.win_pref import interpret
    from gpucc.i18n import set_language

    set_language("fr")  # longest texts
    w = OverlayWindow()
    qtbot.addWidget(w)
    game = TargetApp(1, 5, r"D:\Games\Game.exe", "Example Game", "c", started_at=2000.0)
    state = build_state(
        target=game,
        discovery=discovery,
        snapshot=None,
        observed=ObservedGpu(keys["nvidia"], Confidence.HIGH),
        preferred=interpret("SpecificAdapter=8086&E222&60271849;GpuPreference=1073741824;", discovery),
        hotkey_text="",
        last_change_at=1000.0,
    )
    w.apply_state(state)
    screen_h = w.screen().availableGeometry().height()
    assert w.height() >= min(w.heightForWidth(w.width()), screen_h - 16)
    assert w.height() <= screen_h


def test_subtitle_elides_before_the_buttons(qtbot, discovery):
    w = OverlayWindow()
    qtbot.addWidget(w)
    long_path = "C:\\Program Files\\" + "Very Long Folder Name\\" * 6 + "app.exe"
    target = TargetApp(1, 2, long_path, "t", "c", file_description="App")
    w.apply_state(
        build_state(target=target, discovery=discovery, snapshot=None, observed=None, preferred=None, hotkey_text="")
    )
    assert "…" in w.subtitle.text() and w.subtitle.text().startswith("app")
    assert w.subtitle.fontMetrics().horizontalAdvance(w.subtitle.text()) <= w._subtitle_width()


def test_gpu_selection_and_apply(qtbot, discovery, keys):
    from gpucc.assignment.win_pref import interpret

    w = OverlayWindow()
    qtbot.addWidget(w)
    target = TargetApp(1, 2, r"C:\x\blender.exe", "t", "c", file_description="Blender")
    state = build_state(
        target=target,
        discovery=discovery,
        snapshot=None,
        observed=None,
        preferred=interpret("GpuPreference=2;", discovery),
        hotkey_text="",
    )
    w.apply_state(state)
    assert w.selection == keys["intel"] and not w.can_apply  # follows stored preference
    applied = []
    w.apply_requested.connect(applied.append)
    w.request_apply()
    assert applied == []  # nothing chosen → nothing written

    w._cards[keys["nvidia"]].clicked.emit()
    assert w.selection == keys["nvidia"] and w.can_apply
    w.apply_state(state)  # live refresh must not reset the user's pick
    assert w.selection == keys["nvidia"]
    qtbot.keyClick(w, Qt.Key.Key_Return)
    assert applied == [keys["nvidia"]]

    w.mark_applied()
    w.apply_state(state)  # after apply the selection follows the (re-read) preference again
    assert w.selection == keys["intel"]
    w.default_card.clicked.emit()
    assert w.selection is None and w.can_apply
    qtbot.keyClick(w, Qt.Key.Key_Down)  # None → first GPU
    assert w.selection == discovery.gpus[0].key


def test_apply_button_floats_over_the_chosen_entry(qtbot, discovery, keys):
    from PySide6.QtCore import QRect

    from gpucc.assignment.win_pref import interpret

    w = OverlayWindow()
    qtbot.addWidget(w)
    target = TargetApp(1, 2, r"C:\x\blender.exe", "t", "c", file_description="Blender")
    state = build_state(
        target=target,
        discovery=discovery,
        snapshot=None,
        observed=None,
        preferred=interpret("GpuPreference=2;", discovery),
        hotkey_text="",
    )
    w.apply_state(state)
    w.show()
    qtbot.waitExposed(w)
    assert not w.apply_button.isVisible()  # nothing new chosen yet

    def inside(card) -> bool:
        box = QRect(card.mapTo(w, card.rect().topLeft()), card.size())
        return box.contains(w.apply_button.geometry())

    w.select(keys["nvidia"])
    assert w.apply_button.isVisible() and inside(w._cards[keys["nvidia"]])
    w.select(None)
    assert w.apply_button.isVisible() and inside(w.default_card)
    w.select(keys["intel"])  # back to the stored preference → nothing to apply
    assert not w.apply_button.isVisible()
    applied = []
    w.apply_requested.connect(applied.append)
    w.select(keys["nvidia"])
    w.apply_button.click()
    assert applied == [keys["nvidia"]]


def test_selection_disabled_for_protected_process(qtbot, discovery, keys):
    w = OverlayWindow()
    qtbot.addWidget(w)
    t = TargetApp(1, 4, None, "Secure", "Cls", access_denied=True)
    w.apply_state(
        build_state(target=t, discovery=discovery, snapshot=None, observed=None, preferred=None, hotkey_text="")
    )
    w.select(keys["nvidia"])
    assert w.selection is None and not w.can_apply
    assert "geschützt" in w.apply_hint.text()


def test_apps_panel(qtbot):
    from PySide6.QtGui import QGuiApplication

    from gpucc.ui.overlay.applist import AppGroup, AppListRow

    w = OverlayWindow()
    qtbot.addWidget(w)
    w.show_on(QGuiApplication.primaryScreen())
    qtbot.waitExposed(w)
    toggled, picked, follow = [], [], []
    w.apps_panel_toggled.connect(toggled.append)
    w.app_selected.connect(picked.append)
    w.follow_requested.connect(lambda: follow.append(True))
    width = w.width()
    qtbot.keyClick(w, Qt.Key.Key_L)
    assert w.apps_open and toggled == [True] and w.width() > width

    rows = [
        AppListRow("c:\\a\\aom.exe", "Age of Mythology", "nutzt RTX", AppGroup.RUNNING, 99.0),
        AppListRow("c:\\b\\blender.exe", "Blender", "bevorzugt RTX", AppGroup.SAVED, 0.0),
    ]
    w.set_app_list(rows, current_key="c:\\a\\aom.exe", following=True)
    panel = w.apps_panel
    assert panel.list.count() == 4  # 2 group headers + 2 apps
    assert panel.follow_button.isHidden()
    panel._on_item(panel.list.item(3))
    assert picked == ["c:\\b\\blender.exe"]

    panel.search.setText("blend")
    assert panel.list.item(1).isHidden() and not panel.list.item(3).isHidden()
    assert panel.list.item(0).isHidden()  # empty group header hidden too

    w.set_app_list(rows, current_key="c:\\b\\blender.exe", following=False)
    assert not panel.follow_button.isHidden()
    panel.follow_button.click()
    assert follow == [True]
    w.set_apps_open(False)
    assert not w.apps_open and w.width() == width


def test_categories_fold_collapsed_by_default_and_report_state(qtbot):
    from gpucc.ui.overlay.applist import AppGroup, AppListRow

    w = OverlayWindow()
    qtbot.addWidget(w)
    panel = w.apps_panel
    rows = [
        AppListRow("c:\\a\\aom.exe", "Age of Mythology", "", AppGroup.RUNNING, 99.0),
        AppListRow("c:\\b\\blender.exe", "Blender", "", AppGroup.SAVED, 0.0),
        AppListRow("c:\\c\\code.exe", "Code", "", AppGroup.SAVED, 0.0),
    ]
    w.set_app_list(rows, current_key=None, following=True)
    headers = [panel.list.item(0), panel.list.item(2)]
    apps = [panel.list.item(1), panel.list.item(3), panel.list.item(4)]
    assert all(not h.isHidden() for h in headers)
    assert all(a.isHidden() for a in apps)  # collapsed by default
    assert headers[1].text().startswith("▸") and headers[1].text().endswith("(2)")

    states = []
    panel.expanded_changed.connect(states.append)
    panel._on_item(headers[1])  # click on "Saved" unfolds it
    assert states == [frozenset({"saved"})] and headers[1].text().startswith("▾")
    assert apps[0].isHidden() and not apps[1].isHidden() and not apps[2].isHidden()

    w.set_app_list(list(reversed(rows)), current_key=None, following=True)  # rebuild keeps the fold state
    assert panel.expanded_groups == {"saved"}

    panel.search.setText("myth")  # a search shows matches in folded categories too
    aom = panel._labels["c:\\a\\aom.exe"][0]
    assert not aom.isHidden()
    panel.search.clear()
    assert aom.isHidden()

    restored = OverlayWindow()
    qtbot.addWidget(restored)
    restored.apps_panel.set_expanded_groups(["running", "bogus"])  # saved state; unknown values ignored
    restored.set_app_list(rows, current_key=None, following=True)
    assert restored.apps_panel.expanded_groups == {"running"}
    assert not restored.apps_panel.list.item(1).isHidden() and restored.apps_panel.list.item(3).isHidden()


def test_footer_shortcuts_work_with_open_app_list(qtbot, discovery, keys):
    """Regression: the search field took the focus when the list opened and swallowed A/L/F/P."""
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtWidgets import QApplication

    w = OverlayWindow()
    qtbot.addWidget(w)
    target = TargetApp(1, 2, r"C:\x\blender.exe", "t", "c", file_description="Blender")
    w.apply_state(
        build_state(target=target, discovery=discovery, snapshot=None, observed=None, preferred=None, hotkey_text="")
    )
    w.show_on(QGuiApplication.primaryScreen())
    qtbot.waitExposed(w)
    w.activateWindow()
    qtbot.waitUntil(w.isActiveWindow)  # other tests' windows must not keep the keyboard focus
    search = w.apps_panel.search

    def press(key, mod=Qt.KeyboardModifier.NoModifier):
        qtbot.keyClick(QApplication.focusWidget() or w, key, mod)

    press(Qt.Key.Key_L)
    assert w.apps_open and not search.hasFocus()
    press(Qt.Key.Key_A)
    assert w._pinned and search.text() == ""
    press(Qt.Key.Key_A)
    press(Qt.Key.Key_F)
    assert w.analysis_open
    press(Qt.Key.Key_F)
    press(Qt.Key.Key_P)
    assert w._show_processes and search.text() == ""
    press(Qt.Key.Key_Down)
    assert w.selection == discovery.gpus[0].key

    press(Qt.Key.Key_B)  # any other letter starts the search …
    assert search.hasFocus() and search.text() == "b"
    press(Qt.Key.Key_A)  # … and while searching, letters are text
    assert search.text() == "ba" and not w._pinned
    press(Qt.Key.Key_Escape)  # first Esc clears, second gives the keys back, third closes
    assert search.text() == "" and w.isVisible()
    press(Qt.Key.Key_Escape)
    assert not search.hasFocus() and w.isVisible()
    press(Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    assert search.hasFocus()
    press(Qt.Key.Key_Escape)
    press(Qt.Key.Key_L)
    assert not w.apps_open

    # Clicking the list must not steal the keys (type-ahead search / arrow keys of the list).
    assert w.apps_panel.list.focusPolicy() == Qt.FocusPolicy.NoFocus
    press(Qt.Key.Key_Escape)
    assert not w.isVisible()


def _rows(n, load=0.0, order=None):
    from gpucc.ui.overlay.applist import AppGroup, AppListRow

    idx = order or range(n)
    return [AppListRow(f"k{i}", f"App {i}", f"nutzt Arc {load:.0f} %", AppGroup.RUNNING, load) for i in idx]


def test_rescan_button_and_f5(qtbot):
    from PySide6.QtGui import QGuiApplication

    w = OverlayWindow()
    qtbot.addWidget(w)
    w.show_on(QGuiApplication.primaryScreen())
    qtbot.waitExposed(w)
    requests = []
    w.rescan_requested.connect(lambda: requests.append(True))
    qtbot.keyClick(w, Qt.Key.Key_F5)  # opens the panel and requests a rescan
    assert w.apps_open and requests == [True]
    panel = w.apps_panel
    panel.set_scan_state(True, None)
    assert not panel.rescan_button.isEnabled() and "eingelesen" in panel.scan_status.text()
    qtbot.keyClick(w, Qt.Key.Key_F5)  # ignored while a scan is running
    assert requests == [True]
    panel.set_scan_state(False, (37, 24))
    assert panel.rescan_button.isEnabled() and panel.scan_status.text() == "24 Programme · 37 Spiele gefunden"
    panel.rescan_button.click()
    assert requests == [True, True]


def test_app_list_updates_in_place_without_scroll_jump(qtbot):
    from gpucc.ui.overlay.window import _AppPanel

    panel = _AppPanel()
    qtbot.addWidget(panel)
    panel.resize(270, 200)
    panel.show()
    qtbot.waitExposed(panel)
    panel.set_rows(_rows(30), "k3", True)
    bar = panel.list.verticalScrollBar()
    bar.setValue(bar.maximum() // 2)
    pos = bar.value()
    item_before = panel.list.item(10)

    panel.set_rows(_rows(30, load=42.0), "k3", True)  # only texts change (every 3 s refresh)
    assert panel.list.item(10) is item_before  # no rebuild
    assert bar.value() == pos
    assert "42 %" in panel._labels["k9"][1].text()


def test_app_list_reorder_waits_while_user_scrolls(qtbot, monkeypatch):
    from gpucc.ui.overlay.window import _AppPanel

    panel = _AppPanel()
    qtbot.addWidget(panel)
    panel.set_rows(_rows(5), None, True)
    monkeypatch.setattr(panel, "_user_is_scrolling", lambda: True)
    panel.set_rows(_rows(6), None, True)  # new app appeared
    assert panel.list.count() == 6  # 1 header + 5 apps, unchanged for now
    assert panel._pending is not None
    monkeypatch.setattr(panel, "_user_is_scrolling", lambda: False)
    panel.eventFilter(panel.list, QEvent(QEvent.Type.Leave))  # mouse leaves the list
    assert panel.list.count() == 7 and panel._pending is None


def test_smooth_wheel_animates_to_target(qtbot):
    from PySide6.QtCore import QPoint, QPointF
    from PySide6.QtGui import QWheelEvent

    from gpucc.ui.overlay.window import WHEEL_STEP_PX, _AppPanel

    panel = _AppPanel()
    qtbot.addWidget(panel)
    panel.resize(270, 200)
    panel.show()
    qtbot.waitExposed(panel)
    panel.set_rows(_rows(40), None, True)
    bar = panel.list.verticalScrollBar()
    bar.setValue(0)

    def notch(dy):
        return QWheelEvent(
            QPointF(10, 10),
            QPointF(10, 10),
            QPoint(0, 0),
            QPoint(0, dy),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        )

    assert panel._wheel.eventFilter(panel.list.viewport(), notch(-120))  # consumed → animated
    assert panel._wheel.eventFilter(panel.list.viewport(), notch(-120))  # second notch accumulates
    qtbot.waitUntil(lambda: bar.value() == min(2 * WHEEL_STEP_PX, bar.maximum()), timeout=1000)
    assert panel._wheel.recently_used()


def test_pinning(qtbot):
    from PySide6.QtGui import QGuiApplication

    w = OverlayWindow()
    qtbot.addWidget(w)
    changes = []
    w.pinned_changed.connect(changes.append)
    w.show_on(QGuiApplication.primaryScreen())
    qtbot.waitExposed(w)
    qtbot.keyClick(w, Qt.Key.Key_A)
    assert w.pinned and "Angeheftet" in w.pin_button.text() and "A lösen" in w.footer.text()
    w.pin_button.click()
    assert not w.pinned
    w.set_pinned(True)
    w.dismiss("hotkey")  # closing always unpins → next open is transient again
    assert not w.pinned and not w.isVisible()
    assert changes == [True, False, True, False]


def test_remembers_dragged_position(qtbot):
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QGuiApplication

    screen = QGuiApplication.primaryScreen()
    w = OverlayWindow()
    qtbot.addWidget(w)
    w.show_on(screen)
    qtbot.waitExposed(w)
    target = screen.availableGeometry().topLeft() + QPoint(50, 60)
    w._positions[screen.name()] = target  # what mouseReleaseEvent stores after a drag
    w.dismiss("escape")
    w.show_on(screen)
    assert w.pos() == target
