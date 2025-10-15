# PDF Expert - Quick Start Guide

## Overview

PDF Expert is a web-based application that allows you to edit PDFs with OCR support. The app automatically detects text regions, extracts text using OCR (currently Tesseract, replaceable with your custom model), estimates font properties, and enables in-place editing with font preservation.

**NEW:** Now powered by **FastAPI** for better performance and easier CORS handling!

## Prerequisites

1. **Python 3.8+**
2. **Node.js 14+**
3. **Tesseract OCR** (with English and Arabic language packs)

### Installing Tesseract

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-ara
```

**macOS:**
```bash
brew install tesseract tesseract-lang
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## Installation

### Option 1: Automated Setup

```bash
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

**Backend:**
```bash
cd backend
python3 -m venv ../py_env
source ../py_env/bin/activate  # On Windows: ..\py_env\Scripts\activate
pip install -r ../requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

## Running the Application

### Start Backend (FastAPI with Uvicorn)

```bash
cd backend
source ../py_env/bin/activate  # On Windows: ..\py_env\Scripts\activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The `--reload` flag enables auto-reload on code changes during development.

### Start Frontend (in a separate terminal)

```bash
cd frontend
npm start
```

### Access the Application

The application will be available at:
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:5000
- **API Documentation:** http://localhost:5000/docs (Interactive Swagger UI!) ⭐

## Usage

1. **Upload PDF**: Drag and drop or select a PDF file
2. **Analyze Page**: Click "Analyze Page" to detect text regions and extract text
3. **Enable Editing**: Click "Enable Editing" to make text editable
4. **Edit Text**: Click on any text region to edit its content
5. **Save**: Click "Save Changes" to download the edited PDF

## Integrating Your Custom OCR Model

To replace Tesseract with your OCR model:

1. Open `backend/services/ocr_integration.py`
2. Modify the `_custom_ocr` method:

```python
def _custom_ocr(self, image):
    # Your OCR model integration
    # image is a PIL Image object

    # Example:
    import numpy as np
    image_array = np.array(image)
    text = your_ocr_model.predict(image_array)
    return text
```

3. Set the OCR integration to use your model:

```python
from your_ocr_module import YourOCRModel

# In text_detector.py or main.py
custom_ocr = YourOCRModel()
ocr_integration = OCRIntegration(custom_ocr)
```

## Project Structure

```
pdf_expert_app/
├── backend/
│   ├── main.py                   # FastAPI application (replaces app.py)
│   └── services/
│       ├── pdf_processor.py      # PDF rendering & manipulation
│       ├── text_detector.py      # Text region detection
│       ├── font_analyzer.py      # Font property estimation
│       └── ocr_integration.py    # OCR wrapper (Tesseract/Custom)
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── FileUpload.js     # PDF upload component
│   │   │   ├── PDFViewer.js      # Main viewer with editing
│   │   │   ├── EditableTextRegion.js  # Editable text overlay
│   │   │   └── Toolbar.js        # Navigation controls
│   │   └── services/
│   │       └── api.js            # API client
│   └── package.json
├── requirements.txt
└── QUICKSTART.md
```

## Features Implemented

### Core Functionality
- ✅ PDF upload and viewing
- ✅ Page-by-page navigation
- ✅ Text region detection (using Tesseract)
- ✅ OCR text extraction (English + Arabic)
- ✅ Font size estimation
- ✅ Font family detection (serif vs sans-serif)
- ✅ Bold/italic detection
- ✅ In-place text editing with font preservation
- ✅ Save edited PDF

### UI Features
- ✅ Drag-and-drop file upload
- ✅ Zoom controls
- ✅ Visual text region highlighting
- ✅ Real-time edit preview
- ✅ Progress indicators

## How It Works

### Text Detection
The app uses Tesseract to detect text regions in the PDF page image. Each detected region gets bounding box coordinates.

### OCR Extraction
For each text region, the cropped image is passed to the OCR model (currently Tesseract, replaceable with yours) to extract the text.

### Font Analysis
Since your OCR model doesn't provide font information, the app estimates:
- **Font Size**: Based on character height in pixels
- **Font Family**: Serif vs sans-serif detection using edge analysis
- **Font Weight**: Bold detection based on stroke thickness
- **Font Style**: Italic detection using slant angle

### Editing
Text regions are rendered as editable overlays on the PDF image, preserving the detected font properties.

### Saving
When saving, the app:
1. Opens the original PDF
2. Draws white rectangles over edited regions
3. Inserts new text with matched fonts
4. Saves as a new PDF

## API Endpoints

All endpoints are documented interactively at **http://localhost:5000/docs**

- `GET /` - Root endpoint with API info
- `GET /api/health` - Health check
- `POST /api/upload` - Upload PDF file
- `GET /api/pdf/<filename>/page/<page_num>` - Get page image
- `POST /api/pdf/<filename>/page/<page_num>/analyze` - Analyze with OCR
- `POST /api/pdf/<filename>/save` - Save edited PDF

## Testing the API

### Using Swagger UI (Recommended)

1. Open http://localhost:5000/docs in your browser
2. You'll see interactive documentation for all endpoints
3. Click on any endpoint to expand it
4. Click "Try it out" to test it
5. Fill in parameters and click "Execute"

### Using cURL

```bash
# Health check
curl http://localhost:5000/api/health

# Upload PDF
curl -X POST -F "file=@sample.pdf" http://localhost:5000/api/upload
```

## Troubleshooting

**Issue: "Tesseract not found"**
- Ensure Tesseract is installed and in your PATH
- Check: `tesseract --version`

**Issue: "Import error: fitz"**
- PyMuPDF not installed correctly
- Reinstall: `pip install PyMuPDF`

**Issue: "Arabic text not detected"**
- Install Arabic language pack: `tesseract-ocr-ara`
- Verify: `tesseract --list-langs`

**Issue: "Font sizes are incorrect"**
- Adjust DPI in `backend/services/pdf_processor.py` (line 9)
- Adjust estimation in `backend/services/font_analyzer.py`

**Issue: "Module 'fastapi' not found"**
- Activate virtual environment: `source py_env/bin/activate`
- Install dependencies: `pip install -r requirements.txt`

**Issue: "Port already in use"**
```bash
# Kill existing processes
pkill -f "uvicorn"
pkill -f "react-scripts"
```

## Why FastAPI?

The application was migrated from Flask to FastAPI for several benefits:

✅ **Better CORS handling** - No more complex CORS configurations
✅ **Automatic API documentation** - Interactive Swagger UI at `/docs`
✅ **Type validation** - Automatic request/response validation
✅ **Better performance** - Built-in async support
✅ **Modern** - Uses Python type hints and latest features

## Development Tips

**Backend:**
- FastAPI auto-reloads on code changes (thanks to `--reload` flag)
- View logs in the terminal running uvicorn
- Test API endpoints using Swagger UI at `/docs`
- Check `backend/uploads/` for uploaded files
- Check `backend/temp/` for temporary rendered pages

**Frontend:**
- React hot-reloads automatically on file changes
- Open browser console (F12) for debugging
- API calls are proxied through React dev server (configured in package.json)
- Check Network tab in DevTools to see API requests

## Next Steps

1. **Test the upload functionality** - Try uploading a PDF through the UI
2. **Integrate your OCR model** - Replace Tesseract with your custom model
3. **Customize font detection** - Fine-tune algorithms based on your PDFs
4. **Add more features**:
   - Annotations and highlights
   - Form filling
   - Digital signatures
   - Page manipulation (merge, split, rotate)
   - Multi-page editing
   - Undo/redo functionality
   - Batch processing

## Support

For issues or questions:
- Check the interactive API docs at http://localhost:5000/docs
- View backend logs in the terminal running uvicorn
- Check browser console (F12) for frontend errors
- Review the main README.md for detailed documentation

Happy editing! 🎉
