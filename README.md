# Screen Capture Tool

A PyQt6-based screenshot capture and editing application with a clean, organized architecture.

## Features

- **Full Screen Capture** (F1) - Capture your entire screen
- **Region Selection Capture** (F2) - Select a specific area to capture
- **Image Viewer** - View captured screenshots with zoom and pan
- **Cropping Tool** - Crop images with a draggable selection overlay
- **Multiple Formats** - Save as PNG, JPEG, BMP, TIFF, or WebP
- **Clipboard Support** - Copy images directly to clipboard
- **Open Existing Images** - Edit any image file

## Project Structure

```
screen_capture_tool/
├── src/
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── app.py               # Application setup
│   ├── core/
│   │   ├── __init__.py
│   │   ├── screenshot.py    # Screenshot capture logic
│   │   └── image_processor.py  # Image processing utilities
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── main_window.py   # Main application window
│   │   ├── capture_overlay.py  # Full-screen region selection
│   │   └── editor_widget.py    # Image editor with crop
│   └── utils/
│       ├── __init__.py
│       └── helpers.py       # Utility functions
├── resources/               # Icons, styles, assets
├── tests/                   # Unit tests
├── requirements.txt         # Python dependencies
└── README.md
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python src/main.py
```

## Usage

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| F1 | Capture full screen |
| F2 | Capture selected region |
| Ctrl+O | Open image file |
| Ctrl+S | Save image |
| Ctrl+Shift+S | Save image as... |
| Ctrl+C | Copy to clipboard |
| Ctrl+Q | Exit |

### Capture Workflow

1. Click "📷 Full Screen" or press F1 to capture the entire screen
2. Click "🎯 Select Region" or press F2 to select a specific area
3. Drag to select the region, click to confirm, or right-click/Esc to cancel

### Editing Workflow

1. After capturing or opening an image, click "🎯 Start Crop" to enter crop mode
2. Drag the crop overlay to position it
3. Click "✓ Apply Crop" to apply or "✗ Cancel Crop" to cancel
4. Use zoom buttons or mouse wheel to zoom in/out

### Saving

- Click "💾 Save" to save (uses last filename or prompts)
- Click "💾 Save As..." to choose a new location and format

## Architecture

### Core Module (`src/core/`)

- **ScreenshotCapture**: Handles screen capture operations
- **ImageProcessor**: Provides image manipulation utilities (crop, save, format conversion)

### UI Module (`src/ui/`)

- **MainWindow**: Main application window with menus, toolbar, and status bar
- **CaptureOverlay**: Full-screen transparent overlay for region selection
- **EditorWidget**: Image viewer and editor with crop functionality

### Utils Module (`src/utils/`)

- Helper functions for file paths, directory management, and format handling

## Requirements

- Python 3.8+
- PyQt6 >= 6.4.0
- Pillow >= 9.0.0

## License

MIT License - Feel free to use and modify as needed.
"# screenshot_tool" 
