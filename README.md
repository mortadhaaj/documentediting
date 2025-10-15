# PDF Expert - OCR-Enabled PDF Editor

A web-based PDF editing application with OCR capabilities for text extraction and editing with font preservation.

## Features

- Upload and view PDF documents
- OCR-based text extraction (English & Arabic)
- Automatic text region detection
- Font size and family detection
- Editable text overlay with preserved styling
- Save edited PDFs

## Project Structure

```
pdf_expert_app/
├── backend/
│   ├── app.py                  # Flask API server
│   ├── services/
│   │   ├── pdf_processor.py    # PDF rendering and manipulation
│   │   ├── text_detector.py    # Text region detection
│   │   ├── font_analyzer.py    # Font property estimation
│   │   └── ocr_integration.py  # OCR wrapper (Tesseract/Custom)
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── services/           # API client
│   │   └── App.js
├── requirements.txt
└── README.md
```

## Setup

### Backend Setup

1. Create virtual environment:
```bash
python -m venv py_env
source py_env/bin/activate  # On Windows: py_env\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Tesseract OCR:
- **Ubuntu/Debian**: `sudo apt-get install tesseract-ocr tesseract-ocr-ara`
- **macOS**: `brew install tesseract tesseract-lang`
- **Windows**: Download from https://github.com/UB-Mannheim/tesseract/wiki

4. Run backend:
```bash
cd backend
python app.py
```

Backend will run on http://localhost:5000

### Frontend Setup

1. Install Node.js dependencies:
```bash
cd frontend
npm install
```

2. Start development server:
```bash
npm start
```

Frontend will run on http://localhost:3000

## Integrating Custom OCR Model

To replace Tesseract with your custom OCR model:

1. Open `backend/services/ocr_integration.py`
2. Implement the `_custom_ocr` method with your model
3. Initialize with your model in `app.py`:

```python
from your_ocr_module import YourOCRModel

# Initialize your OCR model
custom_ocr = YourOCRModel()
ocr_integration = OCRIntegration(custom_ocr)
```

## API Endpoints

- `POST /api/upload` - Upload PDF file
- `GET /api/pdf/<filename>/page/<page_num>` - Get page as image
- `POST /api/pdf/<filename>/page/<page_num>/analyze` - Analyze page with OCR
- `POST /api/pdf/<filename>/save` - Save edited PDF

## Technology Stack

- **Backend**: Python, Flask, PyMuPDF, OpenCV, Tesseract
- **Frontend**: React, PDF.js
- **OCR**: Tesseract (replaceable with custom model)
