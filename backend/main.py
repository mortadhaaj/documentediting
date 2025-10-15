from fastapi import FastAPI, File, UploadFile, HTTPException, Body
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
from pathlib import Path
from typing import List, Dict, Any
import shutil

from services.pdf_processor import PDFProcessor
from services.text_detector import TextDetector
from services.font_analyzer import FontAnalyzer
from services.markdown_converter import MarkdownConverter
from services.image_editor import ImageEditor
from services.hybrid_editor import HybridEditor
from services.smart_text_replacer import SmartTextReplacer

# Pydantic models for request validation
class SaveEditsRequest(BaseModel):
    edits: List[Dict[str, Any]]

# Initialize FastAPI app
app = FastAPI(
    title="PDF Expert API",
    description="OCR-enabled PDF editing API",
    version="1.0.0"
)

# Configure CORS - FastAPI makes this much simpler!
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
UPLOAD_FOLDER = Path("uploads")
TEMP_FOLDER = Path("temp")
ALLOWED_EXTENSIONS = {'pdf'}

# Create directories
UPLOAD_FOLDER.mkdir(exist_ok=True)
TEMP_FOLDER.mkdir(exist_ok=True)

# Initialize services
pdf_processor = PDFProcessor()
text_detector = TextDetector()
font_analyzer = FontAnalyzer()
markdown_converter = MarkdownConverter()
image_editor = ImageEditor()
hybrid_editor = HybridEditor(dpi=300)
smart_replacer = SmartTextReplacer()


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "PDF Expert API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "PDF Expert API is running"
    }


@app.post("/api/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file and return document metadata

    Args:
        file: PDF file to upload

    Returns:
        JSON with success status, filename, and metadata
    """
    # Validate file type
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    if not allowed_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF files are allowed"
        )

    try:
        # Save file
        file_path = UPLOAD_FOLDER / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get PDF metadata
        metadata = pdf_processor.get_metadata(str(file_path))

        return {
            "success": True,
            "filename": file.filename,
            "metadata": metadata
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/pdf/{filename}/page/{page_num}")
async def get_page_image(filename: str, page_num: int):
    """
    Render a specific PDF page as an image

    Args:
        filename: PDF filename
        page_num: Page number (0-indexed)

    Returns:
        PNG image of the page
    """
    file_path = UPLOAD_FOLDER / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Render page to image
        image_path = pdf_processor.render_page(str(file_path), page_num, str(TEMP_FOLDER))

        return FileResponse(
            image_path,
            media_type="image/png",
            filename=f"page_{page_num}.png"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/pdf/{filename}/page/{page_num}/analyze")
async def analyze_page(filename: str, page_num: int, use_custom_ocr: bool = False):
    """
    Detect text regions and extract text with font information
    Works entirely in IMAGE coordinates - no conversion!

    Args:
        filename: PDF filename
        page_num: Page number (0-indexed)
        use_custom_ocr: Whether to use custom OCR model

    Returns:
        JSON with detected text regions in IMAGE coordinates
    """
    file_path = UPLOAD_FOLDER / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    try:
        # Render page to image for OCR processing
        image_path = pdf_processor.render_page(str(file_path), page_num, str(TEMP_FOLDER))

        # Detect text regions using Tesseract (gives us bboxes in image coordinates)
        text_regions = text_detector.detect_regions(image_path)

        # Extract text using Tesseract for all detected regions
        analyzed_regions = []
        for region in text_regions:
            # Extract text using Tesseract
            if use_custom_ocr:
                text = "[Custom OCR placeholder]"
            else:
                text = text_detector.extract_text_from_region(image_path, region)

            # Analyze font properties from the image
            bbox = region["bbox"]  # [x0, y0, x1, y1] in image coords - keep as is!
            font_info = font_analyzer.analyze_text_region(image_path, region, text)

            analyzed_regions.append({
                "bbox": bbox,  # IMAGE coordinates - no conversion!
                "text": text,
                "font_size": font_info["size"],  # IMAGE coordinate font size
                "font_family": font_info["family"],
                "font_weight": font_info["weight"],
                "font_style": font_info["style"],
                "color": font_info["color"],  # Detected text color
                "confidence": region.get("confidence", 1.0)
            })

        # Convert to markdown format
        markdown_text = markdown_converter.convert_regions_to_markdown(analyzed_regions)

        return {
            "success": True,
            "page": page_num,
            "regions": analyzed_regions,  # IMAGE coordinates!
            "markdown": markdown_text
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/pdf/{filename}/save")
async def save_edited_pdf(filename: str, request: SaveEditsRequest):
    """
    Save edited PDF with updated text
    Works entirely with images - no coordinate conversion!

    Args:
        filename: PDF filename
        request: Request body containing list of edit operations (in IMAGE coordinates)

    Returns:
        Edited PDF file
    """
    file_path = UPLOAD_FOLDER / filename

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    try:
        print(f"\n{'='*60}")
        print(f"Starting PURE IMAGE editing for {filename}")
        print(f"Number of edits: {len(request.edits)}")
        print(f"NO PDF COORDINATE CONVERSIONS - IMAGES ONLY!")
        print(f"{'='*60}\n")

        # Group edits by page
        edits_by_page = {}
        for edit in request.edits:
            page_num = edit.get('page', 0)
            if page_num not in edits_by_page:
                edits_by_page[page_num] = []
            edits_by_page[page_num].append(edit)

        # Get metadata to know total pages
        metadata = pdf_processor.get_metadata(str(file_path))
        total_pages = metadata['page_count']

        # Convert all pages to images and edit them
        from PIL import Image, ImageDraw, ImageFont
        edited_images = []

        for page_num in range(total_pages):
            print(f"\nProcessing page {page_num}")

            # Render page to image
            image_path = pdf_processor.render_page(str(file_path), page_num, str(TEMP_FOLDER))

            # Load image
            img = Image.open(image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')

            # If this page has edits, apply them
            if page_num in edits_by_page:
                print(f"  Applying {len(edits_by_page[page_num])} edits with background preservation")

                for idx, edit in enumerate(edits_by_page[page_num]):
                    try:
                        bbox = edit.get('bbox')  # IMAGE coordinates - no conversion!
                        text = edit.get('text', '')
                        font_size = int(edit.get('font_size', 12))
                        font_family = edit.get('font_family', 'Arial')

                        # Handle color - it might be a list, tuple, or None
                        color = edit.get('color')
                        if color is None:
                            color = (0, 0, 0)  # Default black
                        elif isinstance(color, list):
                            color = tuple(color)  # Convert list to tuple
                        elif not isinstance(color, tuple):
                            color = (0, 0, 0)  # Fallback

                        if not bbox or not text:
                            continue

                        print(f"  Edit {idx + 1}:")
                        print(f"    bbox={bbox}")
                        print(f"    text='{text[:30]}...'")
                        print(f"    font={font_family}, size={font_size}")
                        print(f"    color={color}")

                        # Get font path
                        font_path = hybrid_editor.font_paths.get(font_family)

                        # Use smart text replacement with inpainting
                        img = smart_replacer.replace_text_preserve_background(
                            img,
                            bbox,
                            text,
                            font_size,
                            font_path,
                            color
                        )

                    except Exception as e:
                        print(f"  ERROR in edit {idx + 1}: {str(e)}")
                        import traceback
                        traceback.print_exc()
                        continue

                # Save edited image with high quality
                edited_image_path = TEMP_FOLDER / f"edited_page_{page_num}.png"
                img.save(str(edited_image_path), 'PNG', dpi=(300, 300), optimize=False)
                edited_images.append(str(edited_image_path))
                print(f"  Saved edited image: {edited_image_path}")
            else:
                # No edits, use original
                edited_images.append(image_path)
                print(f"  No edits, using original")

        # Convert all images to PDF
        print(f"\nConverting {len(edited_images)} images to PDF...")
        output_pdf_path = TEMP_FOLDER / f"edited_{filename}"
        image_editor.images_to_pdf(edited_images, str(output_pdf_path))

        print(f"\n{'='*60}")
        print(f"Completed! Edited PDF saved to: {output_pdf_path}")
        print(f"{'='*60}\n")

        return FileResponse(
            str(output_pdf_path),
            media_type="application/pdf",
            filename=f"edited_{filename}"
        )

    except Exception as e:
        print(f"\nERROR in save_edited_pdf: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# For development - run with: uvicorn main:app --reload --host 0.0.0.0 --port 5000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
