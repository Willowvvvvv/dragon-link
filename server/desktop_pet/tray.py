"""Dragon Link - System tray integration."""

from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction


def create_tray_icon(parent, on_quit, on_toggle):
    """Create a system tray icon with context menu."""
    # Generate a simple red dragon icon
    pixmap = QPixmap(32, 32)
    pixmap.fill(QColor(0, 0, 0, 0))
    p = QPainter(pixmap)
    p.setBrush(QColor(255, 51, 51))
    p.setPen(QColor(0, 0, 0))
    p.drawEllipse(4, 4, 24, 24)
    # Simple dragon eye
    p.setBrush(QColor(255, 255, 255))
    p.drawEllipse(10, 10, 6, 6)
    p.setBrush(QColor(0, 0, 0))
    p.drawEllipse(12, 12, 3, 3)
    p.end()

    icon = QIcon(pixmap)
    tray = QSystemTrayIcon(icon, parent)

    menu = QMenu()
    toggle_action = QAction("显示/隐藏灵龙", parent)
    toggle_action.triggered.connect(on_toggle)
    menu.addAction(toggle_action)

    menu.addSeparator()

    quit_action = QAction("退出", parent)
    quit_action.triggered.connect(on_quit)
    menu.addAction(quit_action)

    tray.setContextMenu(menu)
    tray.setToolTip("Dragon Link - 灵龙链路")
    tray.show()

    return tray
