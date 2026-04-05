"""Helper utility functions."""

import os
from pathlib import Path
from typing import Optional
from datetime import datetime


def get_save_path(default_name: Optional[str] = None, 
                  directory: Optional[str] = None,
                  extension: str = 'png') -> str:
    """Generate a default save path for screenshots.
    
    Args:
        default_name: Optional default filename (without extension)
        directory: Optional directory path
        extension: File extension (default: png)
        
    Returns:
        Full file path
    """
    if directory is None:
        directory = str(Path.home() / 'Pictures')
    
    ensure_dir(directory)
    
    if default_name is None:
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        default_name = f'screenshot_{timestamp}'
    
    return os.path.join(directory, f'{default_name}.{extension}')


def ensure_dir(directory: str) -> None:
    """Ensure a directory exists, creating it if necessary.
    
    Args:
        directory: Directory path to ensure exists
    """
    Path(directory).mkdir(parents=True, exist_ok=True)


def get_supported_formats() -> list:
    """Get list of supported image formats.
    
    Returns:
        List of file extensions
    """
    return ['PNG', 'JPEG', 'JPG', 'BMP', 'TIFF', 'WEBP']
