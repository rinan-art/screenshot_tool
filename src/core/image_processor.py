"""Image processing functionality."""

from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QPixmap, QImage, QColor, QPainter, QPen
from typing import Optional, Tuple
from PIL import Image
import io


class ImageProcessor:
    """Handles image processing operations."""

    @staticmethod
    def crop_pixmap(pixmap: QPixmap, rect: QRect) -> QPixmap:
        """Crop a pixmap to the specified rectangle.
        
        Args:
            pixmap: Source pixmap to crop
            rect: QRect defining the crop region
            
        Returns:
            Cropped QPixmap
        """
        return pixmap.copy(rect)

    @staticmethod
    def pixmap_to_pil(pixmap: QPixmap) -> Image.Image:
        """Convert QPixmap to PIL Image.
        
        Args:
            pixmap: QPixmap to convert
            
        Returns:
            PIL Image object
        """
        # Convert to QImage first
        image = pixmap.toImage()
        
        # Ensure the image is in RGB32 format
        if image.format() != QImage.Format.Format_RGB32:
            image = image.convertToFormat(QImage.Format.Format_RGB32)
        
        # Get the image data
        width = image.width()
        height = image.height()
        
        # Convert to bytes
        ptr = image.bits()
        ptr.setsize(height * width * 4)
        
        # Create PIL Image
        return Image.frombytes('RGBA', (width, height), ptr, 'raw', 'BGRA')

    @staticmethod
    def pil_to_pixmap(pil_image: Image.Image) -> QPixmap:
        """Convert PIL Image to QPixmap.
        
        Args:
            pil_image: PIL Image to convert
            
        Returns:
            QPixmap object
        """
        # Convert to RGBA if necessary
        if pil_image.mode != 'RGBA':
            pil_image = pil_image.convert('RGBA')
        
        # Get image data
        data = pil_image.tobytes('raw', 'BGRA')
        
        # Create QImage
        qimage = QImage(data, pil_image.width, pil_image.height, 
                       QImage.Format.Format_RGB32)
        
        # Convert to QPixmap
        return QPixmap.fromImage(qimage)

    @staticmethod
    def save_pixmap(pixmap: QPixmap, filepath: str, 
                    quality: int = 95) -> bool:
        """Save pixmap to file.
        
        Args:
            pixmap: QPixmap to save
            filepath: Path to save the file
            quality: JPEG quality (if applicable), 0-100
            
        Returns:
            True if saved successfully, False otherwise
        """
        # Determine format from extension
        ext = filepath.lower().split('.')[-1] if '.' in filepath else 'png'
        
        format_map = {
            'png': 'PNG',
            'jpg': 'JPEG',
            'jpeg': 'JPEG',
            'bmp': 'BMP',
            'tiff': 'TIFF',
            'tif': 'TIFF',
            'webp': 'WEBP'
        }
        
        file_format = format_map.get(ext, 'PNG')
        
        if file_format == 'JPEG':
            return pixmap.save(filepath, file_format, quality)
        return pixmap.save(filepath, file_format)

    @staticmethod
    def get_image_info(pixmap: QPixmap) -> dict:
        """Get information about the image.
        
        Args:
            pixmap: QPixmap to analyze
            
        Returns:
            Dictionary with image information
        """
        return {
            'width': pixmap.width(),
            'height': pixmap.height(),
            'depth': pixmap.depth(),
            'size_bytes': pixmap.size().width() * pixmap.size().height() * 4
        }
