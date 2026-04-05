"""Application setup and entry point helper."""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from .ui.main_window import MainWindow


def create_application() -> QApplication:
    """Create and configure the QApplication instance.
    
    Returns:
        Configured QApplication instance
    """
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Screen Capture Tool")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("ScreenCaptureTool")
    
    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Set application style
    app.setStyle("Fusion")
    
    return app


def run_application() -> int:
    """Run the application.
    
    Returns:
        Application exit code
    """
    app = create_application()
    
    window = MainWindow()
    window.show()
    
    return app.exec()
