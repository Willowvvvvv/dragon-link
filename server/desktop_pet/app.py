"""Dragon Link - PySide6 Desktop Pet application.

A transparent, frameless, always-on-top window that renders the pixel dragon
in sync with the device. Supports drag-to-edge for cross-screen jump.
"""

import asyncio
import json
import logging
from functools import partial

from PySide6.QtCore import Qt, QTimer, QPoint, QSize, Signal, QObject
from PySide6.QtWidgets import QApplication, QWidget, QMenu
from PySide6.QtGui import QPainter, QColor, QAction

from .renderer import DesktopDragonRenderer, CANVAS_W, CANVAS_H
from .edge_detector import detect_edge
from .tray import create_tray_icon

logger = logging.getLogger("dragon-link.desktop")


class HubBridge(QObject):
    """Bridge for receiving updates from the async server hub."""
    state_updated = Signal(dict)
    chat_received = Signal(str, str)


class DragonPetWindow(QWidget):
    """Transparent frameless window hosting the desktop dragon."""

    def __init__(self, hub_bridge, send_to_device_fn=None):
        super().__init__()
        self._renderer = DesktopDragonRenderer()
        self._bridge = hub_bridge
        self._send_to_device = send_to_device_fn
        self._drag_pos = None
        self._last_edge = None

        self.setWindowTitle("Dragon Link")
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(CANVAS_W + 20, CANVAS_H + 20)

        # Position at bottom-right of screen
        screen = QApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.width() - self.width() - 50,
                      geo.height() - self.height() - 50)

        # Animation timer (~15 FPS)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.update)
        self._timer.start(66)

        # Connect signals
        self._bridge.state_updated.connect(self._on_state_update)
        self._bridge.chat_received.connect(self._on_chat)

    def _on_state_update(self, state):
        self._renderer.update_state(state)

    def _on_chat(self, user_text, reply_text):
        self._renderer.state = "talking"
        QTimer.singleShot(3000, lambda: setattr(self._renderer, 'state', 'idle'))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        painter.translate(10, 10)
        self._renderer.render(painter)
        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.pos()
        elif event.button() == Qt.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.LeftButton:
            new_pos = event.globalPosition().toPoint() - self._drag_pos
            self.move(new_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._drag_pos:
            self._drag_pos = None
            edge = detect_edge(self.pos(), self.size())
            if edge and edge != self._last_edge:
                self._last_edge = edge
                logger.info("Dragon jumped to edge: %s", edge)
                if self._send_to_device:
                    self._send_to_device({
                        "type": "animate",
                        "action": "nod",
                        "duration": 2,
                    })

    def _show_context_menu(self, pos):
        menu = QMenu(self)

        status = QAction(
            f"心情:{self._renderer.mood} 精力:{self._renderer.energy} 饥饿:{self._renderer.hunger}",
            self,
        )
        status.setEnabled(False)
        menu.addAction(status)
        menu.addSeparator()

        hide_action = QAction("隐藏", self)
        hide_action.triggered.connect(self.hide)
        menu.addAction(hide_action)

        menu.exec(pos)


def create_desktop_pet(hub=None):
    """Create and return the desktop pet window and bridge.

    If hub is provided, register callbacks for state/chat updates.
    """
    bridge = HubBridge()

    send_fn = None
    if hub:
        def _hub_callback(event_type, data):
            if event_type == "state":
                bridge.state_updated.emit(data.to_emotion_msg())
            elif event_type == "chat":
                bridge.chat_received.emit(data["user"], data["reply"])

        hub.register_desktop_callback(_hub_callback)

        def _send_to_device_sync(msg):
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.ensure_future(hub.send_to_device(msg))
            except Exception:
                pass

        send_fn = _send_to_device_sync

    window = DragonPetWindow(bridge, send_to_device_fn=send_fn)
    tray = create_tray_icon(
        window,
        on_quit=QApplication.quit,
        on_toggle=lambda: window.setVisible(not window.isVisible()),
    )

    return window, tray, bridge
