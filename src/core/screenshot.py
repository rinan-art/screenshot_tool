"""Screenshot capture functionality."""

from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QGuiApplication, QPixmap, QImage
from typing import Optional, Tuple


class ScreenshotCapture:
    """Handles screenshot capture operations."""

    @staticmethod
    def capture_full_screen(screen_index: int = 0) -> QPixmap:
        """Capture the entire screen.
        
        Args:
            screen_index: Index of the screen to capture (default: primary screen)
            
        Returns:
            QPixmap containing the screenshot
        """
        screens = QGuiApplication.screens()
        if not screens:
            raise RuntimeError("No screens available")
        
        screen = screens[min(screen_index, len(screens) - 1)]
        return screen.grabWindow(0)

    @staticmethod
    def capture_region(x: int, y: int, width: int, height: int) -> QPixmap:
        """Capture a specific region of the screen.
        
        Args:
            x: X coordinate of the top-left corner
            y: Y coordinate of the top-left corner
            width: Width of the region
            height: Height of the region
            
        Returns:
            QPixmap containing the region screenshot
        """
        screen = QGuiApplication.primaryScreen()
        if not screen:
            raise RuntimeError("No primary screen available")
        
        return screen.grabWindow(0, x, y, width, height)

    @staticmethod
    def get_screen_geometry() -> Tuple[int, int, int, int]:
        """Get the geometry of the primary screen.
        
        Returns:
            Tuple of (x, y, width, height)
        """
        screen = QGuiApplication.primaryScreen()
        if not screen:
            return (0, 0, 1920, 1080)
        
        geometry = screen.geometry()
        return (geometry.x(), geometry.y(), geometry.width(), geometry.height())

    @staticmethod
    def get_all_screens_geometry() -> list:
        """Get geometry of all available screens.
        
        Returns:
            List of tuples (x, y, width, height) for each screen
        """
        return [
            (s.geometry().x(), s.geometry().y(), 
             s.geometry().width(), s.geometry().height())
            for s in QGuiApplication.screens()
        ]
