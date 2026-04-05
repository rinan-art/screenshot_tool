"""Full-screen overlay for region selection capture."""

from PyQt6.QtCore import Qt, QRect, QPoint, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont
from PyQt6.QtWidgets import QWidget, QApplication
from typing import Optional


class CaptureOverlay(QWidget):
    """Full-screen overlay for selecting a region to capture.
    
    Signals:
        region_selected: Emitted when a region is selected (x, y, width, height)
        cancelled: Emitted when capture is cancelled
    """
    
    region_selected = pyqtSignal(int, int, int, int)
    cancelled = pyqtSignal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._setup_window()
        self._init_state()
        
    def _setup_window(self) -> None:
        """Configure the overlay window properties."""
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.CrossCursor)
        
        # Cover all screens
        screens = QApplication.screens()
        total_geometry = QRect()
        for screen in screens:
            total_geometry = total_geometry.united(screen.geometry())
        
        self.setGeometry(total_geometry)
        
    def _init_state(self) -> None:
        """Initialize selection state."""
        self.start_pos: Optional[QPoint] = None
        self.end_pos: Optional[QPoint] = None
        self.is_selecting = False
        
    def showEvent(self, event) -> None:
        """Reset state when overlay is shown."""
        self._init_state()
        super().showEvent(event)
        
    def paintEvent(self, event) -> None:
        """Paint the overlay with selection rectangle."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Fill entire screen with semi-transparent black
        overlay_color = QColor(0, 0, 0, 120)
        painter.fillRect(self.rect(), overlay_color)
        
        # Draw selection rectangle if selecting
        if self.is_selecting and self.start_pos and self.end_pos:
            selection_rect = self._get_selection_rect()
            
            # Clear the selected area (make it fully transparent)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.fillRect(selection_rect, Qt.GlobalColor.transparent)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            
            # Draw border around selection
            pen = QPen(QColor(0, 150, 255), 2)
            painter.setPen(pen)
            painter.drawRect(selection_rect)
            
            # Draw dimensions text
            self._draw_dimensions(painter, selection_rect)
            
        painter.end()
        
    def _get_selection_rect(self) -> QRect:
        """Calculate the selection rectangle from start and end positions."""
        if not self.start_pos or not self.end_pos:
            return QRect()
            
        x1, y1 = self.start_pos.x(), self.start_pos.y()
        x2, y2 = self.end_pos.x(), self.end_pos.y()
        
        x = min(x1, x2)
        y = min(y1, y2)
        width = abs(x2 - x1)
        height = abs(y2 - y1)
        
        return QRect(x, y, width, height)
        
    def _draw_dimensions(self, painter: QPainter, rect: QRect) -> None:
        """Draw dimension information near the selection."""
        if rect.width() < 50 or rect.height() < 30:
            return
            
        text = f"{rect.width()} x {rect.height()}"
        
        font = QFont("Arial", 10)
        painter.setFont(font)
        
        # Draw text background
        text_rect = painter.boundingRect(rect, Qt.AlignmentFlag.AlignCenter, text)
        text_rect.adjust(-5, -2, 5, 2)
        text_rect.moveCenter(rect.center())
        
        painter.fillRect(text_rect, QColor(0, 0, 0, 180))
        
        # Draw text
        painter.setPen(QColor(255, 255, 255))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
        
    def mousePressEvent(self, event) -> None:
        """Handle mouse press to start selection."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.pos()
            self.end_pos = event.pos()
            self.is_selecting = True
            self.update()
        elif event.button() == Qt.MouseButton.RightButton:
            self.cancelled.emit()
            self.close()
            
    def mouseMoveEvent(self, event) -> None:
        """Handle mouse move to update selection."""
        if self.is_selecting:
            self.end_pos = event.pos()
            self.update()
            
    def mouseReleaseEvent(self, event) -> None:
        """Handle mouse release to complete selection."""
        if event.button() == Qt.MouseButton.LeftButton and self.is_selecting:
            self.end_pos = event.pos()
            self.is_selecting = False
            
            selection_rect = self._get_selection_rect()
            
            # Only capture if selection is large enough
            if selection_rect.width() > 10 and selection_rect.height() > 10:
                self.region_selected.emit(
                    selection_rect.x(),
                    selection_rect.y(),
                    selection_rect.width(),
                    selection_rect.height()
                )
            else:
                self.cancelled.emit()
                
            self.close()
            
    def keyPressEvent(self, event) -> None:
        """Handle key press to cancel capture."""
        if event.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
            self.close()
