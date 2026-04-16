"""Dragon Link - Screen edge detection for cross-screen dragon jump."""

from PySide6.QtCore import QRect
from PySide6.QtWidgets import QApplication


def detect_edge(window_pos, window_size):
    """Check if the window is at a screen edge.

    Returns: "left", "right", "top", "bottom", or None
    """
    screen = QApplication.primaryScreen()
    if not screen:
        return None

    geo = screen.availableGeometry()
    x, y = window_pos.x(), window_pos.y()
    w, h = window_size.width(), window_size.height()

    threshold = 10

    if x <= geo.x() + threshold:
        return "left"
    if x + w >= geo.x() + geo.width() - threshold:
        return "right"
    if y <= geo.y() + threshold:
        return "top"
    if y + h >= geo.y() + geo.height() - threshold:
        return "bottom"

    return None
