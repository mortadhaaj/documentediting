import fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFont
import os
import io

class HybridEditor:
    """
    Hybrid editing approach:
    1. Work with images for editing (simple, no coordinate issues)
    2. Overlay edited regions back onto original PDF (preserve quality)
    """

    def __init__(self, dpi=150):
        self.dpi = dpi
        # Try to find system fonts
        self.font_paths = {
            'Arial': self._find_font(['Arial', 'Liberation Sans', 'DejaVu Sans']),
            'Helvetica': self._find_font(['Arial', 'Liberation Sans', 'DejaVu Sans']),
            'Times New Roman': self._find_font(['Times New Roman', 'Liberation Serif', 'DejaVu Serif']),
            'Courier': self._find_font(['Courier New', 'Liberation Mono', 'DejaVu Sans Mono']),
            'Courier New': self._find_font(['Courier New', 'Liberation Mono', 'DejaVu Sans Mono']),
        }

    def _find_font(self, font_names):
        """Try to find a system font from a list of alternatives"""
        search_paths = [
            "/usr/share/fonts/truetype/liberation/",
            "/usr/share/fonts/truetype/dejavu/",
            "/usr/share/fonts/truetype/msttcorefonts/",
            "/System/Library/Fonts/",
            "/Library/Fonts/",
        ]

        for font_name in font_names:
            for search_path in search_paths:
                if not os.path.exists(search_path):
                    continue

                # Try various file name formats
                variants = [
                    f"{font_name}.ttf",
                    f"{font_name.replace(' ', '')}.ttf",
                    f"{font_name.replace(' ', '-')}.ttf",
                    f"{font_name.replace(' ', '_')}.ttf",
                ]

                for variant in variants:
                    font_path = os.path.join(search_path, variant)
                    if os.path.exists(font_path):
                        return font_path

        return None

    def apply_edits_to_pdf(self, pdf_path, image_path, edits, output_path):
        """
        Apply edits by:
        1. Editing the image regions
        2. Overlaying edited regions back onto the original PDF

        This preserves PDF quality for unchanged areas!

        Args:
            pdf_path: Path to original PDF
            image_path: Path to rendered page image (for editing)
            edits: List of edits with bbox in IMAGE coordinates
            output_path: Path to save edited PDF

        Returns:
            Path to edited PDF
        """
        try:
            # Open the original PDF
            doc = fitz.open(pdf_path)

            # Group edits by page
            edits_by_page = {}
            for edit in edits:
                page_num = edit.get('page', 0)
                if page_num not in edits_by_page:
                    edits_by_page[page_num] = []
                edits_by_page[page_num].append(edit)

            print(f"Applying hybrid edits to {len(edits_by_page)} page(s)")

            # Process each page that has edits
            for page_num, page_edits in edits_by_page.items():
                if page_num >= len(doc):
                    continue

                page = doc[page_num]
                print(f"\nProcessing page {page_num} with {len(page_edits)} edits")

                # Load the rendered image for this page
                img = Image.open(image_path)
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                draw = ImageDraw.Draw(img)

                # Calculate scale factor from image to PDF
                pdf_width = page.rect.width
                pdf_height = page.rect.height
                img_width, img_height = img.size

                scale_x = pdf_width / img_width
                scale_y = pdf_height / img_height

                print(f"  Page dimensions: PDF={pdf_width}x{pdf_height}, Image={img_width}x{img_height}")
                print(f"  Scale factors: x={scale_x:.3f}, y={scale_y:.3f}")

                # Apply each edit to the image
                for idx, edit in enumerate(page_edits):
                    try:
                        bbox = edit.get('bbox')
                        text = edit.get('text', '')
                        font_size = edit.get('font_size', 12)
                        font_family = edit.get('font_family', 'Arial')
                        color = edit.get('color', (0, 0, 0))

                        if not bbox or not text:
                            continue

                        # bbox is in IMAGE coordinates
                        x0, y0, x1, y1 = bbox

                        print(f"  Edit {idx + 1}: bbox={bbox}, text='{text[:30]}...'")

                        # Clear region with white
                        draw.rectangle([(x0, y0), (x1, y1)], fill=(255, 255, 255))

                        # Load font
                        try:
                            font_path = self.font_paths.get(font_family)
                            if font_path:
                                font = ImageFont.truetype(font_path, int(font_size))
                            else:
                                font = ImageFont.load_default()
                        except:
                            font = ImageFont.load_default()

                        # Draw text on image
                        draw.text((x0, y0), text, fill=color, font=font)

                        # Now overlay this edited region onto the PDF
                        # Convert bbox from image coords to PDF coords
                        pdf_bbox = [
                            x0 * scale_x,
                            pdf_height - (y1 * scale_y),  # Flip Y
                            x1 * scale_x,
                            pdf_height - (y0 * scale_y)   # Flip Y
                        ]

                        # Extract the edited region from the image
                        region_img = img.crop((x0, y0, x1, y1))

                        # Convert PIL image to bytes
                        img_bytes = io.BytesIO()
                        region_img.save(img_bytes, format='PNG')
                        img_bytes.seek(0)

                        # Insert the image region onto the PDF
                        rect = fitz.Rect(pdf_bbox)
                        page.insert_image(rect, stream=img_bytes.read())

                        print(f"    Overlaid region onto PDF at {pdf_bbox}")

                    except Exception as e:
                        print(f"  ERROR in edit {idx + 1}: {str(e)}")
                        import traceback
                        traceback.print_exc()
                        continue

            # Save the edited PDF
            doc.save(output_path, garbage=4, deflate=True)
            doc.close()

            print(f"\nSaved edited PDF to: {output_path}")
            return output_path

        except Exception as e:
            print(f"Error in hybrid editing: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Error in hybrid editing: {str(e)}")
