"""Image editor widget with crop functionality."""

from PyQt6.QtCore import Qt, QRect, QRectF, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QMouseEvent, QKeyEvent
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGraphicsView, QGraphicsScene, 
    QGraphicsPixmapItem, QGraphicsRectItem, QFrame
)
from typing import Optional


class CropOverlay(QGraphicsRectItem):
    """Draggable crop selection overlay."""
    
    HANDLE_SIZE = 8
    MIN_SIZE = 20
    
    def __init__(self, rect: QRectF, parent=None):
        super().__init__(rect, parent)
        self.setPen(QPen(QColor(0, 150, 255), 2))
        self.setBrush(QBrush(QColor(0, 150, 255, 30)))
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setAcceptHoverEvents(True)
        
        self._resizing = False
        self._resize_handle = None
        self._start_rect = None
        self._start_pos = None
        
    def paint(self, painter: QPainter, option, widget=None) -> None:
        """Paint the crop overlay with handles."""
        super().paint(painter, option, widget)
        
        # Draw resize handles
        painter.setBrush(QBrush(QColor(0, 150, 255)))
        painter.setPen(Qt.PenStyle.NoPen)
        
        rect = self.rect()
        handle_size = self.HANDLE_SIZE
        
        handles = [
            rect.topLeft(), rect.topRight(),
            rect.bottomLeft(), rect.bottomRight(),
            QPointF(rect.center().x(), rect.top()),
            QPointF(rect.center().x(), rect.bottom()),
            QPointF(rect.left(), rect.center().y()),
            QPointF(rect.right(), rect.center().y())
        ]
        
        for handle in handles:
            handle_rect = QRectF(
                handle.x() - handle_size/2,
                handle.y() - handle_size/2,
                handle_size, handle_size
            )
            painter.drawRect(handle_rect)


class EditorWidget(QWidget):
    """Widget for viewing and editing screenshots.
    
    Signals:
        image_cropped: Emitted when image is cropped (new_pixmap)
        crop_cancelled: Emitted when crop is cancelled
    """
    
    image_cropped = pyqtSignal(object)  # QPixmap
    crop_cancelled = pyqtSignal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._setup_ui()
        self._init_state()
        
    def _setup_ui(self) -> None:
        """Setup the editor UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Info label
        self.info_label = QLabel("No image loaded")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet("color: #666; padding: 5px;")
        layout.addWidget(self.info_label)
        
        # Graphics view for image display
        self.view = QGraphicsView()
        self.view.setFrameShape(QFrame.Shape.StyledPanel)
        self.view.setStyleSheet("background-color: #2a2a2a;")
        self.view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        layout.addWidget(self.view)
        
        # Create scene
        self.scene = QGraphicsScene()
        self.view.setScene(self.scene)
        
        # Control buttons
        controls_layout = QHBoxLayout()
        
        self.crop_btn = QPushButton("🎯 Start Crop")
        self.crop_btn.setToolTip("Start cropping mode")
        self.crop_btn.clicked.connect(self.start_crop_mode)
        controls_layout.addWidget(self.crop_btn)
        
        self.apply_crop_btn = QPushButton("✓ Apply Crop")
        self.apply_crop_btn.setToolTip("Apply the crop selection")
        self.apply_crop_btn.clicked.connect(self.apply_crop)
        self.apply_crop_btn.setEnabled(False)
        controls_layout.addWidget(self.apply_crop_btn)
        
        self.cancel_crop_btn = QPushButton("✗ Cancel Crop")
        self.cancel_crop_btn.setToolTip("Cancel cropping")
        self.cancel_crop_btn.clicked.connect(self.cancel_crop)
        self.cancel_crop_btn.setEnabled(False)
        controls_layout.addWidget(self.cancel_crop_btn)
        
        controls_layout.addStretch()
        
        self.zoom_in_btn = QPushButton("Zoom In")
        self.zoom_in_btn.clicked.connect(self.zoom_in)
        controls_layout.addWidget(self.zoom_in_btn)
        
        self.zoom_out_btn = QPushButton("Zoom Out")
        self.zoom_out_btn.clicked.connect(self.zoom_out)
        controls_layout.addWidget(self.zoom_out_btn)
        
        self.fit_btn = QPushButton("Fit to Window")
        self.fit_btn.clicked.connect(self.fit_to_window)
        controls_layout.addWidget(self.fit_btn)
        
        layout.addLayout(controls_layout)
        
    def _init_state(self) -> None:
        """Initialize editor state."""
        self.current_pixmap: Optional[QPixmap] = None
        self.pixmap_item: Optional[QGraphicsPixmapItem] = None
        self.crop_overlay: Optional[CropOverlay] = None
        self.is_cropping = False
        self._zoom_factor = 1.0
        
    def set_image(self, pixmap: QPixmap) -> None:
        """Set the image to display in the editor.
        
        Args:
            pixmap: QPixmap to display
        """
        self.current_pixmap = pixmap
        
        # Clear scene
        self.scene.clear()
        self.crop_overlay = None
        self.is_cropping = False
        self._update_crop_buttons()
        
        # Add pixmap to scene
        self.pixmap_item = QGraphicsPixmapItem(pixmap)
        self.scene.addItem(self.pixmap_item)
        
        # Set scene rect to image size
        self.scene.setSceneRect(0, 0, pixmap.width(), pixmap.height())
        
        # Update info label
        self.info_label.setText(
            f"Image: {pixmap.width()} x {pixmap.height()} pixels"
        )
        
        # Fit to window
        self.fit_to_window()
        
    def start_crop_mode(self) -> None:
        """Start crop mode - create a crop overlay."""
        if not self.current_pixmap or self.is_cropping:
            return
            
        self.is_cropping = True
        
        # Create initial crop rectangle (centered, 80% of image)
        img_width = self.current_pixmap.width()
        img_height = self.current_pixmap.height()
        
        crop_width = int(img_width * 0.8)
        crop_height = int(img_height * 0.8)
        crop_x = (img_width - crop_width) // 2
        crop_y = (img_height - crop_height) // 2
        
        self.crop_overlay = CropOverlay(QRectF(crop_x, crop_y, crop_width, crop_height))
        self.scene.addItem(self.crop_overlay)
        
        self._update_crop_buttons()
        
    def apply_crop(self) -> None:
        """Apply the crop selection."""
        if not self.crop_overlay or not self.current_pixmap:
            return
            
        # Get crop rectangle
        rect = self.crop_overlay.rect().toRect()
        
        # Ensure rect is within image bounds
        rect = rect.intersected(self.current_pixmap.rect())
        
        if rect.width() > 0 and rect.height() > 0:
            # Crop the pixmap
            cropped = self.current_pixmap.copy(rect)
            self.current_pixmap = cropped
            
            # Update display
            self.set_image(cropped)
            
            # Emit signal
            self.image_cropped.emit(cropped)
            
    def cancel_crop(self) -> None:
        """Cancel crop mode."""
        if self.crop_overlay:
            self.scene.removeItem(self.crop_overlay)
            self.crop_overlay = None
            
        self.is_cropping = False
        self._update_crop_buttons()
        self.crop_cancelled.emit()
        
    def _update_crop_buttons(self) -> None:
        """Update button states based on crop mode."""
        self.crop_btn.setEnabled(not self.is_cropping)
        self.apply_crop_btn.setEnabled(self.is_cropping)
        self.cancel_crop_btn.setEnabled(self.is_cropping)
        
    def zoom_in(self) -> None:
        """Zoom in on the image."""
        self._zoom_factor *= 1.25
        self.view.setTransform(
            self.view.transform().scale(1.25, 1.25)
        )
        
    def zoom_out(self) -> None:
        """Zoom out from the image."""
        self._zoom_factor *= 0.8
        self.view.setTransform(
            self.view.transform().scale(0.8, 0.8)
        )
        
    def fit_to_window(self) -> None:
        """Fit the image to the view window."""
        self.view.fitInView(
            self.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio
        )
        self._zoom_factor = 1.0
        
    def get_current_pixmap(self) -> Optional[QPixmap]:
        """Get the current pixmap (possibly cropped).
        
        Returns:
            Current QPixmap or None
        """
        return self.current_pixmap
        
    def clear(self) -> None:
        """Clear the editor."""
        self.scene.clear()
        self.current_pixmap = None
        self.pixmap_item = None
        self.crop_overlay = None
        self.is_cropping = False
        self._update_crop_buttons()
        self.info_label.setText("No image loaded")
