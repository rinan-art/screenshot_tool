"""Main application window."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QAction, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QMessageBox, QStatusBar,
    QLabel, QToolBar, QApplication
)
from typing import Optional

from ..core.screenshot import ScreenshotCapture
from ..core.image_processor import ImageProcessor
from ..utils.helpers import get_save_path, get_supported_formats
from .capture_overlay import CaptureOverlay
from .editor_widget import EditorWidget


class MainWindow(QMainWindow):
    """Main application window for the screen capture tool."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Screen Capture Tool")
        self.setMinimumSize(900, 700)
        
        self._init_ui()
        self._init_state()
        
    def _init_ui(self) -> None:
        """Initialize the user interface."""
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Create editor widget FIRST (before menu bar needs it)
        self.editor = EditorWidget()
        self.editor.image_cropped.connect(self._on_image_cropped)
        layout.addWidget(self.editor)
        
        # Create toolbar
        self._create_toolbar()
        
        # Create menu bar (AFTER editor is created)
        self._create_menu_bar()
        
        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready - Use Capture menu or buttons to take a screenshot")
        
    def _create_toolbar(self) -> None:
        """Create the main toolbar."""
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        
        # Capture full screen button
        capture_full_action = QAction("📷 Full Screen", self)
        capture_full_action.setToolTip("Capture entire screen (F1)")
        capture_full_action.triggered.connect(self.capture_full_screen)
        toolbar.addAction(capture_full_action)
        
        # Capture region button
        capture_region_action = QAction("🎯 Select Region", self)
        capture_region_action.setToolTip("Capture selected region (F2)")
        capture_region_action.triggered.connect(self.capture_region)
        toolbar.addAction(capture_region_action)
        
        toolbar.addSeparator()
        
        # Open image button
        open_action = QAction("📂 Open Image", self)
        open_action.setToolTip("Open an existing image file")
        open_action.triggered.connect(self.open_image)
        toolbar.addAction(open_action)
        
        toolbar.addSeparator()
        
        # Save button
        save_action = QAction("💾 Save", self)
        save_action.setToolTip("Save the current image (Ctrl+S)")
        save_action.triggered.connect(self.save_image)
        toolbar.addAction(save_action)
        
        # Save As button
        save_as_action = QAction("💾 Save As...", self)
        save_as_action.setToolTip("Save the current image with a new name")
        save_as_action.triggered.connect(self.save_image_as)
        toolbar.addAction(save_as_action)
        
        toolbar.addSeparator()
        
        # Copy to clipboard button
        copy_action = QAction("📋 Copy", self)
        copy_action.setToolTip("Copy image to clipboard (Ctrl+C)")
        copy_action.triggered.connect(self.copy_to_clipboard)
        toolbar.addAction(copy_action)
        
    def _create_menu_bar(self) -> None:
        """Create the menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        open_action = QAction("&Open Image...", self)
        open_action.setShortcut(QKeySequence("Ctrl+O"))
        open_action.triggered.connect(self.open_image)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence("Ctrl+S"))
        save_action.triggered.connect(self.save_image)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        save_as_action.triggered.connect(self.save_image_as)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Capture menu
        capture_menu = menubar.addMenu("&Capture")
        
        capture_full_action = QAction("&Full Screen", self)
        capture_full_action.setShortcut(QKeySequence("F1"))
        capture_full_action.triggered.connect(self.capture_full_screen)
        capture_menu.addAction(capture_full_action)
        
        capture_region_action = QAction("&Select Region", self)
        capture_region_action.setShortcut(QKeySequence("F2"))
        capture_region_action.triggered.connect(self.capture_region)
        capture_menu.addAction(capture_region_action)
        
        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        
        copy_action = QAction("&Copy to Clipboard", self)
        copy_action.setShortcut(QKeySequence("Ctrl+C"))
        copy_action.triggered.connect(self.copy_to_clipboard)
        edit_menu.addAction(copy_action)
        
        edit_menu.addSeparator()
        
        crop_action = QAction("Start &Crop", self)
        crop_action.triggered.connect(self.editor.start_crop_mode)
        edit_menu.addAction(crop_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def _init_state(self) -> None:
        """Initialize application state."""
        self.current_pixmap: Optional[QPixmap] = None
        self.current_filepath: Optional[str] = None
        self.capture_overlay: Optional[CaptureOverlay] = None
        
    def capture_full_screen(self) -> None:
        """Capture the entire screen."""
        try:
            self.hide()
            QApplication.processEvents()
            
            pixmap = ScreenshotCapture.capture_full_screen()
            self._load_pixmap(pixmap, "Full screen capture")
            
            self.show()
            self.raise_()
            self.activateWindow()
            
        except Exception as e:
            self.show()
            QMessageBox.critical(self, "Capture Error", f"Failed to capture screen:\n{str(e)}")
            
    def capture_region(self) -> None:
        """Capture a selected region of the screen."""
        self.hide()
        QApplication.processEvents()
        
        # Create and show capture overlay
        self.capture_overlay = CaptureOverlay()
        self.capture_overlay.region_selected.connect(self._on_region_selected)
        self.capture_overlay.cancelled.connect(self._on_capture_cancelled)
        self.capture_overlay.show()
        
    def _on_region_selected(self, x: int, y: int, width: int, height: int) -> None:
        """Handle region selection from overlay.
        
        Args:
            x: X coordinate of selected region
            y: Y coordinate of selected region
            width: Width of selected region
            height: Height of selected region
        """
        try:
            pixmap = ScreenshotCapture.capture_region(x, y, width, height)
            self._load_pixmap(pixmap, f"Region capture ({width}x{height})")
        except Exception as e:
            QMessageBox.critical(self, "Capture Error", f"Failed to capture region:\n{str(e)}")
        finally:
            self.show()
            self.raise_()
            self.activateWindow()
            self.capture_overlay = None
            
    def _on_capture_cancelled(self) -> None:
        """Handle capture cancellation."""
        self.show()
        self.raise_()
        self.activateWindow()
        self.capture_overlay = None
        
    def open_image(self) -> None:
        """Open an existing image file."""
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "Open Image",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp *.tiff *.webp *.gif);;All Files (*)"
        )
        
        if filepath:
            pixmap = QPixmap(filepath)
            if pixmap.isNull():
                QMessageBox.critical(self, "Error", f"Failed to load image:\n{filepath}")
                return
                
            self._load_pixmap(pixmap, f"Opened: {filepath}")
            self.current_filepath = filepath
            
    def _load_pixmap(self, pixmap: QPixmap, status_msg: str) -> None:
        """Load a pixmap into the editor.
        
        Args:
            pixmap: QPixmap to load
            status_msg: Status message to display
        """
        self.current_pixmap = pixmap
        self.editor.set_image(pixmap)
        self.status_bar.showMessage(f"{status_msg} - {pixmap.width()}x{pixmap.height()} pixels")
        
    def save_image(self) -> None:
        """Save the current image."""
        if not self.current_pixmap:
            QMessageBox.warning(self, "No Image", "No image to save!")
            return
            
        if self.current_filepath:
            success = ImageProcessor.save_pixmap(self.current_pixmap, self.current_filepath)
            if success:
                self.status_bar.showMessage(f"Saved to: {self.current_filepath}")
            else:
                QMessageBox.critical(self, "Error", "Failed to save image!")
        else:
            self.save_image_as()
            
    def save_image_as(self) -> None:
        """Save the current image with a new filename."""
        if not self.current_pixmap:
            QMessageBox.warning(self, "No Image", "No image to save!")
            return
            
        default_path = get_save_path()
        
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Save Image",
            default_path,
            "PNG Image (*.png);;JPEG Image (*.jpg *.jpeg);;BMP Image (*.bmp);;"
            "TIFF Image (*.tiff *.tif);;WebP Image (*.webp);;All Files (*)"
        )
        
        if filepath:
            success = ImageProcessor.save_pixmap(self.current_pixmap, filepath)
            if success:
                self.current_filepath = filepath
                self.status_bar.showMessage(f"Saved to: {filepath}")
            else:
                QMessageBox.critical(self, "Error", "Failed to save image!")
                
    def copy_to_clipboard(self) -> None:
        """Copy the current image to clipboard."""
        if not self.current_pixmap:
            QMessageBox.warning(self, "No Image", "No image to copy!")
            return
            
        clipboard = QApplication.clipboard()
        clipboard.setPixmap(self.current_pixmap)
        self.status_bar.showMessage("Image copied to clipboard")
        
    def _on_image_cropped(self, pixmap: QPixmap) -> None:
        """Handle image crop event.
        
        Args:
            pixmap: Cropped pixmap
        """
        self.current_pixmap = pixmap
        self.status_bar.showMessage(f"Image cropped - {pixmap.width()}x{pixmap.height()} pixels")
        
    def show_about(self) -> None:
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Screen Capture Tool",
            "<h2>Screen Capture Tool</h2>"
            "<p>Version 1.0.0</p>"
            "<p>A PyQt6-based screenshot capture and editing application.</p>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>Full screen capture (F1)</li>"
            "<li>Region selection capture (F2)</li>"
            "<li>Image cropping</li>"
            "<li>Save in multiple formats</li>"
            "<li>Copy to clipboard</li>"
            "</ul>"
        )
